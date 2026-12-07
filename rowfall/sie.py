"""Thin wrapper over the SIE SDK: encode, score (rerank), extract (NER / typed decisions).

Every call is cached on disk (content-addressed) and counted in USAGE, so the benchmark
numbers are reproducible and the per-run model bill is visible.
"""

from __future__ import annotations

import os
import threading

import numpy as np

from . import cache
from .usage import USAGE

EMBED_MODEL = os.environ.get("ROWFALL_EMBED_MODEL", "BAAI/bge-m3")
RERANK_MODEL = os.environ.get("ROWFALL_RERANK_MODEL", "Qwen/Qwen3-Reranker-0.6B")
NER_MODEL = os.environ.get("ROWFALL_NER_MODEL", "urchade/gliner_multi-v2.1")
DECIDE_MODEL = os.environ.get("ROWFALL_DECIDE_MODEL", "fastino/GLiNER2.5-Decide")

_client = None
_client_lock = threading.Lock()


def client():
    global _client
    with _client_lock:
        if _client is None:
            from sie_sdk import SIEClient

            base = os.environ.get("SIE_BASE_URL") or None
            _client = SIEClient(base, api_key=os.environ.get("SIE_API_KEY"), timeout_s=900)
        return _client


def _get(obj, name, default=None):
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def encode(texts: list[str], *, model: str = EMBED_MODEL, batch: int = 64) -> np.ndarray:
    """Dense, L2-normalised embeddings for a list of texts (cached per text)."""
    out: list[np.ndarray | None] = [None] * len(texts)
    todo: list[int] = []
    for i, t in enumerate(texts):
        hit = cache.get("encode", cache.key_for(model, t))
        if hit is not None:
            out[i] = np.asarray(hit, dtype=np.float32)
            USAGE.add(f"sie.encode:{model}", cached=True)
        else:
            todo.append(i)
    for s in range(0, len(todo), batch):
        idx = todo[s : s + batch]
        res = client().encode(model, [{"text": texts[i]} for i in idx], output_types=["dense"])
        if not isinstance(res, list):
            res = [res]
        USAGE.add(f"sie.encode:{model}", tin=sum(len(texts[i]) // 4 for i in idx))
        for i, r in zip(idx, res):
            dense = _get(r, "dense")
            vec = np.asarray(_get(dense, "values", dense), dtype=np.float32).reshape(-1)
            vec = vec / (np.linalg.norm(vec) + 1e-9)
            cache.put("encode", cache.key_for(model, texts[i]), vec.tolist())
            out[i] = vec
    return np.stack(out) if out else np.zeros((0, 1), dtype=np.float32)


def score(query: str, items: list[str], *, model: str = RERANK_MODEL) -> list[float]:
    """Cross-encoder relevance of each item to the query, in input order."""
    k = cache.key_for(model, query, items)
    hit = cache.get("score", k)
    if hit is not None:
        USAGE.add(f"sie.score:{model}", cached=True)
        return hit
    res = client().score(model, {"text": query}, [{"id": str(i), "text": t} for i, t in enumerate(items)])
    USAGE.add(f"sie.score:{model}", tin=(len(query) + sum(len(t) for t in items)) // 4)
    scores = [0.0] * len(items)
    for e in _get(res, "scores", []) or []:
        scores[int(_get(e, "item_id"))] = float(_get(e, "score"))
    cache.put("score", k, scores)
    return scores


def entities(texts: list[str], labels: list[str], *, model: str = NER_MODEL) -> list[list[dict]]:
    """Zero-shot NER (GLiNER family): spans with label, score and char offsets."""
    out: list[list[dict] | None] = [None] * len(texts)
    todo = []
    for i, t in enumerate(texts):
        hit = cache.get("ner", cache.key_for(model, t, labels))
        if hit is not None:
            out[i] = hit
            USAGE.add(f"sie.extract:{model}", cached=True)
        else:
            todo.append(i)
    for s in range(0, len(todo), 16):
        idx = todo[s : s + 16]
        res = client().extract(model, [{"text": texts[i]} for i in idx], labels=labels)
        if not isinstance(res, list):
            res = [res]
        USAGE.add(f"sie.extract:{model}", tin=sum(len(texts[i]) // 4 for i in idx))
        for i, r in zip(idx, res):
            ents = [
                {
                    "text": _get(e, "text"),
                    "label": _get(e, "label"),
                    "score": float(_get(e, "score", 0.0)),
                    "start": int(_get(e, "start", -1)),
                    "end": int(_get(e, "end", -1)),
                }
                for e in (_get(r, "entities") or [])
            ]
            cache.put("ner", cache.key_for(model, texts[i], labels), ents)
            out[i] = ents
    return [o or [] for o in out]


def decide(texts: list[str], labels: list[str], *, model: str = DECIDE_MODEL) -> list[dict[str, float]]:
    """Typed decision: a probability for every label, per text (GLiNER2.5-Decide)."""
    out: list[dict | None] = [None] * len(texts)
    todo = []
    for i, t in enumerate(texts):
        hit = cache.get("decide", cache.key_for(model, t, labels))
        if hit is not None:
            out[i] = hit
            USAGE.add(f"sie.decide:{model}", cached=True)
        else:
            todo.append(i)
    for s in range(0, len(todo), 16):
        idx = todo[s : s + 16]
        res = client().extract(model, [{"text": texts[i][:1500]} for i in idx], labels=labels)
        if not isinstance(res, list):
            res = [res]
        USAGE.add(f"sie.decide:{model}", tin=sum(min(len(texts[i]), 1500) // 4 for i in idx))
        for i, r in zip(idx, res):
            probs = {lab: 0.0 for lab in labels}
            for c in _get(r, "classifications") or []:
                probs[_get(c, "label")] = float(_get(c, "score", 0.0))
            cache.put("decide", cache.key_for(model, texts[i], labels), probs)
            out[i] = probs
    return [o or {} for o in out]
