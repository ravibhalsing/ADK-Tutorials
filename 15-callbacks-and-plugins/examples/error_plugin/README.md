# Example 04 — on_tool_error_callback

## Run in the ADK web UI

```powershell
cd ..            # i.e. 15-callbacks-and-plugins/examples
adk web          # pick "error_plugin" in the dropdown
adk run error_plugin      # or chat in the terminal
```
Callback/plugin `print` lines show in the terminal running `adk web`.
Standalone script: `python run.py` (from this folder).


```
user> Is SKU-42 in stock?
  [plugin] caught ConnectionError from fetch_inventory: inventory-db timeout after 5s
  [tool result -> agent] {'status': 'error', 'error_message': 'The fetch_inventory service is temporarily unavailable...'}
agent> The fetch_inventory service is temporarily unavailable. Please try again shortly.
```
- The tool raised `ConnectionError`; without the plugin the whole run aborts.
- `on_tool_error_callback` returns a dict → becomes the tool result, the agent recovers gracefully.
- Extend: retry once before giving up; emit an alert.
