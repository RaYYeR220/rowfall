# Review Rowfall in five minutes

1. **See it work.** Open the run replay, https://rowfall.vercel.app/run.html. It replays the recorded run of all three incidents from `results/cases.json`: every step, the SQL the agent ran, the answer, the cross-check and the refused `DELETE`.
2. **Check what it shipped.** Open the agent's pull requests: [#1 OpenSSH](https://github.com/RaYYeR220/rowfall/pull/1), [#2 HDFS](https://github.com/RaYYeR220/rowfall/pull/2), [#3 Hadoop](https://github.com/RaYYeR220/rowfall/pull/3). Each adds `parsers/<system>/` with a standalone `parser.py` (no dependencies), `parser.json`, `schema.sql` and a README listing the fields the agent was not sure about. The PR body is the agent's own checklist.
3. **Re-run a parser yourself** (no keys needed):
   ```sh
   git fetch origin parsers/hdfs && git checkout origin/parsers/hdfs -- parsers/hdfs
   sh scripts/fetch_loghub.sh
   python parsers/hdfs/parser.py data/loghub-2k/HDFS/HDFS_2k.log --out parsed.jsonl
   # {"lines": 2000, "parsed": 2000, "unparsed": 0, "cast_errors": 0}
   ```
4. **Check the benchmark.** `results/bench_sie.json` and `results/bench_random.json` hold every per-system number in the README; `scripts/render.py` writes the README tables from them. `python -m rowfall.bench` re-runs it (model calls are cached under `.cache/`, so a second run is free and identical).
5. **Check the safety rules.** `rowfall/policy.py` is the whole policy. The action log for each incident is written to `runs/<case>/actions.jsonl` when you run `python -m rowfall.run`; the refused `DELETE` and SIE's p=0.999 "modifies data" score are in `results/cases.json` under `refusal`.

| Requirement | Where |
|---|---|
| Real target | Loghub-2k: real production logs from 14 systems, 2,000 lines each, with published templates |
| Uses SIE | `rowfall/sie.py`: encode (bge-m3), score (Qwen3-Reranker-0.6B), extract (GLiNER multi v2.1), decide (GLiNER2.5-Decide) |
| Acts through tools | `rowfall/agent.py` `Agent.tool()`; every call passes `policy.check` first |
| Checks its own work | parser re-reads every raw line in a subprocess; answers cross-checked against ground truth |
| Doesn't break anything | `rowfall/policy.py`: allow-list, writes only under `parsers/`, read-only SQL, named PR approval, action log |
| Three real cases | OpenSSH, HDFS, Hadoop incidents in `results/cases.json` |
| A measured number | README "Results": parsing/grouping accuracy vs Drain and vs the same agent with SIE off |
| Unsafe action blocked | the `DELETE` request, refused before it ran |
