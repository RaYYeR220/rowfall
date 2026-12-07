"""From templates to a typed schema.

Each template variable becomes a column. Its name and type come from SIE: a zero-shot NER model
labels the value spans in real example lines, and the decision model labels each template with
an event kind. A slot whose label confidence is low is kept as text and flagged for review
instead of being given a guessed type.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict

from . import sie
from .templates import Template

SLOT_LABELS = [
    "ip address", "port number", "host name", "user name", "file path", "url",
    "process id", "block id", "job or task id", "session id", "duration", "size in bytes",
    "error code", "count", "timestamp", "version",
]

COLUMN = {
    "ip address": ("ip", "VARCHAR"), "port number": ("port", "INTEGER"), "host name": ("host", "VARCHAR"),
    "user name": ("user", "VARCHAR"), "file path": ("path", "VARCHAR"), "url": ("url", "VARCHAR"),
    "process id": ("pid", "BIGINT"), "block id": ("block_id", "VARCHAR"), "job or task id": ("job_id", "VARCHAR"),
    "session id": ("session_id", "VARCHAR"), "duration": ("duration", "VARCHAR"), "size in bytes": ("bytes", "BIGINT"),
    "error code": ("code", "VARCHAR"), "count": ("count", "BIGINT"), "timestamp": ("ts", "VARCHAR"),
    "version": ("version", "VARCHAR"),
}

EVENT_KINDS = [
    "authentication failure", "authentication success", "connection opened or closed",
    "network or connection error", "exception or crash", "resource or capacity problem",
    "data block or file operation", "configuration or state change", "routine information",
]
FAILURE_KINDS = {"authentication failure", "network or connection error", "exception or crash",
                 "resource or capacity problem"}

CONFIDENT = 0.5
_IPV4 = re.compile(r"/?\d{1,3}(?:\.\d{1,3}){3}")


def _cast_ok(values: list[str], sql_type: str) -> bool:
    if sql_type in {"INTEGER", "BIGINT"}:
        return all(re.fullmatch(r"-?\d+", v or "") for v in values)
    return True


def type_slots(templates: list[Template], members: dict[str, list[str]], examples_per: int = 3) -> dict:
    """Returns {template_id: [{"slot": k, "column": name, "type": sql, "label": l, "score": s,
    "status": "typed"|"needs_review"}]}"""
    jobs = []  # (tid, line, spans)
    for t in templates:
        lines = members.get(t.id, [])[:examples_per] or [t.example]
        for ln in lines:
            m = t.match(ln, strict=True) or t.match(ln)
            if m:
                jobs.append((t.id, ln, [m.span(g) for g in range(1, (m.lastindex or 0) + 1)]))
    ents = sie.entities([j[1] for j in jobs], SLOT_LABELS) if jobs else []
    votes: dict[tuple[str, int], Counter] = defaultdict(Counter)
    best_score: dict[tuple[str, int, str], float] = defaultdict(float)
    values: dict[tuple[str, int], list[str]] = defaultdict(list)
    for (tid, ln, spans), es in zip(jobs, ents):
        for k, (a, b) in enumerate(spans):
            values[(tid, k)].append(ln[a:b])
            for e in es:
                inter = min(b, e["end"]) - max(a, e["start"])
                if inter > 0 and inter >= 0.6 * (e["end"] - e["start"]):  # the entity sits in this slot
                    votes[(tid, k)][e["label"]] += 1
                    best_score[(tid, k, e["label"])] = max(best_score[(tid, k, e["label"])], e["score"])
    out: dict[str, list[dict]] = {}
    for t in templates:
        cols, used = [], Counter()
        n = t.text.count("<*>")
        for k in range(n):
            vals = values.get((t.id, k), [])
            label, score = None, 0.0
            if vals and all(_IPV4.fullmatch(v) for v in vals):
                label, score = "ip address", 1.0
            elif votes.get((t.id, k)):
                label = votes[(t.id, k)].most_common(1)[0][0]
                score = best_score[(t.id, k, label)]
            if label and score >= CONFIDENT:
                name, typ = COLUMN[label]
                if not _cast_ok(vals, typ):
                    typ = "VARCHAR"
                status = "typed"
            elif vals and all(re.fullmatch(r"-?\d+", v) for v in vals):
                name, typ, status = "value", "BIGINT", "typed"
            else:
                name, typ, status = "value", "VARCHAR", "needs_review"
            used[name] += 1
            col = name if used[name] == 1 else f"{name}_{used[name]}"
            cols.append({"slot": k, "column": col, "type": typ, "label": label, "score": round(score, 3),
                         "status": status, "examples": vals[:3]})
        out[t.id] = cols
    return out


def classify_events(templates: list[Template]) -> dict[str, dict]:
    probs = sie.decide([t.text for t in templates], EVENT_KINDS) if templates else []
    out = {}
    for t, p in zip(templates, probs):
        kind, score = max(p.items(), key=lambda kv: kv[1]) if p else ("routine information", 0.0)
        out[t.id] = {"kind": kind, "score": round(score, 3), "is_failure": kind in FAILURE_KINDS}
    return out
