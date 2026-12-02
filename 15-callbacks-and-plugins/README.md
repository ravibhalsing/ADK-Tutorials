# Module 15 — Callbacks & Plugins

> **Goal:** intercept every stage of a run — for guardrails, caching, logging,
> mutation, and mocking — with **per-agent callbacks** and **app-wide plugins**.
>
> **Docs:** [Callbacks](https://adk.dev/callbacks/) · [Plugins](https://adk.dev/plugins/)

---

## 1. The six callbacks

Set on an `Agent`/`LlmAgent`. Each receives a context object; **return value controls flow.**

| Callback | Return `None` | Return a value |
|---|---|---|
| `before_agent_callback(callback_context)` | run the agent | **skip it**, use the returned `types.Content` as the final answer |
| `after_agent_callback(callback_context)` | keep the agent's output | append an extra event (doesn't replace) |
| `before_model_callback(callback_context, llm_request)` | call the model | **skip the call**, use the returned `LlmResponse` |
| `after_model_callback(callback_context, llm_response)` | keep the response | **replace** it with the returned `LlmResponse` |
| `before_tool_callback(tool, args, tool_context)` | run the tool | **skip it**, use the returned `dict` as the result |
| `after_tool_callback(tool, args, tool_context, tool_response)` | keep the result | **replace** it with the returned `dict` |

```python
def block_pii(callback_context, llm_request):
    text = llm_request.contents[-1].parts[0].text or ""
    if looks_like_ssn(text):
        return LlmResponse(content=types.Content(role="model",
                parts=[types.Part(text="I can't process messages containing SSNs.")]))
    return None   # let it through

agent = LlmAgent(..., before_model_callback=block_pii)
```

Common uses: **input/output guardrails** (before_model / after_model), **response caching**
(before_model), **PII redaction** (before_model mutate `llm_request`, after_model mutate
response), **tool arg validation** (before_tool), **mocking in tests** (before_tool /
before_model), **metrics/logging** (any — return `None`).

You can also mutate the context/request **and** return `None` — "amend without intercepting".

---

## 2. Plugins — cross-cutting, registered once

A `BasePlugin` bundles callbacks and is registered on the `Runner`/`App`, applying to
**every agent, model call, and tool** in the app.

```python
from google.adk.plugins.base_plugin import BasePlugin

class MetricsPlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="metrics")
        self.model_calls = 0
        self.tool_calls = 0

    async def before_model_callback(self, *, callback_context, llm_request):
        self.model_calls += 1
        return None

    async def before_tool_callback(self, *, tool, tool_args, tool_context):
        self.tool_calls += 1
        return None

runner = InMemoryRunner(agent=root, app_name="app", plugins=[MetricsPlugin()])
```

### Plugin hooks (superset of the 6 callbacks)

`on_user_message_callback` · `before_run_callback` / `after_run_callback` ·
`before_agent_callback` / `after_agent_callback` / `on_agent_error_callback` ·
`before_model_callback` / `after_model_callback` / `on_model_error_callback` ·
`before_tool_callback` / `after_tool_callback` / `on_tool_error_callback` ·
`on_event_callback` · `on_run_error_callback`

### Plugin vs per-agent callback

| | Plugin | Per-agent callback |
|---|---|---|
| Scope | whole app, all agents | one agent |
| Registered | once on `Runner`/`App` | on the agent |
| Order | **plugin runs first**; if it returns a value, the agent-level callback is **skipped** |
| Extra hooks | `on_user_message`, `before/after_run`, `on_*_error`, `on_event` | just the 6 |
| Use for | logging, metrics, global guardrails, error handling, feature flags | agent-specific logic |

### Built-in plugins

`LoggingPlugin`, plus (per docs) Reflect-and-Retry-Tools, BigQuery Analytics, Context
Filter, Global Instruction, Save-Files-as-Artifacts.

```python
from google.adk.plugins import LoggingPlugin
runner = InMemoryRunner(agent=root, app_name="app", plugins=[LoggingPlugin()])
```

`GlobalInstructionPlugin` is the replacement for the deprecated `global_instruction`
(Module 02).

---

## 3. Examples

Each folder is an ADK agent package (`agent.py` exports `root_agent`, or `app` when plugins are needed).
Run `adk web` from `examples/` and pick one, or `python run.py` inside a folder.

| Folder | Shows |
|---|---|
| `guardrail_callbacks/` | `before_model` input guardrail (block) + `after_tool` output mutation |
| `cache_callback/` | `before_model` response cache — repeated question served without a model call |
| `metrics_plugin/` | a `BasePlugin` counting model/tool calls across a multi-agent run + `LoggingPlugin` |
| `error_plugin/` | `on_tool_error_callback` — turn an exception into a graceful message |

---

## 4. Production notes

- **Latency budget.** Callbacks are on the hot path. Keep them fast; do heavy work async
  / offline. A slow `before_model` slows every turn.
- **Failure isolation.** An exception in a callback aborts the run. Wrap risky logic;
  decide fail-open vs fail-closed per guardrail.
- **Ordering.** Plugin callbacks fire before agent callbacks; multiple plugins fire in
  registration order. A short-circuit return stops the chain.
- **Observability hooks.** `on_event_callback` + `before/after_model` are where you emit
  spans, token metrics, and audit logs (Module 17). Redact PII there too.
- **Feature flags / kill-switches** as a plugin: check a config each `before_run`, block
  or reroute.
- **Guardrails are defense-in-depth** (Module 16) — a callback guardrail complements
  model safety settings and a dedicated guard agent, it doesn't replace them.

---

## 5. Exercises

1. Add an `after_model_callback` to `guardrail_callbacks` that appends a disclaimer to every answer.
2. Make `cache_callback`'s cache key include session `user:` state so two users don't share cache.
3. Extend `metrics_plugin` to also sum `usage_metadata.total_token_count` and print an estimated cost.
4. In `error_plugin`, make the error plugin retry the tool once before giving up.
5. Write a plugin that blocks any tool call whose args contain a path outside a safe dir.

---

## 6. Checklist

- [ ] Name the 6 callbacks and each one's short-circuit / replace semantics
- [ ] Write a `before_model` guardrail that blocks and one that mutates
- [ ] Serve a cached response from `before_model_callback`
- [ ] Write a `BasePlugin` with `before_model`/`before_tool` and register it
- [ ] Explain plugin-vs-callback scope and ordering
- [ ] Handle a tool exception with `on_tool_error_callback`

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| callback has no effect | wrong return type (must be `Content` / `LlmResponse` / `dict` for the stage), or you returned it from the wrong callback |
| agent callback never runs | a plugin callback returned a value and short-circuited it |
| run aborts inside a callback | unhandled exception — wrap it; return `None` to continue |
| plugin `TypeError` on args | plugin hooks are **keyword-only** (`*, callback_context, llm_request`) |
| `before_model` cache serves stale/cross-user data | key the cache on user + normalized prompt |
