# Module 14 — official documentation cross-reference

| Topic | Page |
|---|---|
| Models overview | https://adk.dev/agents/models/ |
| Gemini | https://adk.dev/agents/models/google-gemini/ |
| LiteLLM | https://adk.dev/agents/models/litellm/ |
| Ollama | https://adk.dev/agents/models/ollama/ |
| vLLM | https://adk.dev/agents/models/vllm/ |
| Anthropic (native) | https://adk.dev/agents/models/anthropic/ |
| Model routing | https://adk.dev/agents/models/routing/ |
| Apigee AI Gateway | https://adk.dev/agents/models/apigee/ |

## Confirmed on this machine (ADK 2.8.0, Vertex, 2026-09-06)

- `model=` accepts a **string** (→ Gemini), a **`LiteLlm(...)`** object, or any
  **`BaseLlm`** subclass.
- **Gemini switching (gemini_model_switching)**: same `Agent`, swap `model="gemini-2.5-flash"` ↔
  `"gemini-2.5-pro"`. `generate_content_config=types.GenerateContentConfig(
  thinking_config=types.ThinkingConfig(thinking_budget=0))` disables thinking. Verified:
  flash default 18s/1240 thought-tokens, flash no-think 5.1s, pro 15.6s — all correct.
- **LiteLlm (litellm_multi_provider)**: `pip install "litellm>=1.84"` (NOT `google-adk[extensions]` needed
  — just litellm). `from google.adk.models.lite_llm import LiteLlm`. Format
  `provider/model`. `LiteLlm(model="vertex_ai/gemini-2.5-flash")` works on the existing
  Vertex ADC (set `VERTEXAI_PROJECT`/`VERTEXAI_LOCATION` env for litellm). Tool calling
  verified through the wrapper.
- **Ollama**: `LiteLlm(model="ollama_chat/<model>")` — `ollama_chat/` not `ollama/`
  (latter loops). `OLLAMA_API_BASE=http://localhost:11434`.
- **Custom BaseLlm (custom_base_llm)**: subclass `BaseLlm` (Pydantic — `model: str = "..."`),
  implement `async def generate_content_async(self, llm_request, stream=False)` yielding
  `LlmResponse(content=types.Content(role="model", parts=[...]))`. `@classmethod
  supported_models() -> list[str]` returns regexes; `LLMRegistry.register(MyLlm)` then
  makes `model="<matching id>"` resolve. `from google.adk.models.registry import
  LLMRegistry` (methods: `register`, `resolve`, `new_llm`).
- **Fallback (model_fallback)**: no `RoutedLlm` in the Python SDK (2.8) — `google.adk.models.
  routed_llm` doesn't exist; it's TS-only + experimental. Roll your own `BaseLlm` wrapper
  over an ordered chain. ⚠️ Must set `llm_request.model = inner_llm.model` before
  delegating, or every inner call uses the *wrapper's* name and 404s. Verified: bad model
  → falls to `gemini-2.5-flash`.
- `Gemini` class: `from google.adk.models.google_llm import Gemini` (also
  `from google.adk.models import Gemini`).
- `anthropic_llm` (native `Claude`) needs `pip install anthropic`.

## Imports

```python
from google.adk.models import BaseLlm, LlmResponse, Gemini
from google.adk.models.lite_llm import LiteLlm
from google.adk.models.google_llm import Gemini
from google.adk.models.registry import LLMRegistry
# from google.adk.models.anthropic_llm import Claude   # needs `anthropic`
```
