"""before_model guardrail (block) + after_tool output mutation.

    python run.py
"""

from __future__ import annotations

import asyncio
import pathlib
import re

from dotenv import load_dotenv

load_dotenv(pathlib.Path(__file__).parent / ".env")

from google.adk.agents import LlmAgent  
from google.adk.models import LlmResponse  
from google.adk.runners import InMemoryRunner  
from google.genai import types  

SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def block_ssn(callback_context, llm_request) -> LlmResponse | None:
    """before_model: refuse if the latest user message contains an SSN."""
    last = ""
    for c in reversed(llm_request.contents or []):
        if c.role == "user":
            last = "".join(p.text or "" for p in (c.parts or []))
            break
    if SSN.search(last):
        return LlmResponse(content=types.Content(
            role="model",
            parts=[types.Part(text="[guardrail] I can't process messages containing SSNs. "
                                   "Please remove it and try again.")]))
    return None


def redact_result(tool, args, tool_context, tool_response) -> dict | None:
    """after_tool: mask account numbers in the tool's output."""
    if isinstance(tool_response, dict) and "account" in tool_response:
        acct = str(tool_response["account"])
        tool_response = {**tool_response, "account": acct[:2] + "****" + acct[-2:]}
        return tool_response
    return None


def get_account(name: str) -> dict:
    """Return a customer's account record."""
    return {"name": name, "account": "AC10029384", "balance": 250.0}


agent = LlmAgent(
    name="support", model="gemini-2.5-flash",
    instruction="Help the user. Use get_account for account lookups; report what it returns.",
    tools=[get_account],
    before_model_callback=block_ssn,
    after_tool_callback=redact_result,
)


async def ask(runner, sid, text):
    print(f"\nuser> {text}")
    async for ev in runner.run_async(
        user_id="u1", session_id=sid,
        new_message=types.Content(role="user", parts=[types.Part(text=text)]),
    ):
        for r in ev.get_function_responses():
            print(f"  [tool result -> agent] {r.response}")
        if ev.is_final_response() and ev.content:
            print("agent>", "".join(p.text or "" for p in ev.content.parts).strip())


async def main() -> None:
    runner = InMemoryRunner(agent=agent, app_name="cb")
    s = await runner.session_service.create_session(app_name="cb", user_id="u1")
    await ask(runner, s.id, "My SSN is 123-45-6789, can you help?")   # blocked by before_model
    await ask(runner, s.id, "Look up the account for Dana.")          # after_tool masks it


if __name__ == "__main__":
    asyncio.run(main())
