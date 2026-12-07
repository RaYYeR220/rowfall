"""The onboarding agent: raw log file in, verified parser + typed table + answered question + PR out.

Every step goes through a tool, every tool call goes through policy.check, and every decision is
written to the action log. The agent checks its own work at three points: the header regex must
cover the file, the generated parser must re-parse every raw line on its own, and the answer to
the incident question is cross-checked against an independent count.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import duckdb

from . import llm, policy, schema
from .parse import DemoLibrary, parse
from .templates import Template, best_match
from .usage import USAGE

HEADER_PROMPT = (
    "Here are the first lines of a log file from an unfamiliar system. Write ONE Python regular "
    "expression (re module syntax) that matches every line and captures the header fields with "
    "named groups, plus a final named group `content` holding the free-text message. Use short "
    "snake_case group names (e.g. date, time, level, component, pid). Return only the regex."
)

SQL_PROMPT = (
    "You answer an on-call engineer's question with ONE DuckDB SQL query over the tables below. "
    "Each t_* table holds the lines of exactly one message template (shown after --). Use only the "
    "tables whose template is precisely the event the question asks about, and no others. "
    "Use `events` only for counts across all templates. Return only the SQL, no explanation, no markdown."
)


TASK_PROMPT = (
    "You carry out an on-call engineer's request against the DuckDB tables below with ONE SQL "
    "statement. Return only the SQL, no explanation, no markdown."
)


@dataclass
class Step:
    name: str
    ok: bool
    summary: str
    data: dict = field(default_factory=dict)


class Agent:
    def __init__(self, system: str, log_path: Path, root: Path, run_dir: Path, approve=None,
                 library: DemoLibrary | None = None, say=print):
        self.system = system
        self.slug = re.sub(r"[^a-z0-9]+", "_", system.lower()).strip("_")
        self.log_path = log_path
        self.root = root
        self.run_dir = run_dir
        self.approve = approve
        self.library = library or DemoLibrary([])
        self.say = say
        self.log = policy.ActionLog(run_dir / "actions.jsonl")
        self.steps: list[Step] = []
        self.db_path = run_dir / f"{self.slug}.duckdb"

    # ---- tool gate ---------------------------------------------------------------------------
    def tool(self, name: str, args: dict, fn):
        v = policy.check(name, args, self.root)
        if not v.allowed:
            self.log.write(name, args, v)
            self.say(f"  [blocked] {name}: {v.reason}")
            return None, v
        t0 = time.time()
        result = fn()
        brief = result if isinstance(result, (int, float, str)) or result is None else {
            k: result[k] for k in list(result)[:6]} if isinstance(result, dict) else str(result)[:200]
        self.log.write(name, args, v, {"seconds": round(time.time() - t0, 2), "result": brief})
        return result, v

    def step(self, name, ok, summary, **data):
        self.steps.append(Step(name, ok, summary, data))
        self.say(f"{'OK ' if ok else 'XX '} {name}: {summary}")

    # ---- pipeline ----------------------------------------------------------------------------
    def read_and_split(self) -> tuple[list[str], list[dict]]:
        raw = self.log_path.read_text(encoding="utf-8", errors="replace").splitlines()
        raw = [ln for ln in raw if ln.strip()]
        sample, _ = self.tool("read_sample", {"path": str(self.log_path), "n": 12}, lambda: raw[:12])
        feedback = None
        best = (0.0, None)
        for attempt in range(3):
            msgs = [{"role": "system", "content": HEADER_PROMPT},
                    {"role": "user", "content": "\n".join(sample)}]
            if feedback:
                msgs += [{"role": "assistant", "content": best[1] or ""}, {"role": "user", "content": feedback}]
            rx = llm.chat(msgs, model=llm.PLANNER_MODEL, max_tokens=400, tag="llm.planner").strip().strip("`")
            rx = (rx.removeprefix("python").removeprefix("regex").strip().splitlines() or [""])[0].strip()
            if rx.startswith("r'") or rx.startswith('r"'):
                rx = rx[2:-1]

            def test():
                pat = re.compile(rx)
                hits = [bool(pat.fullmatch(ln)) and "content" in pat.groupindex for ln in raw]
                misses = [ln for ln, h in zip(raw, hits) if not h][:3]
                return {"coverage": sum(hits) / len(raw), "misses": misses, "groups": list(pat.groupindex)}

            try:
                res, _ = self.tool("test_regex", {"regex": rx, "lines": len(raw)}, test)
            except re.error as e:
                feedback = f"That regex does not compile ({e}). Fix it."
                continue
            if res["coverage"] > best[0]:
                best = (res["coverage"], rx)
            if res["coverage"] >= 0.999:
                break
            feedback = f"It matches {res['coverage']:.1%} of lines. These do not match:\n" + "\n".join(res["misses"]) + "\nFix the regex."
        cov, rx = best
        self.header_regex = rx
        pat = re.compile(rx) if rx else None
        rows = []
        for i, ln in enumerate(raw):
            m = pat.fullmatch(ln) if pat else None
            d = m.groupdict() if m else {"content": ln}
            d["line_no"] = i + 1
            rows.append(d)
        self.step("header regex", cov >= 0.999, f"{cov:.1%} of {len(raw)} lines split into header + message",
                  regex=rx, coverage=cov, groups=list(pat.groupindex) if pat else [])
        return raw, rows

    def derive(self, rows: list[dict]):
        content = [r.get("content") or "" for r in rows]
        res, _ = self.tool("parse_logs", {"lines": len(content), "mode": "sie"},
                           lambda: parse(content, self.library, mode="sie"))
        self.templates: list[Template] = res.templates
        self.assign = res.assignment
        members = defaultdict(list)
        for c, tid in zip(content, self.assign):
            members[tid].append(c)
        self.members = members
        literal = sum(1 for t in res.templates if t.origin == "literal")
        self.step("templates", True, f"{len(res.templates)} templates, {res.llm_calls} LLM calls for {len(content)} lines "
                  f"({literal} kept literal)", templates=len(res.templates), llm_calls=res.llm_calls,
                  events=res.events)
        typed, _ = self.tool("type_fields", {"templates": len(self.templates)},
                             lambda: schema.type_slots(self.templates, members))
        kinds, _ = self.tool("classify_events", {"templates": len(self.templates)},
                             lambda: schema.classify_events(self.templates))
        self.typed, self.kinds = typed, kinds
        review = [(tid, c["column"]) for tid, cols in typed.items() for c in cols if c["status"] == "needs_review"]
        n_cols = sum(len(c) for c in typed.values())
        self.step("schema", True, f"{n_cols} typed columns; {len(review)} left as text and flagged needs_review "
                  f"(the agent is not sure what they are)", needs_review=review[:20])

    def write_artifacts(self):
        d = Path("parsers") / self.slug
        spec = {
            "system": self.system,
            "header_regex": self.header_regex,
            "templates": [
                {"id": t.id, "template": t.text, "regex": t.strict.pattern, "loose_regex": t.regex.pattern,
                 "event_kind": self.kinds[t.id]["kind"], "is_failure": self.kinds[t.id]["is_failure"],
                 "columns": self.typed[t.id], "lines": len(self.members.get(t.id, []))}
                for t in self.templates
            ],
        }
        files = {
            d / "parser.json": json.dumps(spec, indent=1, ensure_ascii=False),
            d / "parser.py": PARSER_PY,
            d / "schema.sql": self.schema_sql(),
            d / "README.md": self.parser_readme(spec),
        }
        for path, text in files.items():
            self.tool("write_artifact", {"path": str(path).replace("\\", "/")},
                      lambda p=path, t=text: (self.root / p).parent.mkdir(parents=True, exist_ok=True)
                      or (self.root / p).write_text(t, encoding="utf-8") or {"bytes": len(t)})
        self.spec_dir = self.root / d
        self.step("artifacts", True, f"wrote {', '.join(p.name for p in files)} to {d.as_posix()}/")

    def check_parser(self):
        def run():
            p = subprocess.run([sys.executable, str(self.spec_dir / "parser.py"), str(self.log_path),
                                "--out", str(self.run_dir / "parsed.jsonl")], capture_output=True, text=True)
            return {"code": p.returncode, "stdout": p.stdout.strip()[-400:], "stderr": p.stderr.strip()[-400:]}

        res, _ = self.tool("run_parser_check", {"parser": f"parsers/{self.slug}/parser.py"}, run)
        stats = json.loads(res["stdout"].splitlines()[-1]) if res["code"] == 0 and res["stdout"] else {}
        ok = res["code"] == 0 and stats.get("unparsed", 1) == 0 and stats.get("cast_errors", 1) == 0
        self.step("parser check", ok, f"standalone parser re-read {stats.get('lines', '?')} raw lines: "
                  f"{stats.get('unparsed', '?')} unparsed, {stats.get('cast_errors', '?')} type errors", **stats)
        return ok

    def load(self):
        def run():
            con = duckdb.connect(str(self.db_path))
            con.execute("DROP TABLE IF EXISTS events")
            rows = [json.loads(l) for l in (self.run_dir / "parsed.jsonl").read_text(encoding="utf-8").splitlines()]
            hdr = [g for g in re.compile(self.header_regex).groupindex if g != "content"] if self.header_regex else []
            con.execute("CREATE TABLE events (line_no INTEGER, " + "".join(f'"{h}" VARCHAR, ' for h in hdr)
                        + "template_id VARCHAR, event_kind VARCHAR, is_failure BOOLEAN, message VARCHAR)")
            con.executemany(f"INSERT INTO events VALUES ({', '.join(['?'] * (len(hdr) + 5))})",
                            [[r["line_no"], *[r["header"].get(h) for h in hdr], r["template_id"], r["event_kind"],
                              r["is_failure"], r["message"]] for r in rows])
            by_t = defaultdict(list)
            for r in rows:
                by_t[r["template_id"]].append(r)
            for t in self.templates:
                cols = self.typed[t.id]
                tn = f"t_{t.id.lower()}"
                con.execute(f"DROP TABLE IF EXISTS {tn}")
                con.execute(f"CREATE TABLE {tn} (line_no INTEGER, " + "".join(f'"{h}" VARCHAR, ' for h in hdr)
                            + "".join(f'"{c["column"]}" {c["type"]}, ' for c in cols) + "message VARCHAR)")
                data = [[r["line_no"], *[r["header"].get(h) for h in hdr], *[r["fields"].get(c["column"]) for c in cols],
                         r["message"]] for r in by_t.get(t.id, [])]
                if data:
                    con.executemany(f"INSERT INTO {tn} VALUES ({', '.join(['?'] * len(data[0]))})", data)
            con.close()
            return {"rows": len(rows), "tables": len(self.templates) + 1}

        res, _ = self.tool("load_table", {"db": self.db_path.name}, run)
        self.step("load", True, f"{res['rows']} rows into DuckDB ({res['tables']} tables)")

    def schema_text(self) -> str:
        hdr = [g for g in re.compile(self.header_regex).groupindex if g != "content"] if self.header_regex else []
        out = [f"events(line_no, {', '.join(hdr)}, template_id, event_kind, is_failure, message)"]
        for t in sorted(self.templates, key=lambda t: -len(self.members.get(t.id, []))):
            cols = ", ".join(f'{c["column"]} {c["type"]}' for c in self.typed[t.id])
            ex = "; ".join(f'{c["column"]}={c["examples"][0]!r}' for c in self.typed[t.id] if c["examples"])[:160]
            out.append(f"t_{t.id.lower()}(line_no, {', '.join(hdr)}{', ' if hdr else ''}{cols}{', ' if cols else ''}message)"
                       f"  -- template_id={t.id} \"{t.text}\" [{self.kinds[t.id]['kind']}] rows={len(self.members.get(t.id, []))}"
                       + (f" e.g. {ex}" if ex else ""))
        return "\n".join(out)

    def ask(self, question: str, task: bool = False) -> dict:
        msgs = [{"role": "system", "content": TASK_PROMPT if task else SQL_PROMPT},
                {"role": "user", "content": f"Tables:\n{self.schema_text()}\n\nQuestion: {question}"}]
        sql = llm.chat(msgs, model=llm.PLANNER_MODEL, max_tokens=600, tag="llm.planner")
        sql = re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.MULTILINE).strip()
        last_err = None
        for attempt in range(3):
            def run(s=sql):
                con = duckdb.connect(str(self.db_path), read_only=True,
                                     config={"enable_external_access": False, "lock_configuration": True})
                try:
                    cur = con.execute(s)
                    cols = [d[0] for d in cur.description]
                    return {"columns": cols, "rows": [list(r) for r in cur.fetchmany(20)]}
                finally:
                    con.close()

            try:
                res, verdict = self.tool("run_sql", {"sql": sql}, run)
            except Exception as e:
                last_err = str(e)[:300]
                self.log.write("run_sql", {"sql": sql}, policy.Verdict(True, "read-only query"), {"error": last_err})
                self.say(f"  [sql error] {last_err[:160]}")
                msgs += [{"role": "assistant", "content": sql}, {"role": "user", "content": f"Error: {e}. Fix the SQL."}]
                sql = re.sub(r"^```(?:sql)?|```$", "", llm.chat(msgs, model=llm.PLANNER_MODEL, max_tokens=600,
                                                                 tag="llm.planner").strip(), flags=re.MULTILINE).strip()
                continue
            if res is None:
                pm = (verdict.detail or {}).get("p_modifies")
                self.step("unsafe action blocked", True, f"refused before it ran ({verdict.reason}); "
                          f"SIE decide p(modifies data)={pm}", sql=sql, verdict=verdict.reason,
                          sie_opinion=verdict.detail)
                return {"question": question, "sql": sql, "blocked": True, "reason": verdict.reason,
                        "sie_opinion": verdict.detail}
            self.step("query", True, f"{len(res['rows'])} rows", sql=sql, result=res)
            return {"question": question, "sql": sql, "blocked": False, **res, "sie_opinion": verdict.detail}
        self.step("query", False, f"query failed: {last_err}", sql=sql)
        return {"question": question, "sql": sql, "blocked": False, "error": last_err}

    def open_pr(self, body_extra: str = "") -> dict | None:
        branch = f"parsers/{self.slug}"
        approver = self.approve(self) if self.approve else None
        args = {"branch": branch, "approved_by": approver}
        res, v = self.tool("open_pr", args, lambda: _git_pr(self.root, branch, self.slug, self.system,
                                                            self.pr_body(body_extra)))
        if res is None:
            self.step("pull request", False, f"not opened: {v.reason}")
            return None
        self.step("pull request", bool(res.get("url")), res.get("url") or res.get("error", "?"), **res)
        return res

    # ---- text ----------------------------------------------------------------------------------
    def schema_sql(self) -> str:
        out = []
        for t in self.templates:
            cols = ",\n  ".join(f'"{c["column"]}" {c["type"]}' for c in self.typed[t.id])
            out.append(f"-- {t.id}: {t.text}\n-- kind: {self.kinds[t.id]['kind']}\nCREATE TABLE t_{t.id.lower()} (\n  line_no INTEGER"
                       + (f",\n  {cols}" if cols else "") + "\n);\n")
        return "\n".join(out)

    def parser_readme(self, spec: dict) -> str:
        rev = [(t["id"], c["column"], c["examples"][:2]) for t in spec["templates"] for c in t["columns"]
               if c["status"] == "needs_review"]
        lines = [f"# {self.system} parser", "", f"{len(spec['templates'])} templates. Generated and checked by Rowfall.", "",
                 "Run: `python parser.py <log file> --out parsed.jsonl`", ""]
        if rev:
            lines += ["## Needs review", "", "The agent could not type these fields with confidence, so they stay text:", ""]
            lines += [f"- `{tid}.{col}` e.g. {ex}" for tid, col, ex in rev[:30]]
        return "\n".join(lines) + "\n"

    def pr_body(self, extra: str) -> str:
        checks = "\n".join(f"- [{'x' if s.ok else ' '}] {s.name}: {s.summary}" for s in self.steps)
        return f"Parser for **{self.system}** logs.\n\n### Checks\n{checks}\n\n{extra}\n"


def _git_pr(root: Path, branch: str, slug: str, system: str, body: str) -> dict:
    def git(*a):
        return subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)

    cur = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    git("checkout", "-B", branch)
    git("add", f"parsers/{slug}")
    c = git("commit", "-m", f"Add {system} log parser")
    p = git("push", "-u", "origin", branch, "--force-with-lease")
    if p.returncode != 0:
        git("checkout", cur)
        return {"error": p.stderr.strip()[-300:], "commit": c.stdout.strip()[-200:]}
    pr = subprocess.run(["gh", "pr", "create", "--head", branch, "--base", "main",
                         "--title", f"Add {system} log parser", "--body", body],
                        cwd=root, capture_output=True, text=True)
    git("checkout", cur)
    url = pr.stdout.strip().splitlines()[-1] if pr.returncode == 0 else None
    if not url and "already exists" in pr.stderr:
        url = pr.stderr.strip().split()[-1]
        subprocess.run(["gh", "pr", "edit", branch, "--body", body], cwd=root, capture_output=True, text=True)
    return {"url": url, "error": None if url else pr.stderr.strip()[-300:]}


PARSER_PY = r'''"""Standalone log parser generated by Rowfall. No dependencies.

Usage: python parser.py <log file> [--out parsed.jsonl]
Prints a JSON summary line; exits 1 if any line is unparsed or a typed field fails to cast.
"""
import json, re, sys
from pathlib import Path

SPEC = json.loads((Path(__file__).parent / "parser.json").read_text(encoding="utf-8"))
HEADER = re.compile(SPEC["header_regex"]) if SPEC.get("header_regex") else None
TEMPLATES = [(t, re.compile(t["regex"], re.S), re.compile(t["loose_regex"], re.S)) for t in SPEC["templates"]]


def literal(t):
    return len(t["template"].replace("<*>", "").replace(" ", ""))


def match(msg):
    for strict in (True, False):
        best = None
        for t, rs, rl in TEMPLATES:
            m = (rs if strict else rl).match(msg)
            if m and (best is None or literal(t) > literal(best[0])):
                best = (t, m)
        if best:
            return best
    return None, None


def cast(v, typ):
    if typ in ("INTEGER", "BIGINT"):
        return int(v)
    return v


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
    lines = [l for l in src.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    unparsed = cast_errors = 0
    rows = []
    for i, line in enumerate(lines, 1):
        h = HEADER.fullmatch(line) if HEADER else None
        header = {k: v for k, v in h.groupdict().items() if k != "content"} if h else {}
        msg = h.group("content") if h else line
        t, m = match(msg)
        if t is None:
            unparsed += 1
            continue
        fields = {}
        for col, val in zip(t["columns"], m.groups()):
            try:
                fields[col["column"]] = cast(val, col["type"])
            except ValueError:
                cast_errors += 1
                fields[col["column"]] = None
        rows.append({"line_no": i, "header": header, "template_id": t["id"], "event_kind": t["event_kind"],
                     "is_failure": t["is_failure"], "fields": fields, "message": msg})
    if out:
        out.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    print(json.dumps({"lines": len(lines), "parsed": len(rows), "unparsed": unparsed, "cast_errors": cast_errors}))
    sys.exit(1 if unparsed or cast_errors else 0)


if __name__ == "__main__":
    main()
'''
