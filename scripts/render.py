"""Renders the numbers in README.md and site/data.json from results/*.json. Nothing is typed by hand."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    p = ROOT / "results" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def bench_rows():
    sie = load("bench_sie.json").get("systems", {})
    rnd = load("bench_random.json").get("systems", {})
    rows = []
    for s in sorted(set(sie) & set(rnd)):
        a, b = sie[s], rnd[s]
        rows.append({
            "system": s, "gt": a["gt_templates"], "lines": a["lines"],
            "drain": a["drain"], "sie": a["sie"], "random": b["random"],
        })
    return rows


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def llm_tokens(mode_row):
    u = mode_row.get("usage", {})
    return sum(v["tokens_in"] + v["tokens_out"] for k, v in u.items() if k.startswith("llm"))


def summary(rows):
    n_lines = sum(r["lines"] for r in rows)
    out = {
        "systems": len(rows),
        "lines": n_lines,
        "PA": {m: mean(r[m]["PA"] for r in rows) for m in ("sie", "random", "drain")},
        "GA": {m: mean(r[m]["GA"] for r in rows) for m in ("sie", "random", "drain")},
        "llm_calls": {m: sum(r[m]["llm_calls"] for r in rows) for m in ("sie", "random")},
        "llm_tokens": {m: sum(llm_tokens(r[m]) for r in rows) for m in ("sie", "random")},
        "wins_pa_vs_random": sum(r["sie"]["PA"] > r["random"]["PA"] + 1e-9 for r in rows),
        "ties_pa_vs_random": sum(abs(r["sie"]["PA"] - r["random"]["PA"]) <= 1e-9 for r in rows),
    }
    return out


def table(rows, s):
    lines = ["| System | Templates (truth) | Drain PA / GA | Random examples PA / GA | **SIE examples PA / GA** | LLM calls (SIE) |",
             "|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['system']} | {r['gt']} | {r['drain']['PA']:.3f} / {r['drain']['GA']:.3f} | "
                     f"{r['random']['PA']:.3f} / {r['random']['GA']:.3f} | **{r['sie']['PA']:.3f} / {r['sie']['GA']:.3f}** | "
                     f"{r['sie']['llm_calls']} |")
    lines.append(f"| **Mean ({s['systems']} systems)** | | {s['PA']['drain']:.3f} / {s['GA']['drain']:.3f} | "
                 f"{s['PA']['random']:.3f} / {s['GA']['random']:.3f} | **{s['PA']['sie']:.3f} / {s['GA']['sie']:.3f}** | "
                 f"{s['llm_calls']['sie']} |")
    return "\n".join(lines)


def cases_md(cs):
    out = []
    for c in cs.get("cases", []):
        cc = c["cross_check"]
        pr = (c.get("pr") or {}).get("url")
        out.append(f"**{c['title']}** ({c['system']}): _{c['question']}_")
        out.append("")
        for st in c["steps"]:
            out.append(f"- {'✅' if st['ok'] else '⛔'} {st['name']}: {st['summary']}")
        out.append(f"- Answer (top rows): `{json.dumps(cc['got'])}`")
        if pr:
            out.append(f"- Pull request: {pr}")
        out.append("")
    return "\n".join(out)


def main():
    rows = bench_rows()
    s = summary(rows) if rows else {}
    cs = load("cases.json")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = {}
    if rows:
        blocks["headline"] = (
            f"On **{s['systems']} real systems** from Loghub-2k ({s['lines']:,} production log lines with published "
            f"templates), Rowfall's parsers reach a mean **parsing accuracy of {s['PA']['sie']:.1%} against "
            f"{s['PA']['drain']:.1%} for Drain**, the standard non-LLM parser, and a mean **grouping accuracy of "
            f"{s['GA']['sie']:.1%} against {s['GA']['drain']:.1%}**. The frontier model is called "
            f"**{s['llm_calls']['sie']:,} times for {s['lines']:,} lines** (one call per new message shape, "
            f"{s['llm_calls']['sie'] / s['lines']:.3f} per line).\n\n"
            f"Switching SIE off (same agent, examples picked at random instead of by SIE encode + rerank) costs "
            f"**{(s['GA']['sie'] - s['GA']['random']) * 100:.1f} points of grouping accuracy** and adds {s['llm_calls']['random'] - s['llm_calls']['sie']:,} LLM calls; parsing accuracy is "
            f"higher with SIE on {s['wins_pa_vs_random']} of {s['systems']} systems, while the mean is "
            f"{s['PA']['sie']:.1%} vs {s['PA']['random']:.1%}. We report both."
        )
        blocks["bench"] = table(rows, s)
    if cs:
        blocks["cases"] = cases_md(cs)
    for name, text in blocks.items():
        readme = re.sub(rf"(<!-- {name}:start -->\n).*?(\n<!-- {name}:end -->)",
                        lambda m: m.group(1) + text + m.group(2), readme, flags=re.S)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    site = ROOT / "site"
    site.mkdir(exist_ok=True)
    (site / "data.json").write_text(json.dumps({"summary": s, "bench": rows, "cases": cs.get("cases", [])},
                                               default=str), encoding="utf-8")
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
