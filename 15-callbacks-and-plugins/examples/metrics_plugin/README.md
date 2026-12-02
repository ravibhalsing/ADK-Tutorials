# Example 03 — Metrics plugin (BasePlugin)

## Run in the ADK web UI

```powershell
cd ..            # i.e. 15-callbacks-and-plugins/examples
adk web          # pick "metrics_plugin" in the dropdown
adk run metrics_plugin      # or chat in the terminal
```
Callback/plugin `print` lines show in the terminal running `adk web`.
Standalone script: `python run.py` (from this folder).


```
  [plugin] tool #1: weather({'city': 'Oslo'})
  [plugin] tool #2: timezone({'city': 'Oslo'})
--- metrics ---
model calls : 2
tool calls  : 2
tokens      : prompt=173 output=24
```
- `BasePlugin` hooks are keyword-only (`*, callback_context, llm_request` etc).
- Registered once: `InMemoryRunner(..., plugins=[MetricsPlugin()])` — applies to every agent/tool/model call.
- This is where per-run cost/latency metrics belong (Module 17).
