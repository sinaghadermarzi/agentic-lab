# Course costs

## Estimate for the current defaults

**Whole course, cold, one pass: about $0.06.** Cached reruns are free. Defaults are
`openrouter/google/gemma-4-31b-it` (`MODEL`), `openrouter/anthropic/claude-opus-5.6` (`STRONG_MODEL`)
and `max_tokens=1024`. This is an estimate: no full sweep has been run on these models yet.

| Part | Estimate | Basis |
|---|---|---|
| Chapter 06 | ~$0.03 | Two live runs of its code cost $0.022 and $0.029, nearly all of it 5-6 Opus calls (on Opus 5.5, same list price) |
| Everything else | ~$0.03 | The DeepSeek V3.2 sweep below (~$0.14 with chapter 19), scaled by about 0.2 |

The scaling factor comes from running chapter 04's triage agent once over its 12 dev tickets
(2026-12-31 and 2027-01-01):

| Model | Calls | Total cost | Exact matches with gold |
|---|---|---|---|
| `deepseek/deepseek-v3.2` | 75 | $0.0333 | 11/12 |
| `google/gemma-4-31b-it` | 34 | $0.0050 | 10/12 |

That is a ratio of 0.15, rounded up to 0.2 because the sample is small and covers one workload. The
"what you should see" notes were written from DeepSeek runs, so expect some scores to differ.

`max_tokens` is a ceiling, not a charge: only generated tokens are billed.

List prices per 1M tokens (OpenRouter, 2026-12-31): Gemma 4 31B $0.08 in / $0.13 out, Opus 5.6
$4 / $20, DeepSeek V3.2 $0.26 / $0.38.

## Measured sweep on the previous default (DeepSeek V3.2)

Method: every notebook executed top-to-bottom against the then-default model
(`openrouter/deepseek/deepseek-v3.2`, temperature 0) in one serial sweep on
2026-08-15, starting from a **cold** litellm disk cache, so the numbers are
what a new learner's first full pass actually costs. Per-notebook figures are the
OpenRouter credit delta measured around that notebook's run. Two notebooks hit a
transient provider disconnect during the sweep and were re-run to green (their
re-run figures shown). Rows marked `$0.00*` made calls that were either served
from the cache warmed earlier in the same sweep or issued through clients whose
spend the per-notebook delta could not attribute; the course total below is the
sum of all metered deltas and is the authoritative number.

Cached reruns are ~free: the disk cache (`.litellm_cache/`) replays identical
calls without touching the network.

### Chapters

| Notebook | Wall time | Measured cost |
|---|---|---|
| `00-orientation-and-the-ops-desk.ipynb` | 23s | $0.00* |
| `01-the-model-boundary.ipynb` | 24s | $0.00* |
| `02-the-tool-loop.ipynb` | 57s | $0.0013 |
| `03-tracing.ipynb` | 47s | $0.0035 |
| `04-evaluation.ipynb` | 441s | $0.0194 |
| `05-workflows.ipynb` | 213s | $0.0180 |
| `06-verification.ipynb` | 37s | $0.0011 |
| `07-multi-agent.ipynb` | 101s | $0.0043 |
| `08-production-controls.ipynb` | 41s | $0.00* |
| `09-security.ipynb` | 345s | $0.0150 |
| `10-context-engineering.ipynb` | 48s | $0.0042 |
| `11-deep-agents.ipynb` | 314s | $0.0205 |
| `12-interrupt-resume-compact.ipynb` | 79s | $0.0017 |
| `13-mcp.ipynb` | 34s | $0.00* |
| `14-a2a.ipynb` | 16s | $0.00* |
| `15-framework-thinking.ipynb` | 42s | $0.00* |
| `16-langgraph.ipynb` | 82s | $0.0010 |
| `17-smolagents.ipynb` | 69s | $0.0074 |
| `18-crewai.ipynb` | 32s | $0.00* |
| `19-pi.ipynb` | — | not yet measured (added after the sweep; estimated ~$0.02) |
| `20-capstone.ipynb` | 180s | $0.0199 |

### Appendices

| Notebook | Wall time | Measured cost |
|---|---|---|
| `A-agno.ipynb` | 21s | $0.00* |
| `A-aws-strands.ipynb` | 26s | $0.00* |
| `A-google-adk.ipynb` | 37s | $0.0027 |
| `A-llamaindex-workflows.ipynb` | 8s | $0.00* |
| `A-microsoft-agent-framework.ipynb` | 34s | $0.0019 |
| `A-openai-agents-sdk.ipynb` | 24s | $0.00* |
| `A-pydantic-ai.ipynb` | 26s | $0.00* |

**Whole course, cold, one pass: ~$0.12.** Warm reruns: ~$0.

Chapter 19 (pi) was added after this sweep, and the capstone was renumbered from 19 to 20 (its
figure above is unchanged). Chapter 19's model calls go through the same LiteLLM disk cache (via
`shoplab.bridge`), so its warm reruns are free too; its cold cost is an estimate until the next
measured sweep.
