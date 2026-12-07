"""Log templates: normalisation, compilation to regex, matching and masking."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

WILDCARD = "<*>"

_ws = re.compile(r"\s+")
_multi_wild = re.compile(r"(<\*>)(\s*<\*>)+")


def normalize(t: str) -> str:
    """Canonical form used for comparison: collapse whitespace and adjacent wildcards."""
    t = _ws.sub(" ", (t or "").strip())
    prev = None
    while prev != t:
        prev = t
        t = _multi_wild.sub(WILDCARD, t)
        t = t.replace("<*><*>", WILDCARD)
    return t


def to_regex(template: str, strict: bool = False) -> re.Pattern:
    """Loose: a wildcard may span spaces or be empty. Strict: one non-empty, space-free value."""
    parts = normalize(template).split(WILDCARD)
    wild = r"(\S+?)" if strict else "(.*?)"
    body = wild.join(re.escape(p).replace(r"\ ", r"\s+") for p in parts)
    return re.compile(rf"^\s*{body}\s*$", re.DOTALL)


def literal_chars(template: str) -> int:
    return len(normalize(template).replace(WILDCARD, "").replace(" ", ""))


def n_wild(template: str) -> int:
    return normalize(template).count(WILDCARD)


@dataclass
class Template:
    id: str
    text: str
    origin: str = "llm"  # llm | literal | merged
    example: str = ""
    regex: re.Pattern = field(init=False, repr=False)
    strict: re.Pattern = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.recompile(self.text)

    def recompile(self, text: str) -> None:
        self.text = normalize(text)
        self.regex = to_regex(self.text)
        self.strict = to_regex(self.text, strict=True)

    @property
    def specificity(self) -> tuple[int, int]:
        return (literal_chars(self.text), -n_wild(self.text))

    def match(self, line: str, strict: bool = False):
        return (self.strict if strict else self.regex).match(line)


def best_match(line: str, templates: list[Template], strict: bool | None = None) -> Template | None:
    """strict=None: prefer a strict match, fall back to a loose one."""
    if strict is None:
        return best_match(line, templates, True) or best_match(line, templates, False)
    best = None
    for t in templates:
        if t.match(line, strict):
            if best is None or t.specificity > best.specificity:
                best = t
    return best


_mask_rules = [
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b"), "IP"),
    (re.compile(r"0x[0-9a-fA-F]+"), "HEX"),
    (re.compile(r"\b[0-9a-fA-F]{8,}\b"), "HEX"),
    (re.compile(r"(?:/[\w.\-]+)+"), "PATH"),
    (re.compile(r"\d+"), "N"),
]


def mask(line: str) -> str:
    """Cheap shape signature used only to de-duplicate unmatched lines within a round."""
    s = line
    for rx, tok in _mask_rules:
        s = rx.sub(tok, s)
    return _ws.sub(" ", s.strip())


def is_overbroad(template: str, line: str) -> bool:
    """A template that keeps almost none of the line's constant text would swallow everything."""
    lit = literal_chars(template)
    if lit == 0:
        return True
    line_chars = len(line.replace(" ", ""))
    return line_chars >= 20 and lit < 4


_valueish = re.compile(r"\d|[./\\:@=]|^[0-9a-fA-F]{12,}$|^[A-Za-z]+[_-][A-Za-z0-9_-]+$")


def merge_subsumed(templates: list[Template], members: dict[str, list[str]]) -> dict[str, str]:
    """Self-check pass: if a more general template B covers every line of template A, and the
    only text A keeps that B does not is value-like (hosts, numbers, paths, ids), then A is an
    over-specific copy of B. Returns id->id remap."""
    remap: dict[str, str] = {}
    order = sorted(templates, key=lambda t: t.specificity, reverse=True)
    for a in order:
        lines = members.get(a.id) or [a.example]
        best = None
        for b in templates:
            if b.id == a.id or b.id in remap or b.specificity >= a.specificity:
                continue
            if not all(b.match(ln) for ln in lines):
                continue
            extra = [tok for tok in a.text.split(" ") if tok not in b.text.split(" ") and tok != WILDCARD]
            extra = [re.sub(r"<\*>", "", tok) for tok in extra]
            extra = [tok for tok in extra if tok.strip(":,;()[]")]
            if extra and all(_valueish.search(tok) for tok in extra):
                if best is None or b.specificity > best.specificity:
                    best = b
        if best is not None:
            remap[a.id] = best.id
    # resolve chains
    for k in list(remap):
        v = remap[k]
        while v in remap:
            v = remap[v]
        remap[k] = v
    return remap


def merge_siblings(templates: list[Template]) -> dict[str, str]:
    """Self-check pass: two templates with the same token count that differ in exactly one
    non-wildcard token are the same event with an over-specific constant. Returns id->id remap."""
    remap: dict[str, str] = {}
    by_len: dict[int, list[Template]] = {}
    for t in templates:
        by_len.setdefault(len(t.text.split(" ")), []).append(t)
    for group in by_len.values():
        if len(group) < 2:
            continue
        toks = {t.id: t.text.split(" ") for t in group}
        for i, a in enumerate(group):
            if a.id in remap:
                continue
            for b in group[i + 1 :]:
                if b.id in remap:
                    continue
                ta, tb = toks[a.id], toks[b.id]
                diff = [k for k in range(len(ta)) if ta[k] != tb[k]]
                if len(diff) == 1:
                    k = diff[0]
                    x, y = ta[k], tb[k]
                    # only merge when the differing token looks like a value, not a keyword
                    if WILDCARD in (x, y) or (re.search(r"\d", x) and re.search(r"\d", y)):
                        merged = ta[:k] + [WILDCARD] + ta[k + 1 :]
                        a.recompile(" ".join(merged))
                        a.origin = "merged"
                        toks[a.id] = a.text.split(" ")
                        remap[b.id] = a.id
    return remap
