"""LiteLlm — the same agent through the LiteLLM wrapper.

    python run.py

We route to `vertex_ai/gemini-2.5-flash` (uses your existing Vertex ADC — no
extra key). The commented block shows the exact same pattern for Claude / OpenAI
/ Ollama; only the model string and the API-key env var change.
"""

from __future__ import annotations

import asyncio
import os
import pathlib

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import Agent  
from google.adk.models.lite_llm import LiteLlm  
from google.adk.runners import InMemoryRunner  
from google.genai import types  

# LiteLLM needs these for the vertex_ai/ provider
os.environ.setdefault("VERTEXAI_PROJECT", os.environ["GOOGLE_CLOUD_PROJECT"])
os.environ.setdefault("VERTEXAI_LOCATION", os.environ["GOOGLE_CLOUD_LOCATION"])

MODEL_STRING = "vertex_ai/gemini-2.5-flash"
# MODEL_STRING = "anthropic/claude-3-5-haiku-latest"   # + ANTHROPIC_API_KEY
# MODEL_STRING = "openai/gpt-4o-mini"                   # + OPENAI_API_KEY
# MODEL_STRING = "ollama_chat/llama3.1"                 # + OLLAMA_API_BASE=http://localhost:11434


def roll_and_describe(n: int) -> dict:
    """Return a list of n dice rolls (1-6)."""
    import random
    return {"rolls": [random.randint(1, 6) for _ in range(max(1, min(n, 10)))]}


agent = Agent(
    name="dice_agent",
    model=LiteLlm(model=MODEL_STRING),
    instruction="Use roll_and_describe for dice requests. Report the rolls and their sum.",
    tools=[roll_and_describe],
)


async def main() -> None:
    print(f"model: LiteLlm({MODEL_STRING})\n")
    runner = InMemoryRunner(agent=agent, app_name="litellm")
    s = await runner.session_service.create_session(app_name="litellm", user_id="u1")
    async for ev in runner.run_async(
        user_id="u1", session_id=s.id,
        new_message=types.Content(role="user", parts=[types.Part(text="Roll 4 dice for me.")]),
    ):
        for c in ev.get_function_calls():
            print(f"  [tool call] {c.name}({dict(c.args)})")
        for r in ev.get_function_responses():
            print(f"  [tool result] {r.response}")
        if ev.is_final_response() and ev.content:
            print("agent>", "".join(p.text or "" for p in ev.content.parts).strip())


if __name__ == "__main__":
    asyncio.run(main())
