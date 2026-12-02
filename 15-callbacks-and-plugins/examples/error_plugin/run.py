"""on_tool_error_callback — turn an unhandled tool exception into a clean result.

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


agent = LlmAgent(
    name="store", model="gemini-2.5-flash",
    instruction="Use fetch_inventory for stock questions. If it returns an error, "
                "relay the error_message to the user plainly.",
    tools=[fetch_inventory],
)


async def main() -> None:
    runner = InMemoryRunner(agent=agent, app_name="err", plugins=[ErrorShieldPlugin()])
    s = await runner.session_service.create_session(app_name="err", user_id="u1")
    print("user> Is SKU-42 in stock?")
    async for ev in runner.run_async(
        user_id="u1", session_id=s.id,
        new_message=types.Content(role="user", parts=[types.Part(text="Is SKU-42 in stock?")]),
    ):
        for r in ev.get_function_responses():
            print(f"  [tool result -> agent] {r.response}")
        if ev.is_final_response() and ev.content:
            print("agent>", "".join(p.text or "" for p in ev.content.parts).strip())


if __name__ == "__main__":
    asyncio.run(main())
