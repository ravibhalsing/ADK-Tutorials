"""Module 15 · Example 1 — guardrail callbacks, packaged for `adk web` / `adk run`.

- before_model_callback blocks any message containing an SSN (model never called).
- after_tool_callback masks the account number before the agent sees it.

Run (from …/15-callbacks-and-plugins/examples):
    adk web                       # pick "guardrail_callbacks", then try:
                                  #   My SSN is 123-45-6789, can you help?
                                  #   Look up the account for Dana.
    adk run guardrail_callbacks
"""

from __future__ import annotations

import os
import re

from google.adk.agents import LlmAgent
from google.adk.models import LlmResponse
from google.genai import types

MODEL = os.environ.get("MODEL", "gemini-2.5-flash")
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def block_ssn(callback_context, llm_request) -> LlmResponse | None:
    """before_model: refuse if the latest user message contains an SSN."""
    last = ""
    for c in reversed(llm_request.contents or []):
        if c.role == "user":
            last = "".join(p.text or "" for p in (c.parts or []))
            break
    if SSN.search(last):
        print("  [guardrail] SSN detected -> model call skipped")
        return LlmResponse(content=types.Content(
            role="model",
            parts=[types.Part(text="[guardrail] I can't process messages containing SSNs. "
                                   "Please remove it and try again.")]))
    return None


def redact_result(tool, args, tool_context, tool_response) -> dict | None:
    """after_tool: mask account numbers in the tool's output."""
    if isinstance(tool_response, dict) and "account" in tool_response:
        acct = str(tool_response["account"])
        print(f"  [after_tool] masking account {acct}")
        return {**tool_response, "account": acct[:2] + "****" + acct[-2:]}
    return None


def get_account(name: str) -> dict:
    """Return a customer's account record."""
    return {"name": name, "account": "AC10029384", "balance": 250.0}


root_agent = LlmAgent(
    name="support",
    model=MODEL,
    description="Support agent with an SSN input guardrail and account-number masking.",
    instruction="Help the user. Use get_account for account lookups; report what it returns.",
    tools=[get_account],
    before_model_callback=block_ssn,
    after_tool_callback=redact_result,
)
