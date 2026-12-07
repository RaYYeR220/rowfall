# HDFS parser

14 templates. Generated and checked by Rowfall.

Run: `python parser.py <log file> --out parsed.jsonl`

## Needs review

The agent could not type these fields with confidence, so they stay text:

- `T3.value` e.g. ['blk_5792489080791696128', 'blk_1724757848743533110']
- `T11.value_3` e.g. ['/10.251.90.64:', '/10.251.91.159:']
- `T13.value` e.g. ['blk_-4980916519894289629', 'blk_-2827716238972737794']
- `T18.value_2` e.g. ['blk_-7571492020523929240']
