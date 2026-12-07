"""Benchmark on Loghub-2k (corrected): Rowfall (SIE-picked examples) vs the same engine with
random examples (no SIE) vs Drain. Writes results/bench.json; README numbers are rendered from it."""

from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

from . import llm, loghub
from .baseline import drain
from .env import load_env
from .metrics import grouping_accuracy, parsing_accuracy
from .parse import Demo, DemoLibrary, parse, stats
from .usage import USAGE


def seed_library(target: str, per_system: int = 40, seed: int = 1) -> list[Demo]:
    """Examples from every OTHER Loghub system. The target system's labels are never used."""
    rng = random.Random(seed)
    demos: list[Demo] = []
    for s in loghub.SYSTEMS:
        if s == target:
            continue
        ds = loghub.load(s)
        first: dict[str, int] = {}
        for i, tid in enumerate(ds.gt_ids):
            first.setdefault(tid, i)
        idx = list(first.values())
        rng.shuffle(idx)
        for i in idx[:per_system]:
            demos.append(Demo(ds.content[i], ds.gt_templates[i], s))
    return demos


def run_system(system: str, modes: list[str], model: str) -> dict:
    ds = loghub.load(system)
    out = {"system": system, "lines": len(ds.content), "gt_templates": len(set(ds.gt_ids))}
    t0 = time.time()
    d_ids, d_tmpl = drain(ds.content)
    out["drain"] = {"GA": grouping_accuracy(d_ids, ds.gt_ids), "PA": parsing_accuracy(d_tmpl, ds.gt_templates),
                    "templates": len(set(d_ids)), "seconds": round(time.time() - t0, 2)}
    for mode in modes:
        USAGE.reset()
        t0 = time.time()
        lib = DemoLibrary(seed_library(system))
        res = parse(ds.content, lib, mode=mode, model=model)
        pred_t = [res.template_of(i) for i in range(len(ds.content))]
        out[mode] = {
            "GA": grouping_accuracy(res.assignment, ds.gt_ids),
            "PA": parsing_accuracy(pred_t, ds.gt_templates),
            **stats(res),
            "seconds": round(time.time() - t0, 1),
            "usage": USAGE.snapshot(),
        }
    return out


def main(argv=None) -> None:
    load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--systems", nargs="*", default=loghub.SYSTEMS)
    ap.add_argument("--modes", nargs="*", default=["sie", "random"])
    ap.add_argument("--model", default=llm.TEMPLATE_MODEL)
    ap.add_argument("--out", default="results/bench.json")
    a = ap.parse_args(argv)
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    prev = json.loads(path.read_text()) if path.exists() else {"systems": {}}
    for s in a.systems:
        r = run_system(s, a.modes, a.model)
        prev["systems"][s] = {**prev["systems"].get(s, {}), **r}
        line = f"{s:12s} drain GA={r['drain']['GA']:.3f} PA={r['drain']['PA']:.3f}"
        for m in a.modes:
            line += f" | {m} GA={r[m]['GA']:.3f} PA={r[m]['PA']:.3f} calls={r[m]['llm_calls']} tmpl={r[m]['templates']}/{r['gt_templates']}"
        print(line, flush=True)
        prev["model"] = a.model
        path.write_text(json.dumps(prev, indent=1))


if __name__ == "__main__":
    main()
