"""OpenAI-compatible chat client for the frontier/planner model (cached + counted)."""

from __future__ import annotations

import os
import time

import requests

from . import cache
from .usage import USAGE

BASE_URL = os.environ.get("ROWFALL_LLM_BASE_URL", "https://api.venice.ai/api/v1")
TEMPLATE_MODEL = os.environ.get("ROWFALL_TEMPLATE_MODEL", "qwen3-235b-a22b-instruct-2507")
PLANNER_MODEL = os.environ.get("ROWFALL_PLANNER_MODEL", "qwen3-coder-480b-a35b-instruct-turbo")


class LLMError(RuntimeError):
    pass


def _key() -> str:
    k = os.environ.get("ROWFALL_LLM_API_KEY") or os.environ.get("VENICE_API_KEY")
    if not k:
        raise LLMError("No LLM API key: set ROWFALL_LLM_API_KEY (or VENICE_API_KEY).")
    return k


def chat(messages: list[dict], *, model: str = TEMPLATE_MODEL, max_tokens: int = 400,
         temperature: float = 0.0, tag: str = "llm", use_cache: bool = True) -> str:
    k = cache.key_for(model, messages, max_tokens, temperature)
    if use_cache:
        hit = cache.get("chat", k)
        if hit is not None:
            USAGE.add(f"{tag}:{model}", cached=True)
            return hit
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if "venice" in BASE_URL:
        body["venice_parameters"] = {"include_venice_system_prompt": False, "disable_thinking": True}
    last = None
    for attempt in range(10):
        try:
            r = requests.post(f"{BASE_URL}/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {_key()}"}, timeout=120)
            if r.status_code == 429 or r.status_code >= 500:
                last = LLMError(f"{r.status_code}: {r.text[:200]}")
                wait = float(r.headers.get("Retry-After") or 0) or min(30, 2 ** attempt)
                time.sleep(wait)
                continue
            if r.status_code != 200:
                raise LLMError(f"{r.status_code}: {r.text[:300]}")
            data = r.json()
            text = (data["choices"][0]["message"].get("content") or "").strip()
            u = data.get("usage") or {}
            USAGE.add(f"{tag}:{model}", tin=u.get("prompt_tokens", 0), tout=u.get("completion_tokens", 0))
            if use_cache:
                cache.put("chat", k, text)
            return text
        except requests.RequestException as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise LLMError(f"LLM call failed after retries: {last}")
