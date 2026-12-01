"""Custom BaseLlm — plug any inference backend into ADK.

    python run.py

`ReverseLlm` is a toy "model" that just reverses the user's text (no network,
no API key). It shows the BaseLlm contract and LLMRegistry registration.
Replace the body of generate_content_async with a real HTTP call / local model.
"""

from __future__ import annotations

import asyncio
import pathlib

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import Agent  
from google.adk.models import BaseLlm, LlmResponse  
from google.adk.models.registry import LLMRegistry  
from google.adk.runners import InMemoryRunner  
from google.genai import types  


class ReverseLlm(BaseLlm):
    model: str = "reverse-llm-v1"

    @classmethod
    def supported_models(cls) -> list[str]:
        return [r"reverse-llm.*"]        # string ids matching this regex resolve here

    async def generate_content_async(self, llm_request, stream: bool = False):
        # find the last user text in the request
        user_text = ""
        for content in reversed(llm_request.contents or []):
            if content.role == "user":
                user_text = "".join(p.text or "" for p in (content.parts or []))
                break
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=user_text[::-1])])
        )


LLMRegistry.register(ReverseLlm)


async def main() -> None:
    # a) use the class directly
    agent_a = Agent(name="a", model=ReverseLlm(), instruction="(ignored)")
    # b) use it by string id, thanks to supported_models() + register()
    agent_b = Agent(name="b", model="reverse-llm-v1", instruction="(ignored)")

    for label, agent in [("direct object", agent_a), ("by string id", agent_b)]:
        runner = InMemoryRunner(agent=agent, app_name="custom")
        s = await runner.session_service.create_session(app_name="custom", user_id="u1")
        async for ev in runner.run_async(
            user_id="u1", session_id=s.id,
            new_message=types.Content(role="user", parts=[types.Part(text="Hello, ADK!")]),
        ):
            if ev.is_final_response() and ev.content:
                print(f"[{label}] 'Hello, ADK!' -> "
                      f"{''.join(p.text or '' for p in ev.content.parts)!r}")


if __name__ == "__main__":
    asyncio.run(main())
