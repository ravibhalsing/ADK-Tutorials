"""Module 14 · Example 3 — custom BaseLlm, packaged for `adk web` / `adk run`.

`ReverseLlm` is a toy "model" that reverses your last message (no network, no API
key). It is registered with LLMRegistry, so the agent refers to it by string id
("reverse-llm-v1") just like a Gemini model name. Passing `model=ReverseLlm()`
works the same way.

Run (from …/14-models/examples):
    adk web                      # pick "custom_base_llm", type: Hello, ADK!
    adk run custom_base_llm  # -> !KDA ,olleH
"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.models.registry import LLMRegistry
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
                if user_text:
                    break
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=user_text[::-1])])
        )


LLMRegistry.register(ReverseLlm)

root_agent = Agent(
    name="reverser",
    model="reverse-llm-v1",          # resolved via LLMRegistry -> ReverseLlm
    description="Echoes your message backwards using a custom BaseLlm.",
    instruction="(ignored by ReverseLlm)",
)
