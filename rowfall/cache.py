"""Content-addressed JSON cache so benchmark runs are reproducible and re-runs cost nothing."""

from __future__ import annotations

import hashlib
import json
import os
import threading
from pathlib import Path

_CACHE_DIR = Path(os.environ.get("ROWFALL_CACHE", ".cache"))
_lock = threading.Lock()


def key_for(*parts) -> str:
    blob = json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def get(ns: str, key: str):
    p = _CACHE_DIR / ns / key[:2] / f"{key}.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None
    return None


def put(ns: str, key: str, value) -> None:
    p = _CACHE_DIR / ns / key[:2] / f"{key}.json"
    with _lock:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
