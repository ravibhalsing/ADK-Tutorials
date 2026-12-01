# Example 04 — Model fallback (roll-your-own)

ADK's declarative `RoutedLlm` isn't in the Python SDK (2.8). This is the practical
pattern: a `BaseLlm` wrapper over an ordered chain.

```powershell
python run.py
```

## Captured output

```
user> What is the capital of Australia?
  [fallback] chain[0] (gemini-9.9-imaginary) failed: 404 NOT_FOUND ... -> next
agent> The capital of Australia is Canberra.
  [fallback] served by chain[1] = gemini-2.5-flash
```

## Takeaways

```python
class FallbackLlm(BaseLlm):
    _chain: list[BaseLlm] = PrivateAttr(default_factory=list)

    async def generate_content_async(self, llm_request, stream=False):
        for i, llm in enumerate(self._chain):
            try:
                llm_request.model = llm.model          # <-- crucial: point request at THIS model
                produced = False
                async for resp in llm.generate_content_async(llm_request, stream):
                    produced = True
                    yield resp
                if produced:
                    return
            except Exception as e:
                continue                                # try the next model
        raise RuntimeError("all models failed")
```

- ⚠️ Without `llm_request.model = llm.model`, every inner call inherits the **wrapper's**
  name and 404s. (First version of this example hit exactly that.)
- Once a model starts producing output, don't fall back mid-stream — that's why we track
  `produced`.
- Extend it: route by input length / a classifier / A-B split instead of only on error.
- For cross-provider fallback (Gemini → Claude), put `LiteLlm(...)` objects in the chain.
