# Example 01 — Guardrail callbacks

## Run in the ADK web UI

```powershell
cd ..            # i.e. 15-callbacks-and-plugins/examples
adk web          # pick "guardrail_callbacks" in the dropdown
adk run guardrail_callbacks      # or chat in the terminal
```
Callback/plugin `print` lines show in the terminal running `adk web`.
Standalone script: `python run.py` (from this folder).


```
python run.py
```
```
user> My SSN is 123-45-6789, can you help?
agent> [guardrail] I can't process messages containing SSNs. ...      # before_model blocked it
user> Look up the account for Dana.
  [tool result -> agent] {'name': 'Dana', 'account': 'AC****84', ...}  # after_tool masked it
```
- `before_model_callback` returns an `LlmResponse` → the model is never called.
- `after_tool_callback` returns a modified `dict` → the agent sees the masked value, not the raw one.
