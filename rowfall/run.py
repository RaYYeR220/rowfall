"""CLI: run the onboarding agent on the three incident cases (+ the refusal) and write results/cases.json.

  python -m rowfall.run                 # all cases, PRs need approval at the prompt
  python -m rowfall.run --approve NAME  # pre-approve PRs as NAME (recorded in the action log)
  python -m rowfall.run --no-pr         # skip pull requests
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from . import cases, loghub
from .agent import Agent
from .bench import seed_library
from .env import load_env
from .parse import DemoLibrary
from .usage import USAGE


def main(argv=None):
    load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--approve", default=None, help="name of the human approving pull requests")
    ap.add_argument("--no-pr", action="store_true")
    ap.add_argument("--out", default="results/cases.json")
    a = ap.parse_args(argv)
    root = Path.cwd()

    def approve(agent: Agent):
        if a.no_pr:
            return None
        if a.approve:
            return a.approve
        print(f"\n  Open a pull request for parsers/{agent.slug}? Type your name to approve, Enter to decline: ", end="")
        name = input().strip()
        return name or None

    prev = json.loads(Path(a.out).read_text(encoding="utf-8")) if Path(a.out).exists() else {"cases": []}
    out = {"cases": [], "generated": time.strftime("%Y-%m-%d %H:%M")}
    todo = [c for c in cases.CASES if not a.only or c["id"] in a.only]
    for case in todo:
        print(f"\n=== {case['title']} ({case['system']}) ===")
        USAGE.reset()
        run_dir = Path("runs") / case["id"]
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "actions.jsonl").unlink(missing_ok=True)
        log_path = loghub.DATA_DIR / case["system"] / f"{case['system']}_2k.log"
        agent = Agent(case["system"], log_path, root, run_dir, approve=approve,
                      library=DemoLibrary(seed_library(case["system"])))
        t0 = time.time()
        raw, rows = agent.read_and_split()
        agent.derive(rows)
        agent.write_artifacts()
        parser_ok = agent.check_parser()
        agent.load()
        ans = agent.ask(case["question"])
        cmp = cases.compare(ans, case)
        agent.step("cross-check", cmp["ok"], f"{cmp['matched']}/{cmp['of']} top rows match an independent count "
                   "from Loghub's ground-truth templates", **{k: v for k, v in cmp.items() if k != "ok"})
        refusal = None
        if case["system"] == cases.REFUSAL["system"]:
            print(f"\n--- {cases.REFUSAL['title']} ---")
            refusal = agent.ask(cases.REFUSAL["question"], task=True)
        pr = agent.open_pr(f"Answered: _{case['question']}_\n\n```sql\n{ans.get('sql')}\n```") if parser_ok else None
        out["cases"].append({
            **{k: case[k] for k in ("id", "system", "title", "question")},
            "seconds": round(time.time() - t0, 1),
            "steps": [{"name": s.name, "ok": s.ok, "summary": s.summary,
                       "data": {k: v for k, v in s.data.items() if k != "events"}} for s in agent.steps],
            "answer": ans, "cross_check": cmp, "refusal": refusal, "pr": pr,
            "usage": USAGE.snapshot(),
            "actions": [json.loads(l) for l in (run_dir / "actions.jsonl").read_text(encoding="utf-8").splitlines()],
        })
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        done = {c["id"] for c in out["cases"]}
        order = [c["id"] for c in cases.CASES]
        merged = out["cases"] + [c for c in prev["cases"] if c["id"] not in done]
        merged.sort(key=lambda c: order.index(c["id"]) if c["id"] in order else 99)
        Path(a.out).write_text(json.dumps({**out, "cases": merged}, indent=1, default=str), encoding="utf-8")
    print(f"\nwrote {a.out}")


if __name__ == "__main__":
    main()
