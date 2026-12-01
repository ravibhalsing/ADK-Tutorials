# Module 14 — Models: Gemini, Open & Third-Party

> **Goal:** run an agent on any model — Gemini (AI Studio / Vertex), Claude / OpenAI /
> Llama via `LiteLlm`, self-hosted via Ollama/vLLM — plus custom `BaseLlm` backends and
> fallback routing.
>
> **Docs:** [Models](https://adk.dev/agents/models/) ·
> [Gemini](https://adk.dev/agents/models/google-gemini/) ·
> [LiteLLM](https://adk.dev/agents/models/litellm/) ·
> [Ollama](https://adk.dev/agents/models/ollama/) ·
> [vLLM](https://adk.dev/agents/models/vllm/) ·
> [Anthropic](https://adk.dev/agents/models/anthropic/) ·
> [Model routing](https://adk.dev/agents/models/routing/)

---

## 1. `model=` accepts three things

```python
Agent(model="gemini-2.5-flash", ...)              # a) a string id -> Gemini via AI Studio / Vertex
Agent(model=LiteLlm(model="anthropic/claude-..."), ...)   # b) a LiteLlm object -> 100+ providers
Agent(model=MyCustomLlm(), ...)                    # c) any BaseLlm subclass
```

---

## 2. Gemini (native)

| Model | Use |
|---|---|
| `gemini-2.5-flash` | cheap, fast, multimodal, **thinks by default** (Module 02) |
| `gemini-2.5-pro` | hardest reasoning, long context |
| `gemini-flash-latest` / `gemini-pro-latest` | alias to current stable of that tier |

⚠️ **Regional-endpoint caveat:** on Vertex regional endpoints (e.g. `us-central1`) the
`-latest` aliases may 404 — use an **exact version** (`gemini-2.5-flash`). This course
already does.

- AI Studio path: `GOOGLE_API_KEY`, `GOOGLE_GENAI_USE_VERTEXAI=FALSE`.
- Vertex path: `GOOGLE_CLOUD_PROJECT` + `GOOGLE_CLOUD_LOCATION` + `GOOGLE_GENAI_USE_VERTEXAI=1` + ADC.
- Same short id resolves against whichever path the env selects.
- `generate_content_config`, `planner`, thinking config — Module 02.
- **Gemma** (open Google model): `LiteLlm(model="gemma/...")` or via Ollama/vLLM.

---

## 3. `LiteLlm` — everything else

```python
# pip install "litellm>=1.84"   (or google-adk[extensions])
from google.adk.models.lite_llm import LiteLlm

Agent(model=LiteLlm(model="anthropic/claude-3-5-haiku-latest"), ...)   # ANTHROPIC_API_KEY
Agent(model=LiteLlm(model="openai/gpt-4o"), ...)                        # OPENAI_API_KEY
Agent(model=LiteLlm(model="vertex_ai/gemini-2.5-flash"), ...)          # your Vertex ADC — no key
Agent(model=LiteLlm(model="groq/llama-3.3-70b-versatile"), ...)         # GROQ_API_KEY
Agent(model=LiteLlm(model="bedrock/anthropic.claude-3-5-sonnet-...")   # AWS creds
```

- Format is `provider/model-id`. Credentials come from the provider's standard env var.
- **Claude via LiteLlm:** ADK auto-manages Claude "thinking blocks" across turns.
- **Claude on Vertex** (no Anthropic account): `LiteLlm(model="vertex_ai/claude-3-5-sonnet@...")`,
  or the native path with `pip install anthropic` +
  `from google.adk.models.anthropic_llm import Claude`.
- Tool calling, streaming, multimodal all work through LiteLlm (model-permitting).

### Self-hosted

**Ollama** — use `ollama_chat/`, **not** `ollama/` (the latter causes tool-loop bugs):
```python
Agent(model=LiteLlm(model="ollama_chat/llama3.1"), tools=[...])
# export OLLAMA_API_BASE="http://localhost:11434"
```
Pick a model with tool support (`ollama show <model>` → Capabilities: tools).

**vLLM** (OpenAI-compatible server):
```python
os.environ["OPENAI_API_BASE"] = "http://your-vllm:8000/v1"
os.environ["OPENAI_API_KEY"] = "unused"
Agent(model=LiteLlm(model="openai/your-served-model"), ...)
```

---

## 4. Custom `BaseLlm`

Wrap any inference backend:

```python
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

class MyLlm(BaseLlm):
    model: str = "my-llm-v1"

    async def generate_content_async(self, llm_request, stream=False):
        text = call_my_backend(llm_request)          # your HTTP call / local model
        yield LlmResponse(content=types.Content(role="model", parts=[types.Part(text=text)]))
```

Use it directly (`model=MyLlm()`) or register a prefix so string ids resolve to it:

```python
from google.adk.models import LLMRegistry
LLMRegistry.register(MyLlm)          # then model="my-llm-v1" works
```

---

## 5. Routing & fallback

ADK's declarative `RoutedLlm` / `RoutedAgent` is **not in the Python package yet** (2.8) —
it's in the TS SDK and marked experimental. In Python today, do it yourself:

- **Fallback on error:** a `BaseLlm` wrapper that tries model A, catches the error, retries
  with model B (`model_fallback`).
- **Route by complexity:** a `before_model_callback` (Module 15) that inspects the request
  and swaps `callback_context._invocation_context` model, **or** a cheap classifier agent
  that transfers to a `flash` agent vs a `pro` agent (Module 12).
- **Per-environment:** read the model id from `.env` (`MODEL=`), as this course does.

---

## 6. Examples

| Folder | Shows | Needs |
|---|---|---|
| `gemini_model_switching/` | `flash` vs `pro`, `-latest` vs exact, thinking on/off, same agent | Vertex ✅ |
| `litellm_multi_provider/` | `LiteLlm(model="vertex_ai/gemini-2.5-flash")` (works on your ADC) + code for Claude/OpenAI/Ollama | Vertex ✅ (+ `litellm`) |
| `custom_base_llm/` | subclass `BaseLlm`, register with `LLMRegistry`, use by string id | — ✅ (no API) |
| `model_fallback/` | a `BaseLlm` wrapper: primary model → fallback on failure | Vertex ✅ |

Each example is also an **ADK agent package** (`__init__.py` + `agent.py` exposing
`root_agent`), so besides `python run.py` you can run them in the dev UI / CLI:

```powershell
cd examples
adk web                          # pick an example from the dropdown
adk run custom_base_llm      # or chat in the terminal
```

- `gemini_model_switching` → `root_agent` is a `ParallelAgent`: every message is answered by
  `solver_flash`, `solver_flash_nothink` and `solver_pro` side by side.
- `litellm_multi_provider` → override the provider with `LITELLM_MODEL=...` in `.env`.
- `model_fallback` → the `[fallback]` log lines print in the terminal running `adk web`.

---

## 7. Production notes

- **Per-environment model config.** Never hard-code; `MODEL` env var / config service.
  Dev on `flash`, prod may want `pro` for the hard agent and `flash` for routers.
- **Provider fallback.** One provider's outage shouldn't down your agent. `model_fallback`'s
  pattern, or an API gateway (Apigee AI Gateway — ADK integrates).
- **Rate limits / retry / backoff.** Every provider differs. `generate_content_config.
  http_options.retry_options` for Gemini; LiteLlm has its own retry config.
- **Cost dashboards.** `event.usage_metadata` per turn × price-per-token per model. Tag
  spend by agent and model.
- **Data governance.** Sending prompts to OpenAI/Anthropic/Groq leaves Google Cloud —
  know your compliance constraints. `vertex_ai/claude-...` keeps Claude traffic in your
  Vertex project.
- **Self-hosted** (Ollama/vLLM): you own scaling, GPUs, and uptime — see Module 24 (GKE).
- **Model deprecation.** Providers retire models; pin versions and watch release notes.

---

## 8. Exercises

1. Run `gemini_model_switching` and compare `flash` vs `pro` on a hard logic puzzle; note token cost and
   latency.
2. In `litellm_multi_provider`, add an `OPENAI_API_KEY` and switch the model to `openai/gpt-4o-mini`; the
   rest of the agent is unchanged.
3. Install Ollama, `ollama pull llama3.1`, and run `litellm_multi_provider` fully offline with
   `ollama_chat/llama3.1`.
4. Extend `custom_base_llm`'s `BaseLlm` to actually call an HTTP endpoint (e.g. a local FastAPI that
   echoes).
5. Make `model_fallback` route *by input length* instead of on error (short → flash, long → pro).

---

## 9. Checklist

- [ ] Set `model=` three ways (string, `LiteLlm`, custom `BaseLlm`)
- [ ] Explain the `-latest` regional-endpoint caveat
- [ ] Use `LiteLlm` with the `provider/model` format and the right env var
- [ ] Know `ollama_chat/` vs `ollama/`
- [ ] Subclass `BaseLlm` and register it with `LLMRegistry`
- [ ] Implement error-fallback routing in Python

---

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `LiteLLM support requires: pip install google-adk[extensions]` | `pip install "litellm>=1.84"` |
| `gemini-flash-latest` → 404 on Vertex `us-central1` | use exact version `gemini-2.5-flash` |
| Claude via LiteLlm → `ANTHROPIC_API_KEY` missing | set it, or use `vertex_ai/claude-...` on your Vertex project |
| Ollama infinite tool-call loop | use `ollama_chat/` not `ollama/`; pick a tool-capable model |
| custom `BaseLlm` string id not found | `LLMRegistry.register(MyLlm)` and ensure the class's `model` matches |
| `RoutedLlm` import fails in Python | not in the Python SDK yet (2.8) — roll your own (§5, `model_fallback`) |
