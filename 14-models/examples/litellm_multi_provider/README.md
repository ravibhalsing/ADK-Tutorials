# Example 02 — `LiteLlm`

```powershell
python run.py
```

## Captured output

```
model: LiteLlm(vertex_ai/gemini-2.5-flash)

  [tool call] roll_and_describe({'n': 4})
  [tool result] {'rolls': [3, 4, 5, 2]}
agent> I rolled 4 dice for you: 3, 4, 5, and 2. The sum is 14.
```

## Takeaways

```python
from google.adk.models.lite_llm import LiteLlm
Agent(model=LiteLlm(model="vertex_ai/gemini-2.5-flash"), tools=[...])
```

- `pip install "litellm>=1.84"` — that's all (no `google-adk[extensions]`).
- Format is `provider/model-id`. Tool calling, streaming, multimodal pass through.
- This example uses `vertex_ai/` so it runs on your **existing ADC** — no extra key.
  (litellm's vertex provider wants `VERTEXAI_PROJECT` / `VERTEXAI_LOCATION` env — the
  script sets them from the Google ones.)
- To switch providers, change **only** the model string + set that provider's key:
  ```python
  LiteLlm(model="anthropic/claude-3-5-haiku-latest")   # ANTHROPIC_API_KEY
  LiteLlm(model="openai/gpt-4o-mini")                   # OPENAI_API_KEY
  LiteLlm(model="ollama_chat/llama3.1")                 # OLLAMA_API_BASE, fully local
  ```
