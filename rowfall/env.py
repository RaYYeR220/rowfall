"""Environment loading: reads KEY=VALUE files without executing them."""

from __future__ import annotations

import os
from pathlib import Path


def load_env_file(path: str | os.PathLike) -> None:
    p = Path(path).expanduser()
    if not p.exists():
        return
    for raw in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_env() -> None:
    load_env_file(Path.cwd() / ".env")
    extra = os.environ.get("ROWFALL_ENV_FILE")
    if extra:
        load_env_file(extra)
