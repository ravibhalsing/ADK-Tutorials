# Example 02 — before_model response cache

## Run in the ADK web UI

```powershell
cd ..            # i.e. 15-callbacks-and-plugins/examples
adk web          # pick "cache_callback" in the dropdown
adk run cache_callback      # or chat in the terminal
```
Callback/plugin `print` lines show in the terminal running `adk web`.
Standalone script: `python run.py` (from this folder).


```
user> What is the capital of France?
agent> Paris is the capital of France.   (7.89s)   # miss -> model
  [cache HIT] 'what is the capital of france?'
agent> Paris is the capital of France.   (0.01s)   # hit -> no model call
```
- `before_model` returns a cached `LlmResponse` on a hit; `after_model` populates the cache.
- Key is normalized (lowercase/trim) so "what IS the Capital of france?" also hits.
- Prod: key on user + include a TTL; don't share cache across users.
