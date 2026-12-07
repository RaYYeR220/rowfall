"""Per-run accounting of every model call (SIE and the frontier LLM)."""

from __future__ import annotations

import threading
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class Usage:
    calls: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    cached: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    tokens_in: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    tokens_out: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def add(self, key: str, *, tin: int = 0, tout: int = 0, cached: bool = False) -> None:
        with self._lock:
            if cached:
                self.cached[key] += 1
            else:
                self.calls[key] += 1
                self.tokens_in[key] += tin
                self.tokens_out[key] += tout

    def snapshot(self) -> dict:
        with self._lock:
            keys = sorted(set(self.calls) | set(self.cached))
            return {
                k: {
                    "calls": self.calls.get(k, 0),
                    "cached": self.cached.get(k, 0),
                    "tokens_in": self.tokens_in.get(k, 0),
                    "tokens_out": self.tokens_out.get(k, 0),
                }
                for k in keys
            }

    def reset(self) -> None:
        with self._lock:
            self.calls.clear()
            self.cached.clear()
            self.tokens_in.clear()
            self.tokens_out.clear()


USAGE = Usage()
