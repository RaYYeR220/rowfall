# Hadoop parser

116 templates. Generated and checked by Rowfall.

Run: `python parser.py <log file> --out parsed.jsonl`

## Needs review

The agent could not type these fields with confidence, so they stay text:

- `T2.value` e.g. ['DFSClient_NONMAPREDUCE_1537864556_1', 'DFSClient_NONMAPREDUCE_1537864556_1']
- `T3.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000000_0']
- `T3.value_2` e.g. ['0.023958297', '0.065791264']
- `T5.value` e.g. ['msra-sa-41', 'msra-sa-41']
- `T8.value` e.g. ['MSRA-SA-39.fareast.corp.microsoft.com', 'MSRA-SA-41.fareast.corp.microsoft.com']
- `T9.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T10.value` e.g. ['1445144423722_0020', '1445144423722_0020']
- `T12.value` e.g. ['task_1445144423722_0020_m_000000', 'task_1445144423722_0020_m_000001']
- `T14.value` e.g. ['container_1445144423722_0020_01_000002', 'container_1445144423722_0020_01_000003']
- `T14.value_2` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T15.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T16.value` e.g. ['container_1445144423722_0020_01_000002', 'container_1445144423722_0020_01_000003']
- `T16.value_2` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T17.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T18.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T19.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T20.value` e.g. ['task_1445144423722_0020_m_000000', 'task_1445144423722_0020_m_000001']
- `T21.value` e.g. ['task_1445144423722_0020_m_000000', 'task_1445144423722_0020_m_000001']
- `T22.value` e.g. ['job_1445144423722_0020', 'job_1445144423722_0020']
- `T23.value` e.g. ['1445144423722_0020_m_000002', '1445144423722_0020_m_000003']
- `T24.value` e.g. ['1445144423722_0020_m_000002', '1445144423722_0020_m_000003']
- `T24.value_2` e.g. ['1445144423722_0020_m_000000_0', '1445144423722_0020_m_000001_0']
- `T25.value` e.g. ['04DN8IQ.fareast.corp.microsoft.com', 'MININT-FNANLI5.fareast.corp.microsoft.com']
- `T26.value` e.g. ['attempt_1445144423722_0020_m_000000_0', 'attempt_1445144423722_0020_m_000001_0']
- `T26.value_2` e.g. ['container_1445144423722_0020_01_000002', 'container_1445144423722_0020_01_000003']
- `T26.value_3` e.g. ['04DN8IQ.fareast.corp.microsoft.com', 'MININT-FNANLI5.fareast.corp.microsoft.com']
- `T28.value` e.g. ['1445144423722_0020_m_000002_0', '1445144423722_0020_m_000002_0']
- `T28.value_2` e.g. ['MININT-FNANLI5', 'MININT-FNANLI5']
- `T28.value_3` e.g. ['msra-sa-41', 'msra-sa-41']
- `T29.value` e.g. ['msra-sa-41', 'msra-sa-41']
