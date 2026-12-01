"""Roll-your-own model fallback (ADK's declarative RoutedLlm isn't in Python 2.8).

    python run.py

`FallbackLlm` wraps an ordered list of BaseLlm. It tries each in turn; if one
errors before producing output, it moves to the next.
"""

from __future__ import annotations

import asyncio
import pathlib

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import Agent  
from google.adk.models import BaseLlm  
from google.adk.models.google_llm import Gemini  
from google.adk.runners import InMemoryRunner  
from google.genai import types  
from pydantic import PrivateAttr  


class FallbackLlm(BaseLlm):
    model: str = "fallback"
    _chain: list[BaseLlm] = PrivateAttr(default_factory=list)

    def __init__(self, chain: list[BaseLlm], **kw):
        super().__init__(**kw)
        self._chain = chain

    async def generate_content_async(self, llm_request, stream: bool = False):
        last_err = None
        for i, llm in enumerate(self._chain):
            try:
                produced = False
                llm_request.model = llm.model          # point the request at THIS model
                async for resp in llm.generate_content_async(llm_request, stream):
                    produced = True
                    yield resp
                if produced:
                    if i:
                        print(f"  [fallback] served by chain[{i}] = {llm.model}")
                    return
            except Exception as e:  # noqa: BLE001
                last_err = e
                print(f"  [fallback] chain[{i}] ({llm.model}) failed: {str(e)[:70]} -> next")
        raise RuntimeError(f"all models failed; last error: {last_err}")


agent = Agent(
    name="resilient",
    model=FallbackLlm(chain=[
        Gemini(model="gemini-9.9-imaginary"),   # will 404
        Gemini(model="gemini-2.5-flash"),       # works
    ]),
    instruction="Answer in one sentence.",
)


async def main() -> None:
    runner = InMemoryRunner(agent=agent, app_name="fb")
    s = await runner.session_service.create_session(app_name="fb", user_id="u1")
    print("user> What is the capital of Australia?")
    async for ev in runner.run_async(
        user_id="u1", session_id=s.id,
        new_message=types.Content(role="user", parts=[types.Part(text="What is the capital of Australia?")]),
    ):
        if ev.is_final_response() and ev.content:
            print("agent>", "".join(p.text or "" for p in ev.content.parts).strip())


if __name__ == "__main__":
    asyncio.run(main())
