"""Same agent, different Gemini models — flash vs pro, thinking on vs off.

    python run.py

One prompt (a small logic puzzle). Watch answer quality, token usage, latency.
"""

from __future__ import annotations

import asyncio
import pathlib
import time

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import Agent  
from google.adk.runners import InMemoryRunner  
from google.genai import types  

PUZZLE = (
    "Three boxes are labelled 'apples', 'oranges', and 'apples+oranges'. Every label is "
    "wrong. You may pull ONE fruit from ONE box. Which box, and how do you deduce the rest?"
)


def make_agent(model: str, thinking_budget: int | None) -> Agent:
    cfg = None
    if thinking_budget is not None:
        cfg = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=thinking_budget)
        )
    return Agent(name="solver", model=model, instruction="Solve the puzzle. Be concise.",
                 generate_content_config=cfg)


async def ask(label: str, agent: Agent) -> None:
    runner = InMemoryRunner(agent=agent, app_name="models")
    s = await runner.session_service.create_session(app_name="models", user_id="u1")
    t0 = time.time()
    text, usage = "", None
    async for ev in runner.run_async(
        user_id="u1", session_id=s.id,
        new_message=types.Content(role="user", parts=[types.Part(text=PUZZLE)]),
    ):
        if ev.usage_metadata:
            usage = ev.usage_metadata
        if ev.is_final_response() and ev.content:
            text = "".join(p.text or "" for p in ev.content.parts).strip()
    dt = time.time() - t0
    tok = (f"prompt={usage.prompt_token_count} thoughts={getattr(usage,'thoughts_token_count',0)} "
           f"out={usage.candidates_token_count}") if usage else "?"
    print(f"\n### {label}  ({dt:.1f}s, {tok})\n{text[:400]}")


async def main() -> None:
    await ask("gemini-2.5-flash (default thinking)", make_agent("gemini-2.5-flash", None))
    await ask("gemini-2.5-flash (thinking OFF)", make_agent("gemini-2.5-flash", 0))
    await ask("gemini-2.5-pro", make_agent("gemini-2.5-pro", None))


if __name__ == "__main__":
    asyncio.run(main())
