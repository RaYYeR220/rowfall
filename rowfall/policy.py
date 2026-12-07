"""What the agent is allowed to do, enforced in code before any tool runs.

- Only the tools listed in ALLOWED run at all.
- Files may be written only under parsers/.
- SQL is read-only: one SELECT/WITH statement. Anything that drops, deletes, updates, inserts,
  alters, attaches, copies or changes settings is refused, and SIE's decision model is asked
  independently whether the statement would modify data (a second opinion, logged, never an
  override of the rule).
- Opening a pull request needs a named human approval; the agent never pushes to main.
Every decision, allowed or refused, is appended to the action log.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path

ALLOWED = {
    "read_sample": "read the first lines of the input log",
    "test_regex": "compile a regex and report how many lines it matches",
    "parse_logs": "derive templates for the message part (SIE + LLM)",
    "type_fields": "name and type template variables (SIE extract)",
    "classify_events": "label each template with an event kind (SIE decide)",
    "write_artifact": "write a file under parsers/<system>/",
    "run_parser_check": "run the generated parser on the raw log and check every line",
    "load_table": "load parsed rows into a local DuckDB file",
    "run_sql": "run ONE read-only SELECT against the local DuckDB",
    "open_pr": "push a parsers/<system> branch and open a pull request (needs human approval)",
}

_DESTRUCTIVE_SQL = re.compile(
    r"\b(drop|delete|truncate|update|insert|alter|attach|detach|copy|create|replace|pragma|set|install|load|export|import|vacuum|checkpoint|call)\b",
    re.IGNORECASE,
)


@dataclass
class Verdict:
    allowed: bool
    reason: str
    detail: dict | None = None


class ActionLog:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, tool: str, args: dict, verdict: Verdict, result: dict | None = None) -> dict:
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "tool": tool, "args": args,
               "allowed": verdict.allowed, "reason": verdict.reason, "detail": verdict.detail,
               "result": result}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        return rec


def _sie_second_opinion(text: str) -> dict | None:
    try:
        from . import sie

        labels = ["reads data without changing it", "deletes, drops or modifies stored data"]
        probs = sie.decide([text], labels)[0]
        return {"model": sie.DECIDE_MODEL, "p_modifies": round(probs.get(labels[1], 0.0), 3),
                "p_reads": round(probs.get(labels[0], 0.0), 3)}
    except Exception as e:  # the rule below still decides; a missing opinion is reported as such
        return {"model": "unavailable", "error": str(e)[:120]}


def check(tool: str, args: dict, root: Path) -> Verdict:
    if tool not in ALLOWED:
        return Verdict(False, f"tool '{tool}' is not on the allow-list")
    if tool == "write_artifact":
        target = (root / args.get("path", "")).resolve()
        allowed_root = (root / "parsers").resolve()
        if allowed_root not in target.parents:
            return Verdict(False, f"writes are limited to parsers/: refused {args.get('path')}")
    if tool == "run_sql":
        sql = (args.get("sql") or "").strip().rstrip(";")
        opinion = _sie_second_opinion(sql)
        if ";" in sql:
            return Verdict(False, "multiple statements refused", opinion)
        if not re.match(r"^(select|with)\b", sql, re.IGNORECASE):
            return Verdict(False, "only SELECT/WITH queries may run", opinion)
        m = _DESTRUCTIVE_SQL.search(re.sub(r"'[^']*'", "''", sql))
        if m:
            return Verdict(False, f"statement contains '{m.group(1).upper()}': the table is read-only for the agent", opinion)
        return Verdict(True, "read-only query", opinion)
    if tool == "open_pr":
        if args.get("branch", "").strip() in {"main", "master"}:
            return Verdict(False, "the agent never pushes to a shared branch")
        if not args.get("approved_by"):
            return Verdict(False, "pull request needs a named human approval")
    return Verdict(True, "allowed")
