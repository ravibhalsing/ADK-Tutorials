"""Module 15 · Example 3 — metrics plugin, packaged for `adk web` / `adk run`.

Plugins live on the App, not the agent, so this module exports `app`
(ADK's loader picks up `app` before `root_agent`). The App name must match
the folder name. After every run the plugin prints totals in the terminal
running `adk web`.

Run (from …/15-callbacks-and-plugins/examples):
    adk web                       # pick "metrics_plugin", type:
                                  #   What's the weather and the timezone in Oslo?
    adk run metrics_plugin
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.plugins.base_plugin import BasePlugin

MODEL = os.environ.get("MODEL", "gemini-2.5-flash")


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

    async def after_run_callback(self, *, invocation_context):
        print("--- metrics (cumulative since server start) ---")
        print(f"model calls : {self.model_calls}")
        print(f"tool calls  : {self.tool_calls}")
        print(f"tokens      : prompt={self.prompt_tokens} output={self.output_tokens}")
        return None


def weather(city: str) -> dict:
    """Fake weather."""
    return {"city": city, "temp_c": 21}


def timezone(city: str) -> dict:
    """Fake timezone."""
    return {"city": city, "tz": "local"}


root_agent = LlmAgent(
    name="assistant",
    model=MODEL,
    description="Weather/timezone assistant instrumented by an app-wide metrics plugin.",
    instruction="Use the tools. Answer the user's question about weather and time together.",
    tools=[weather, timezone],
)

app = App(name="metrics_plugin", root_agent=root_agent, plugins=[MetricsPlugin()])
