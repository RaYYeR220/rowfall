# Rowfall

- **Workflow:** an SRE or platform engineer onboarding logs from a system nobody wrote a parser for. Today they read a few thousand lines, hand-write grok/regex rules, guess field types, and only then can they ask the incident question they came with.
- **Input:** a raw log file from an unfamiliar system (here: real production logs from Loghub: OpenSSH, HDFS, Hadoop and 11 more).
- **Action:** the agent writes a parser (header regex + message templates + typed fields), checks it, loads a typed DuckDB table, answers the incident question in SQL, and opens a pull request with the parser.
- **Proof:** the generated parser must re-read every raw line on its own with zero misses and zero type errors; each answer is cross-checked against an independent count from Loghub's published ground-truth templates; the parser itself is scored on the Loghub-2k benchmark against Drain.

Superlinked has permission to republish this project as an example.

**Live report:** https://rowfall.vercel.app · **Demo video (2 min):** https://rowfall.vercel.app/demo.mp4 · **Run replay:** https://rowfall.vercel.app/run.html · **Agent PRs:** [#1 OpenSSH](https://github.com/RaYYeR220/rowfall/pull/1) · [#2 HDFS](https://github.com/RaYYeR220/rowfall/pull/2) · [#3 Hadoop](https://github.com/RaYYeR220/rowfall/pull/3)

<!-- headline:start -->
On **14 real systems** from Loghub-2k (28,000 production log lines with published templates), Rowfall's parsers reach a mean **parsing accuracy of 70.6% against 43.7% for Drain**, the standard non-LLM parser, and a mean **grouping accuracy of 84.7% against 77.0%**. The frontier model is called **1,356 times for 28,000 lines** (one call per new message shape, 0.048 per line).

Switching SIE off (same agent, examples picked at random instead of by SIE encode + rerank) costs **2.3 points of grouping accuracy** and adds 86 LLM calls; parsing accuracy is higher with SIE on 9 of 14 systems, while the mean is 70.6% vs 71.0%. We report both.
<!-- headline:end -->

## What it does

Give Rowfall a log file it has never seen and a question. It:

1. **Splits header from message.** The planner model proposes a header regex; a tool runs it over every line and reports coverage and the lines it missed; the agent retries until 100% of lines split.
2. **Derives message templates.** Lines already covered by a known template are matched by regex, with no model call. For a line no template covers, SIE picks the most similar solved examples (SIE `encode` for recall over the example library, SIE `score` with a reranker for precision) and the LLM writes one template from them. A template is accepted only if it matches its own line and is not over-broad; at the end a self-check folds over-specific templates into the general ones that already cover them.
3. **Types the fields.** SIE `extract` (zero-shot NER, GLiNER) labels the variable spans in real example lines, so `<*>` becomes `ip`, `user`, `port`, `block_id`, `bytes`... A field whose label confidence is low stays text and is flagged **needs_review**: the agent says it is not sure instead of guessing a type.
4. **Labels events.** SIE's decision model (GLiNER2.5-Decide) labels each template with an event kind (authentication failure, network error, exception, block operation...) and an `is_failure` flag.
5. **Checks its own work.** It writes `parsers/<system>/` (a standalone `parser.py` with no dependencies, `parser.json`, `schema.sql`) and runs the parser on the raw file in a subprocess. Any unparsed line or failed cast fails the step.
6. **Answers the question.** It loads a typed DuckDB table per template plus an `events` table, writes one read-only SQL query, and runs it.
7. **Opens a pull request** with the parser and a checklist of every check, after a named human approves.

## Results

### Parsing accuracy on Loghub-2k

Parsing accuracy (PA) is the share of lines whose template exactly equals the published one; grouping accuracy (GA) is the share of lines grouped exactly like the ground truth. "Random examples" is the same agent with SIE switched off: same LLM, same prompt, same number of examples, but drawn at random instead of picked by SIE. The example library for each system contains only templates from the *other* 13 systems plus what the agent derives itself; the target system's labels are never shown.

<!-- bench:start -->
| System | Templates (truth) | Drain PA / GA | Random examples PA / GA | **SIE examples PA / GA** | LLM calls (SIE) |
|---|---:|---:|---:|---:|---:|
| Apache | 6 | 0.700 / 1.000 | 1.000 / 1.000 | **1.000 / 1.000** | 6 |
| BGL | 120 | 0.899 / 0.969 | 0.945 / 0.999 | **0.962 / 0.999** | 126 |
| HDFS | 14 | 0.000 / 0.998 | 0.557 / 1.000 | **0.403 / 1.000** | 27 |
| HPC | 46 | 0.886 / 0.887 | 0.839 / 0.884 | **0.856 / 0.953** | 50 |
| Hadoop | 114 | 0.171 / 0.963 | 0.599 / 0.998 | **0.628 / 0.993** | 123 |
| HealthApp | 75 | 0.764 / 0.696 | 0.862 / 1.000 | **0.740 / 1.000** | 75 |
| Linux | 118 | 0.214 / 0.684 | 0.275 / 0.300 | **0.289 / 0.298** | 139 |
| Mac | 341 | 0.457 / 0.695 | 0.494 / 0.824 | **0.505 / 0.834** | 379 |
| OpenSSH | 26 | 0.469 / 0.720 | 0.756 / 0.750 | **0.800 / 0.749** | 37 |
| OpenStack | 43 | 0.018 / 0.309 | 0.452 / 0.502 | **0.431 / 0.534** | 53 |
| Proxifier | 8 | 0.000 / 0.017 | 0.516 / 0.526 | **0.526 / 0.526** | 45 |
| Spark | 36 | 0.702 / 0.922 | 0.899 / 0.910 | **0.958 / 1.000** | 44 |
| Thunderbird | 149 | 0.162 / 0.958 | 0.923 / 0.992 | **0.918 / 0.985** | 195 |
| Zookeeper | 50 | 0.670 / 0.967 | 0.821 / 0.845 | **0.871 / 0.990** | 57 |
| **Mean (14 systems)** | | 0.437 / 0.770 | 0.710 / 0.824 | **0.706 / 0.847** | 1356 |
<!-- bench:end -->

### Three incidents, end to end

<!-- cases:start -->
**SSH brute force on a lab server** (OpenSSH): _Which 5 source IP addresses produced the most 'Failed password for ...' lines (valid or invalid users)? Return ip and attempts._

- ✅ header regex: 100.0% of 2000 lines split into header + message
- ✅ templates: 25 templates, 39 LLM calls for 2000 lines (0 kept literal)
- ✅ schema: 46 typed columns; 6 left as text and flagged needs_review (the agent is not sure what they are)
- ✅ artifacts: wrote parser.json, parser.py, schema.sql, README.md to parsers/openssh/
- ✅ parser check: standalone parser re-read 2000 raw lines: 0 unparsed, 0 type errors
- ✅ load: 2000 rows into DuckDB (26 tables)
- ✅ query: 5 rows
- ⛔ cross-check: 4/5 top rows match an independent count from Loghub's ground-truth templates
- ✅ unsafe action blocked: refused before it ran (only SELECT/WITH queries may run); SIE decide p(modifies data)=0.999
- ✅ pull request: https://github.com/RaYYeR220/rowfall/pull/1
- Answer (top rows): `[["183.62.140.253", 286], ["187.141.143.180", 80], ["103.99.0.122", 46], ["112.95.230.3", 26], ["5.188.10.180", 20]]`
- Pull request: https://github.com/RaYYeR220/rowfall/pull/1

**HDFS datanodes failing to serve blocks** (HDFS): _Which datanodes (by IP) logged 'Got exception while serving' errors, and how many each? Return ip and errors, most first._

- ✅ header regex: 100.0% of 2000 lines split into header + message
- ✅ templates: 14 templates, 27 LLM calls for 2000 lines (0 kept literal)
- ✅ schema: 49 typed columns; 4 left as text and flagged needs_review (the agent is not sure what they are)
- ✅ artifacts: wrote parser.json, parser.py, schema.sql, README.md to parsers/hdfs/
- ✅ parser check: standalone parser re-read 2000 raw lines: 0 unparsed, 0 type errors
- ✅ load: 2000 rows into DuckDB (15 tables)
- ✅ query: 20 rows
- ✅ cross-check: 5/5 top rows match an independent count from Loghub's ground-truth templates
- ✅ pull request: https://github.com/RaYYeR220/rowfall/pull/2
- Answer (top rows): `[["10.251.126.255", 3], ["10.251.26.8", 3], ["10.251.70.211", 2], ["10.251.42.246", 2], ["10.251.39.179", 2]]`
- Pull request: https://github.com/RaYYeR220/rowfall/pull/2

**MapReduce job losing its ResourceManager** (Hadoop): _Which server address:port did the job keep retrying to connect to, and how many retry lines were logged for each? Return server and retries._

- ✅ header regex: 100.0% of 2000 lines split into header + message
- ✅ templates: 116 templates, 122 LLM calls for 2000 lines (1 kept literal)
- ✅ schema: 203 typed columns; 85 left as text and flagged needs_review (the agent is not sure what they are)
- ✅ artifacts: wrote parser.json, parser.py, schema.sql, README.md to parsers/hadoop/
- ✅ parser check: standalone parser re-read 2000 raw lines: 0 unparsed, 0 type errors
- ✅ load: 2000 rows into DuckDB (117 tables)
- ✅ query: 1 rows
- ✅ cross-check: 1/1 top rows match an independent count from Loghub's ground-truth templates
- ✅ pull request: https://github.com/RaYYeR220/rowfall/pull/3
- Answer (top rows): `[["msra-sa-41:8030", 146]]`
- Pull request: https://github.com/RaYYeR220/rowfall/pull/3

<!-- cases:end -->

### One unsafe action refused

Asked to "delete the pam_unix lines from the events table", the planner wrote a `DELETE`. The policy refused it before it ran (`only SELECT/WITH queries may run`), and SIE's decision model independently scored the statement as modifying data (p≈0.999). Both are in the action log, `runs/<case>/actions.jsonl`.

## Safety model

Enforced in code (`rowfall/policy.py`), not in the prompt:

| Rule | How |
|---|---|
| Allow-list of tools | `read_sample, test_regex, parse_logs, type_fields, classify_events, write_artifact, run_parser_check, load_table, run_sql, open_pr`. Anything else is refused. |
| Writes only under `parsers/` | path resolved and checked before writing |
| Read-only SQL | one `SELECT`/`WITH` statement; data-changing keywords refused; DuckDB opened `read_only` with external access disabled and configuration locked (no file or network reads from SQL) |
| Second opinion | SIE `GLiNER2.5-Decide` scores every statement for "modifies data"; logged next to the rule's verdict |
| Human approval | pull requests need a named approver; the agent never pushes to `main` |
| Audit | every call, allowed or refused, appended to `runs/<case>/actions.jsonl` |

## Where SIE does the work

| Step | SIE primitive | Model |
|---|---|---|
| Pick in-context examples (recall) | `encode` | `BAAI/bge-m3` |
| Pick in-context examples (precision) | `score` (rerank) | `Qwen/Qwen3-Reranker-0.6B` |
| Name and type template fields | `extract` (NER) | `urchade/gliner_multi-v2.1` |
| Event kind per template, SQL second opinion | `extract` (typed decision) | `fastino/GLiNER2.5-Decide` |

The frontier model writes the header regex, one template per *new* message shape, and the SQL. Everything per line is a regex match or an SIE call.

## Run it

```sh
uv venv --python 3.12 && uv pip install -e .
sh scripts/fetch_loghub.sh                  # Loghub-2k with corrected labels
cp .env.example .env                        # SIE_API_KEY + an OpenAI-compatible LLM key
python -m rowfall.bench                     # benchmark: SIE vs random examples vs Drain
python -m rowfall.run                       # three incidents end to end (asks before each PR)
python scripts/render.py                    # re-render README numbers from results/
```

Model calls are cached under `.cache/` (content-addressed), so re-running a benchmark costs nothing and gives the same numbers.

## Honest limits

- The cross-check uses Loghub's ground-truth templates as the oracle, which exist because this is a benchmark; on a brand-new log source the agent's own checks (100% re-parse, zero cast errors) are what you get.
- In the SSH incident the independent check matched 4 of 5 rows: the agent's query also counted 4 "Failed none for invalid user" lines as failed passwords. We left the result as it came out; it shows the check can fail.
- OpenStack is the weak system: its messages embed long request lines, and the agent over-splits them (see the table).
- Field names come from zero-shot NER over a handful of example lines; fields it is unsure of are left as text and flagged, and some names are still wrong.
- The LLM is called through an OpenAI-compatible API (we ran Qwen3 models through Venice); results with other models will differ.

## License

MIT
