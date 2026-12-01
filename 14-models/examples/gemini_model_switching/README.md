# Example 01 — Switching Gemini models

Same `Agent`, one logic puzzle, three model configs.

```powershell
python run.py
```

## Captured output (abridged)

```
### gemini-2.5-flash (default thinking)   (18.0s, prompt=63 thoughts=1240 out=328)
Pull one fruit from 'apples+oranges'... (correct, verbose)

### gemini-2.5-flash (thinking OFF)        (5.1s, prompt=63 thoughts=None out=215)
Pull a fruit from "apples+oranges"... (correct, 3.5x faster)

### gemini-2.5-pro                          (15.6s, prompt=63 thoughts=1130 out=127)
Pull one fruit from 'apples+oranges'... (correct, most concise)
```

## Takeaways

- Swapping models is one string: `Agent(model="gemini-2.5-flash")` →
  `Agent(model="gemini-2.5-pro")`.
- **Thinking dominates the cost/latency** on 2.5 models. This puzzle didn't *need*
  thinking — `thinking_budget=0` gave the same answer 3.5× faster. Reserve thinking for
  genuinely hard reasoning.
- Compare `usage_metadata` across models to price a workload: `pro` used fewer output
  tokens but costs more per token.
- Use exact versions (`gemini-2.5-flash`), not `-latest`, on Vertex regional endpoints.
