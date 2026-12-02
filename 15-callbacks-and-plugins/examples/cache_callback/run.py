"""before_model response cache — a repeated question skips the model entirely.

    python run.py
"""

from __future__ import annotations

import asyncio
import pathlib
import time

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import LlmAgent  
from google.adk.models import LlmResponse  
from google.adk.runners import InMemoryRunner  
from google.genai import types  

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
    callback_context.state["temp:_cache_key"] = key      # stash for after_model
    return None


def cache_after(callback_context, llm_response) -> None:
    key = callback_context.state.get("temp:_cache_key")
    if key and llm_response.content and llm_response.content.parts:
        text = "".join(p.text or "" for p in llm_response.content.parts)
        if text:
            _CACHE[key] = text
    return None


agent = LlmAgent(
    name="faq", model="gemini-2.5-flash",
    instruction="Answer the question in one sentence.",
    before_model_callback=cache_before,
    after_model_callback=cache_after,
)


async def ask(runner, sid, text):
    t0 = time.time()
    out = ""
    async for ev in runner.run_async(
        user_id="u1", session_id=sid,
        new_message=types.Content(role="user", parts=[types.Part(text=text)]),
    ):
        if ev.is_final_response() and ev.content:
            out = "".join(p.text or "" for p in ev.content.parts).strip()
    print(f"user> {text}\nagent> {out}   ({time.time()-t0:.2f}s)\n")


async def main() -> None:
    runner = InMemoryRunner(agent=agent, app_name="cache")
    s = await runner.session_service.create_session(app_name="cache", user_id="u1")
    await ask(runner, s.id, "What is the capital of France?")   # miss -> model call
    await ask(runner, s.id, "What is the capital of France?")   # HIT  -> instant, no model
    await ask(runner, s.id, "what IS the Capital of france?")    # HIT (normalized key)


if __name__ == "__main__":
    asyncio.run(main())
