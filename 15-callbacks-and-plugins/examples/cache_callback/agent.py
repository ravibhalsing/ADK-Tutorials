"""Module 15 · Example 2 — before_model response cache, packaged for `adk web` / `adk run`.

A repeated (normalized) question is answered from an in-memory cache and the
model is skipped. Watch the terminal running `adk web` for [cache HIT] lines.

Run (from …/15-callbacks-and-plugins/examples):
    adk web                       # pick "cache_callback", then ask twice:
                                  #   What is the capital of France?
                                  #   what IS the Capital of france?
    adk run cache_callback
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent
from google.adk.models import LlmResponse
from google.genai import types

MODEL = os.environ.get("MODEL", "gemini-2.5-flash")
_CACHE: dict[str, str] = {}


def _last_user_text(llm_request) -> str:
    for c in reversed(llm_request.contents or []):
        if c.role == "user":
            return "".join(p.text or "" for p in (c.parts or [])).strip().lower()
    return ""


def cache_before(callback_context, llm_request) -> LlmResponse | None:
    key = _last_user_text(llm_request)
    if key in _CACHE:
        print(f"  [cache HIT] '{key}'")
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text=_CACHE[key])]))
    print(f"  [cache MISS] '{key}'")
    callback_context.state["temp:_cache_key"] = key      # stash for after_model
    return None


def cache_after(callback_context, llm_response) -> None:
    key = callback_context.state.get("temp:_cache_key")
    if key and llm_response.content and llm_response.content.parts:
        text = "".join(p.text or "" for p in llm_response.content.parts)
        if text:
            _CACHE[key] = text
    return None


root_agent = LlmAgent(
    name="faq",
    model=MODEL,
    description="One-sentence FAQ agent with a before_model response cache.",
    instruction="Answer the question in one sentence.",
    before_model_callback=cache_before,
    after_model_callback=cache_after,
)
