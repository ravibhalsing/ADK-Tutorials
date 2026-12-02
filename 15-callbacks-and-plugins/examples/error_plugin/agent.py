"""Module 15 · Example 4 — on_tool_error_callback plugin, packaged for `adk web` / `adk run`.

The tool always raises ConnectionError (simulated outage). The plugin turns the
exception into a clean error dict, so the agent recovers instead of the run
crashing. Plugins live on the App, so this module exports `app`; its name must
match the folder name.

Run (from …/15-callbacks-and-plugins/examples):
    adk web                       # pick "error_plugin", type: Is SKU-42 in stock?
    adk run error_plugin
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.plugins.base_plugin import BasePlugin

MODEL = os.environ.get("MODEL", "gemini-2.5-flash")


class ErrorShieldPlugin(BasePlugin):
    def __init__(self) -> None:
        super().__init__(name="error_shield")

    async def on_tool_error_callback(self, *, tool, tool_args, tool_context, error):
        print(f"  [plugin] caught {type(error).__name__} from {tool.name}: {error}")
        # returning a dict here becomes the tool result (instead of crashing the run)
        return {"status": "error",
                "error_message": f"The {tool.name} service is temporarily unavailable. "
                                 f"Please try again shortly."}


def fetch_inventory(sku: str) -> dict:
    """Look up stock for a SKU."""
    raise ConnectionError("inventory-db timeout after 5s")   # simulated outage


root_agent = LlmAgent(
    name="store",
    model=MODEL,
    description="Stock-lookup agent whose tool failures are handled by a plugin.",
    instruction="Use fetch_inventory for stock questions. If it returns an error, "
                "relay the error_message to the user plainly.",
    tools=[fetch_inventory],
)

app = App(name="error_plugin", root_agent=root_agent, plugins=[ErrorShieldPlugin()])
