# Module 15 — official documentation cross-reference



official docs :

Callbacks
- Overview: https://adk.dev/callbacks/
- Types of callbacks (each hook, its parameters and what its return value does): https://adk.dev/callbacks/types-of-callbacks/
- Callback patterns, covering guardrails, caching and logging (best practices for guardrails, caching, logging and more): https://adk.dev/callbacks/design-patterns-and-best-practices/

Plugins
- Plugins (BasePlugin, registering on the App or Runner, the built-in plugins and all plugin hooks): https://adk.dev/plugins/




| Topic | Page |
|---|---|
| Callbacks | https://adk.dev/callbacks/ |
| Plugins | https://adk.dev/plugins/ |

## Confirmed on this machine (ADK 2.8.0, Vertex, 2026-09-06)

- **Per-agent callbacks** on `LlmAgent`: `before_agent_callback`, `after_agent_callback`,
  `before_model_callback(cb_ctx, llm_request)`, `after_model_callback(cb_ctx, llm_response)`,
  `before_tool_callback(tool, args, tool_context)`, `after_tool_callback(tool, args,
  tool_context, tool_response)`.
  - `before_*` return a value → **short-circuit** (Content / LlmResponse / dict).
  - `after_model` / `after_tool` return a value → **replace**. `after_agent` → append.
  - return `None` → proceed (can still mutate the ctx/request).
  - Verified: `before_model` blocking an SSN message (no model call);
    `after_tool` masking an account number before the agent saw it.
- **`before_model` cache** verified: 1st call 7.9s, repeats 0.01s, normalized key
  handles case/whitespace. Stash between before/after via `callback_context.state["temp:..."]`.
- **Plugins**: `from google.adk.plugins.base_plugin import BasePlugin`. Register:
  `InMemoryRunner(agent=, app_name=, plugins=[MyPlugin()])`. Hooks are **keyword-only**:
  `async def before_model_callback(self, *, callback_context, llm_request)`,
  `before_tool_callback(self, *, tool, tool_args, tool_context)`,
  `after_model_callback(self, *, callback_context, llm_response)`,
  `on_tool_error_callback(self, *, tool, tool_args, tool_context, error)` → return a dict
  to recover.
  All hooks: `on_user_message_callback`, `before_run_callback`, `after_run_callback`,
  `before/after_agent_callback`, `on_agent_error_callback`, `before/after_model_callback`,
  `on_model_error_callback`, `before/after_tool_callback`, `on_tool_error_callback`,
  `on_event_callback`, `on_run_error_callback`.
- Plugin callbacks fire **before** agent callbacks; a plugin short-circuit skips the
  agent-level one.
- `from google.adk.plugins import LoggingPlugin` works. `GlobalInstructionPlugin`
  replaces the deprecated `global_instruction`.
- Verified: `MetricsPlugin` counted 2 model + 2 tool calls + tokens across a run;
  `ErrorShieldPlugin` turned a `ConnectionError` into a clean error dict.

## Imports

```python
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.plugins import LoggingPlugin
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse, LlmRequest
```
