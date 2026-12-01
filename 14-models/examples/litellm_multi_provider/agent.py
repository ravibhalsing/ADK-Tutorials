"""Module 14 · Example 2 — LiteLlm, packaged for `adk web` / `adk run`.

Same dice agent as run.py, routed through the LiteLLM wrapper. The default is
`vertex_ai/gemini-2.5-flash`, which runs on your existing Vertex ADC with no extra
key. To switch providers, set LITELLM_MODEL in .env (plus that provider's key):

    LITELLM_MODEL=anthropic/claude-3-5-haiku-latest   # + ANTHROPIC_API_KEY
    LITELLM_MODEL=openai/gpt-4o-mini                  # + OPENAI_API_KEY
    LITELLM_MODEL=ollama_chat/llama3.1                # + OLLAMA_API_BASE=http://localhost:11434

Run (from …/14-models/examples):
    adk web                  # pick "litellm_multi_provider", type: Roll 4 dice for me.
    adk run litellm_multi_provider
"""

from __future__ import annotations

import os
import random

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# LiteLLM's vertex_ai/ provider reads these instead of the GOOGLE_* ones.
if os.environ.get("GOOGLE_CLOUD_PROJECT"):
    os.environ.setdefault("VERTEXAI_PROJECT", os.environ["GOOGLE_CLOUD_PROJECT"])
if os.environ.get("GOOGLE_CLOUD_LOCATION"):
    os.environ.setdefault("VERTEXAI_LOCATION", os.environ["GOOGLE_CLOUD_LOCATION"])

MODEL_STRING = os.environ.get("LITELLM_MODEL", "vertex_ai/gemini-2.5-flash")


def roll_and_describe(n: int) -> dict:
    """Return a list of n dice rolls (1-6)."""
    return {"rolls": [random.randint(1, 6) for _ in range(max(1, min(n, 10)))]}


root_agent = Agent(
    name="dice_agent",
    model=LiteLlm(model=MODEL_STRING),
    description=f"Rolls dice, running on LiteLlm({MODEL_STRING}).",
    instruction="Use roll_and_describe for dice requests. Report the rolls and their sum.",
    tools=[roll_and_describe],
)
