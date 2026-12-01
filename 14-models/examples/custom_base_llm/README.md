# Example 03 — Custom `BaseLlm`

```powershell
python run.py
```

## Captured output

```
[direct object] 'Hello, ADK!' -> '!KDA ,olleH'
[by string id]  'Hello, ADK!' -> '!KDA ,olleH'
```

## Takeaways

```python
class ReverseLlm(BaseLlm):
    model: str = "reverse-llm-v1"

    @classmethod
    def supported_models(cls) -> list[str]:
        return [r"reverse-llm.*"]           # ids matching this resolve here

    async def generate_content_async(self, llm_request, stream=False):
        # ... your backend call ...
        yield LlmResponse(content=types.Content(role="model", parts=[types.Part(text=out)]))

LLMRegistry.register(ReverseLlm)
```

- The contract: an **async generator** yielding `LlmResponse`. Read the incoming prompt
  from `llm_request.contents` (list of `types.Content`).
- Use the class directly (`model=ReverseLlm()`) **or** by string id once
  `supported_models()` + `LLMRegistry.register()` are in place.
- This is the extension point for a private model server, a fine-tuned local model, a
  mock LLM for tests, or a provider ADK doesn't support yet.
- `"Skipping missing token usage metadata"` is a harmless info line — real backends
  should populate `LlmResponse.usage_metadata`.
