# OpenSSH parser

25 templates. Generated and checked by Rowfall.

Run: `python parser.py <log file> --out parsed.jsonl`

## Needs review

The agent could not type these fields with confidence, so they stay text:

- `T2.value` e.g. ['root', 'root']
- `T5.value_3` e.g. ['173.234.31.186', 'ec2-52-80-34-196.cn-north-1.compute.amazonaws.com.cn']
- `T20.value` e.g. ['0', 'admin']
- `T23.value_2` e.g. ['root', 'root']
- `T26.value` e.g. ['rhost=5.188.10.180', 'rhost=185.190.58.151']
- `T30.value` e.g. ['fztu']
