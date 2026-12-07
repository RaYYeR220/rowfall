"""The template engine: turns raw log messages into templates, calling the LLM only for
messages no existing template covers.

Loop, per round:
  1. match every unmatched message against the template library (regex, no model call);
  2. de-duplicate what is left by shape and take the biggest groups;
  3. for each representative, SIE picks in-context examples (encode -> top-k -> rerank) from
     the demo library, and the LLM writes one template;
  4. the template is checked before it is accepted: it must match its own message and must not
     be over-broad; otherwise the LLM gets the failure back once, then we fall back to a literal.
At the end a self-check merges sibling templates that differ only in one value-like token.
"""

from __future__ import annotations

import random
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

import numpy as np

from . import llm, sie
from .templates import Template, best_match, is_overbroad, mask, merge_siblings, merge_subsumed, normalize

SYSTEM_PROMPT = (
    "You convert one raw log message into its log template. Replace every variable part "
    "(numbers, ids, IP addresses, ports, hostnames, user names, file paths, URLs, hex values, "
    "durations, sizes, timestamps, block ids, job/task ids) with <*>. Keep every constant word, "
    "punctuation and spacing exactly as in the message. Conventions: a variable replaces the whole "
    "value token including prefixes such as blk_ or a leading slash; keep the colon between host and "
    "port as <*>:<*>; keep 'key=' unchanged when the value is empty; fixed phrases and error names "
    "are constants. Answer with the template only, on one line."
)


@dataclass
class Demo:
    line: str
    template: str
    source: str


class DemoLibrary:
    """Labelled (message, template) pairs the engine can show the LLM as examples.

    Seeded with templates from OTHER systems (never the target) and grown with templates the
    engine itself derives during the run."""

    def __init__(self, demos: list[Demo]):
        self.demos = list(demos)
        self._emb: np.ndarray | None = None
        self._emb_n = 0
        self._lock = threading.Lock()

    def add(self, demo: Demo) -> None:
        self.demos.append(demo)

    def _ensure_emb(self) -> None:
        with self._lock:
            n = len(self.demos)
            if self._emb is None or self._emb_n != n:
                new = [d.line for d in self.demos[self._emb_n : n]]
                if new:
                    e = sie.encode(new)
                    self._emb = e if self._emb is None else np.vstack([self._emb, e])
                self._emb_n = n

    def select(self, line: str, k: int, mode: str, rng: random.Random, candidates: int = 24) -> list[Demo]:
        if not self.demos or k <= 0 or mode == "none":
            return []
        if mode == "random":
            return rng.sample(self.demos, min(k, len(self.demos)))
        # mode == "sie": dense recall with SIE encode, precision with SIE score (rerank)
        self._ensure_emb()
        emb, demos = self._emb, self.demos[: self._emb_n]
        q = sie.encode([line])[0]
        sims = emb @ q
        top = np.argsort(-sims)[:candidates]
        # drop exact-duplicate templates so the k examples are diverse
        seen, pool = set(), []
        for i in top:
            d = demos[int(i)]
            if d.template not in seen:
                seen.add(d.template)
                pool.append(d)
        scores = sie.score(line, [f"{d.line}" for d in pool])
        ranked = [d for _, d in sorted(zip(scores, pool), key=lambda x: -x[0])]
        return ranked[:k]


@dataclass
class ParseResult:
    templates: list[Template]
    assignment: list[str]  # template id per line
    rounds: int
    llm_calls: int
    retries: int
    literal_fallbacks: int
    events: list[dict] = field(default_factory=list)  # trace for the report

    def template_of(self, i: int) -> str:
        return self._by_id[self.assignment[i]].text

    def __post_init__(self):
        self._by_id = {t.id: t for t in self.templates}


def _ask_template(line: str, demos: list[Demo], feedback: str | None, model: str) -> str:
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for d in demos:
        msgs.append({"role": "user", "content": d.line})
        msgs.append({"role": "assistant", "content": d.template})
    msgs.append({"role": "user", "content": line})
    if feedback:
        msgs.append({"role": "assistant", "content": feedback.split("\n", 1)[0]})
        msgs.append({"role": "user", "content": feedback.split("\n", 1)[1]})
    out = llm.chat(msgs, model=model, max_tokens=300, tag="llm.template")
    out = out.strip().strip("`").splitlines()[0].strip() if out.strip() else ""
    return out


def derive_template(line: str, library: DemoLibrary, mode: str, k: int, rng: random.Random,
                    model: str) -> tuple[str, str, list[Demo], int]:
    """Returns (template, origin, demos, retries)."""
    demos = library.select(line, k, mode, rng)
    cand = _ask_template(line, demos, None, model)
    retries = 0
    for _ in range(2):
        t = Template("tmp", cand or line)
        if cand and t.match(line) and not is_overbroad(cand, line):
            return normalize(cand), "llm", demos, retries
        retries += 1
        why = "it does not match the message" if not t.match(line) else "it is too generic"
        cand = _ask_template(line, demos, f"{cand}\nThat template is wrong: {why}. Copy the constant text exactly and replace only variable values with <*>. Template:", model)
    return normalize(line), "literal", demos, retries


def parse(lines: list[str], library: DemoLibrary, *, mode: str = "sie", k: int = 3, batch: int = 8,
          model: str = llm.TEMPLATE_MODEL, seed: int = 7, max_rounds: int = 400,
          on_event=None) -> ParseResult:
    rng = random.Random(seed)
    templates: list[Template] = []
    assign: list[str | None] = [None] * len(lines)
    llm_calls = retries = literal = rounds = 0
    events: list[dict] = []

    def emit(ev):
        events.append(ev)
        if on_event:
            on_event(ev)

    asked: set[str] = set()  # shape signatures already sent to the LLM
    while rounds < max_rounds:
        rounds += 1
        unmatched = []
        for i, ln in enumerate(lines):
            if assign[i] is None:
                t = best_match(ln, templates, strict=True)
                if t is None and mask(ln) in asked:
                    t = best_match(ln, templates, strict=False)
                if t is not None:
                    assign[i] = t.id
                else:
                    unmatched.append(i)
        if not unmatched:
            break
        groups: dict[str, list[int]] = defaultdict(list)
        for i in unmatched:
            groups[mask(lines[i])].append(i)
        fresh = [g for sig, g in groups.items() if sig not in asked]
        if not fresh:  # nothing new to ask: keep each remaining line as its own literal template
            for i in unmatched:
                t = Template(f"T{len(templates) + 1}", lines[i], origin="literal", example=lines[i])
                templates.append(t)
                assign[i] = t.id
            break
        reps = [g[0] for g in sorted(fresh, key=len, reverse=True)[:batch]]
        for i in reps:
            asked.add(mask(lines[i]))

        def work(i):
            return i, derive_template(lines[i], library, mode, k, rng, model)

        if mode == "sie":
            library._ensure_emb()
        with ThreadPoolExecutor(max_workers=batch) as ex:
            results = list(ex.map(work, reps))
        for i, (tmpl, origin, demos, r) in results:
            llm_calls += 1 + r
            retries += r
            if origin == "literal":
                literal += 1
            if any(t.text == tmpl for t in templates):
                continue
            t = Template(f"T{len(templates) + 1}", tmpl, origin=origin, example=lines[i])
            templates.append(t)
            library.add(Demo(lines[i], tmpl, "self"))
            emit({"type": "template", "id": t.id, "template": tmpl, "origin": origin,
                  "example": lines[i], "demos": [d.template for d in demos]})

    # Self-check: fold over-specific templates into the general one that already covers them,
    # merge siblings that differ in one value-like token, then re-assign every line.
    members: dict[str, list[str]] = defaultdict(list)
    for i, tid in enumerate(assign):
        members[tid].append(lines[i])
    remap = merge_subsumed(templates, members)
    templates = [t for t in templates if t.id not in remap]
    remap2 = merge_siblings(templates)
    templates = [t for t in templates if t.id not in remap2]
    remap.update(remap2)
    if remap:
        emit({"type": "merge", "merged": len(remap)})
    final = []
    for i, ln in enumerate(lines):
        t = best_match(ln, templates)
        final.append(t.id if t else remap.get(assign[i], assign[i]))
    res = ParseResult(templates, final, rounds, llm_calls, retries, literal, events)
    return res


def stats(res: ParseResult) -> dict:
    c = Counter(res.assignment)
    return {"templates": len(res.templates), "rounds": res.rounds, "llm_calls": res.llm_calls,
            "retries": res.retries, "literal_fallbacks": res.literal_fallbacks,
            "largest_template_share": max(c.values()) / max(1, len(res.assignment))}
