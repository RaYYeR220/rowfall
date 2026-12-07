"""Loghub-2k (corrected labels) loader: real production logs from 14 systems with ground truth."""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from pathlib import Path

SYSTEMS = [
    "Apache", "BGL", "HDFS", "HPC", "Hadoop", "HealthApp", "Linux",
    "Mac", "OpenSSH", "OpenStack", "Proxifier", "Spark", "Thunderbird", "Zookeeper",
]

DATA_DIR = Path(os.environ.get("ROWFALL_DATA", "data/loghub-2k"))


@dataclass
class Dataset:
    system: str
    raw: list[str]        # full raw lines (header + message)
    content: list[str]    # message part (Loghub "Content" column)
    gt_templates: list[str]
    gt_ids: list[str]


def load(system: str, data_dir: Path = DATA_DIR) -> Dataset:
    d = data_dir / system
    raw = (d / f"{system}_2k.log").read_text(encoding="utf-8", errors="replace").splitlines()
    content, tmpl, ids = [], [], []
    with open(d / f"{system}_2k.log_structured_corrected.csv", encoding="utf-8", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            content.append(row["Content"])
            tmpl.append(row["EventTemplate"])
            ids.append(row["EventId"])
    raw = raw[: len(content)]
    return Dataset(system, raw, content, tmpl, ids)
