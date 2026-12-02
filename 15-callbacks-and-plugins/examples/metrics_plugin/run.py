"""A BasePlugin that counts model/tool calls across the whole app.

    python run.py
"""

from __future__ import annotations

import asyncio
import pathlib

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import LlmAgent  
from google.adk.plugins.base_plugin import BasePlugin  
from google.adk.runners import InMemoryRunner  
from google.genai import types  


class MetricsPlugin(BasePlugin):
    def __init__(self) -> None:
        super().__init__(name="metrics")
        self.model_calls = 0
        self.tool_calls = 0
        self.prompt_tokens = 0
        self.output_tokens = 0

    async def before_model_callback(self, *, callback_context, llm_request):
        self.model_calls += 1
        return None

    async def after_model_callback(self, *, callback_context, llm_response):
        u = getattr(llm_response, "usage_metadata", None)
        if u:
            self.prompt_tokens += u.prompt_token_count or 0
            self.output_tokens += u.candidates_token_count or 0
        return None

    async def before_tool_callback(self, *, tool, tool_args, tool_context):
        self.tool_calls += 1
        print(f"  [plugin] tool #{self.tool_calls}: {tool.name}({tool_args})")
        return None


def weather(city: str) -> dict:
    """Fake weather."""
    return {"city": city, "temp_c": 21}


def timezone(city: str) -> dict:
    """Fake timezone."""
    return {"city": city, "tz": "local"}


agent = LlmAgent(
    name="assistant", model="gemini-2.5-flash",
    instruction="Use the tools. Answer the user's question about weather and time together.",
    tools=[weather, timezone],
)


async def main() -> None:
    metrics = MetricsPlugin()
    runner = InMemoryRunner(agent=agent, app_name="metrics", plugins=[metrics])
    s = await runner.session_service.create_session(app_name="metrics", user_id="u1")
    async for ev in runner.run_async(
        user_id="u1", session_id=s.id,
        new_message=types.Content(role="user", parts=[types.Part(
            text="What's the weather and the timezone in Oslo?")]),
    ):
        if ev.is_final_response() and ev.content:
            print("agent>", "".join(p.text or "" for p in ev.content.parts).strip())

    print(f"\n--- metrics ---")
    print(f"model calls : {metrics.model_calls}")
    print(f"tool calls  : {metrics.tool_calls}")
    print(f"tokens      : prompt={metrics.prompt_tokens} output={metrics.output_tokens}")


if __name__ == "__main__":
    asyncio.run(main())
