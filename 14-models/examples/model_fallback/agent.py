"""Module 14 · Example 4 — roll-your-own model fallback, packaged for `adk web` / `adk run`.

`FallbackLlm` wraps an ordered list of BaseLlm and tries each in turn. If one
errors before producing output, it moves to the next. The first model in the chain
doesn't exist (404), so every reply is served by gemini-2.5-flash. Watch the
terminal running `adk web` for the [fallback] log lines.

Run (from …/14-models/examples):
    adk web                       # pick "model_fallback",
                                  # type: What is the capital of Australia?
    adk run model_fallback
"""

from __future__ import annotations

import os

from google.adk.agents import Agent
from google.adk.models import BaseLlm
from google.adk.models.google_llm import Gemini
from pydantic import PrivateAttr

MODEL = os.environ.get("MODEL", "gemini-2.5-flash")


class FallbackLlm(BaseLlm):
    model: str = "fallback"
    _chain: list[BaseLlm] = PrivateAttr(default_factory=list)

    def __init__(self, chain: list[BaseLlm], **kw):
        super().__init__(**kw)
        self._chain = chain

    async def generate_content_async(self, llm_request, stream: bool = False):
        last_err = None
        for i, llm in enumerate(self._chain):
            produced = False
            try:
                llm_request.model = llm.model          # point the request at THIS model
                async for resp in llm.generate_content_async(llm_request, stream):
                    produced = True
                    yield resp
                if produced:
                    if i:
                        print(f"  [fallback] served by chain[{i}] = {llm.model}")
                    return
            except Exception as e:  # noqa: BLE001
                if produced:            # never switch models mid-stream
                    raise
                last_err = e
                print(f"  [fallback] chain[{i}] ({llm.model}) failed: {str(e)[:70]} -> next")
        raise RuntimeError(f"all models failed; last error: {last_err}")


root_agent = Agent(
    name="resilient",
    model=FallbackLlm(chain=[
        Gemini(model="gemini-9.9-imaginary"),   # will 404
        Gemini(model=MODEL),                    # works
    ]),
    description="Answers in one sentence; falls back to a working model on error.",
    instruction="Answer in one sentence.",
)
