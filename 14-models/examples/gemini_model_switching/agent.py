"""Module 14 · Example 1 — switching Gemini models, packaged for `adk web` / `adk run`.

Same idea as run.py: one prompt, three model configs. Here the root agent is a
ParallelAgent, so every message you send is answered by all three solvers side by
side (each reply is labelled with its agent name):

    solver_flash          gemini-2.5-flash, default (dynamic) thinking
    solver_flash_nothink  gemini-2.5-flash, thinking_budget=0
    solver_pro            gemini-2.5-pro

Compare the answers, and open the Events tab in `adk web` to see usage_metadata
(prompt / thoughts / output tokens) for each.

Run (from …/14-models/examples):
    adk web                       # pick "gemini_model_switching", paste a puzzle
    adk run gemini_model_switching

Try the puzzle from run.py:
    Three boxes are labelled 'apples', 'oranges', and 'apples+oranges'. Every label
    is wrong. You may pull ONE fruit from ONE box. Which box, and how do you deduce
    the rest?
"""

from __future__ import annotations

from google.adk.agents import Agent, ParallelAgent
from google.genai import types

INSTRUCTION = "Solve the puzzle. Be concise."


def make_solver(name: str, model: str, thinking_budget: int | None) -> Agent:
    cfg = None
    if thinking_budget is not None:
        cfg = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=thinking_budget)
        )
    return Agent(
        name=name,
        model=model,
        description=f"{model} (thinking_budget={thinking_budget})",
        instruction=INSTRUCTION,
        generate_content_config=cfg,
    )


root_agent = ParallelAgent(
    name="model_comparison",
    description="Answers the same message with flash, flash (no thinking) and pro.",
    sub_agents=[
        make_solver("solver_flash", "gemini-2.5-flash", None),
        make_solver("solver_flash_nothink", "gemini-2.5-flash", 0),
        make_solver("solver_pro", "gemini-2.5-pro", None),
    ],
)
