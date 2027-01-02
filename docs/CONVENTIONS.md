# Course conventions

Normative for every notebook and module in this repo. `scripts/validate_notebooks.py` enforces
the machine-checkable parts. The conventions mirror the sibling course
[`dspy-lab`](https://github.com/sinaghadermarzi/dspy-lab) so that **one `.env` serves both
repos** — same variable names, same setup rhythm.

## Model configuration

- The one required secret: `OPENROUTER_API_KEY`.
- `MODEL` / `STRONG_MODEL` are LiteLLM provider strings; unset means exactly these defaults:
  `openrouter/google/gemma-4-31b-it` and `openrouter/anthropic/claude-opus-5.6`.
- The whole course runs at `temperature=0` (the config cell sets `TEMPERATURE = 0`; every call
  passes it). Only a deliberately-contrastive demo may use another temperature, stated inline.
  Models that do not support the setting, like the default `STRONG_MODEL`, have it dropped by
  `litellm.drop_params`.
- `shoplab.llm.complete` defaults to `max_tokens=1024`. On reasoning models, like the
  default `STRONG_MODEL`, thinking counts toward this limit, so do not set a lower one: replies can
  come back empty.
- Python **>= 3.12**, installed and locked with [uv](https://docs.astral.sh/uv/).

## The frozen config cell

Byte-identical in **every** notebook (chapters and appendices), always the first code cell.
The validator compares against this text exactly:

```python
# === config (identical in every notebook) ===
import os, getpass
import litellm
from dotenv import load_dotenv              # run "uv sync --extra all" if this fails
from shoplab.cache import disk_cache

load_dotenv(".env")   # reads OPENROUTER_API_KEY / MODEL / STRONG_MODEL (see .env.example)

if not os.environ.get("OPENROUTER_API_KEY"):
    os.environ["OPENROUTER_API_KEY"] = getpass.getpass("OpenRouter API key: ")

MODEL = os.environ.get("MODEL", "openrouter/google/gemma-4-31b-it")
STRONG_MODEL = os.environ.get("STRONG_MODEL", "openrouter/anthropic/claude-opus-5.6")

# Per-notebook override: uncomment to ignore .env here (any LiteLLM provider works).
# MODEL = "openrouter/google/gemini-2.5-flash-lite"
# MODEL = "openai/gpt-4o-mini"              # direct OpenAI, uses OPENAI_API_KEY instead

TEMPERATURE = 0                             # the whole course runs at temperature 0
litellm.drop_params = True                  # ignore params a provider does not support
litellm.cache = disk_cache(".litellm_cache")  # reruns are ~free
```

## The frozen Phoenix cell

In every numbered chapter (not appendices), immediately after the config cell, preceded by a
short markdown cell headed `### Phoenix observability (optional)`:

```python
# optional: Phoenix tracing (see notebook 03)
import obs

obs.enable_phoenix()
```

Observability is **Phoenix-only** in this course. `obs.py` finds-or-starts a local Phoenix
server (port 6006, health-checked, background process that survives kernel restarts) and logs
under the dated project `agentic-lab-YYYY-MM-DD`.

## Chapter skeleton

Required, in order (validator-enforced):

1. H1 title cell: `# NN — Title: elaboration` (em dash), then `**What you'll learn**` with 3–5
   bullets (concrete capabilities, backticked API names), then an italic line:
   `*Time: ~X min. Cost: ~$Y. Cached reruns are free.*`
2. The frozen config cell, then the Phoenix markdown + cell.
3. Body: `## Section` headers with opinionated titles → 1–3 short prose paragraphs → a small
   code cell (median 5–10 lines, max ~15 for hand-written cells) → a blockquote callout
   `> **What you should see:** ...` phrased as **invariants, not exact strings** (temp 0 does
   not make providers deterministic). Variants allowed: `> **What to look for:**`,
   `> **Expected result:**`.
4. `## Recap` — always a two-column table `| Concept | One-liner |`.
5. `## Exercises` — exactly 3 numbered items, phrased as investigations; cost-flag any pricey
   one. End the cell with `**Next up:**` one-sentence teaser (all chapters except the last).

Budgets: 18–31 cells per chapter (12–20 for appendices), markdown:code roughly 2:1. **No
emoji. No `assert` in notebooks** (expectations live in the callouts; machine checks live in
`tests/` and `scripts/`). No `!` shell or `%` line magics. Outputs stripped before commit.
Kernelspec: `Python 3 (ipykernel)` / `python3`.

## The build-then-import contract (sentinel drift-checks)

A chapter *builds* a piece of machinery in-notebook; later chapters *import* it from
`shoplab`. The canonical function bodies are marked with paired sentinels in BOTH places:

```python
# >>> shoplab.loop.run_agent
def run_agent(...):
    ...
# <<< shoplab.loop.run_agent
```

The validator extracts each region from its home notebook and from `src/shoplab/*.py` and
requires **byte identity**. Regions: `world.search_policy` (ch00), `llm.parse_json_loose`
(ch01), `loop.run_agent` (ch02), `trace.Span` (ch03), `rules.decide` + `evals.score_ticket`
(ch04), `controls.Budget` + `controls.Checkpoint.save` (ch08), `context.compact` (ch10),
`bridge.sse_chunks` + `pi.events_to_spans` (ch19).

### TypeScript windows (chapter 19)

Chapter 19 runs TypeScript that lives in `pi_lab/` (Node, outside the Python package). Its notebook
shows that code in markdown ```` ```typescript ```` fences, and the same contract applies in the
other direction: each fence carries a paired `// >>> pi_lab.<name>` / `// <<< pi_lab.<name>`
region, and the validator requires that region to exist in exactly one `pi_lab/**/*.ts` file with a
byte-identical body. Unlike the `shoplab` regions this check is strict: a TS region shown in a
notebook but absent from `pi_lab/` is a failure, because a fence is a window onto code that runs,
never a free-standing transcript. TS files are written for Node's built-in type stripping
(`erasableSyntaxOnly`: no enums, namespaces, or parameter properties; `import type` for type-only
imports), so the notebook runs them with plain `node`, no build step.

## Install boxes

`uv sync --extra all` installs everything except what is listed here. A chapter that uses an extra
opens with a standardized markdown "Install box" right after the title cell:

> **Before running this notebook:** `uv sync --extra all` (once; already done if you followed the
> README). It includes ...

Chapter 19 needs Node instead; its box reads:

> **Before running this notebook:** install Node.js **>= 22.19**, then `npm ci --prefix pi_lab`
> (once). ...

**Own environments.** A framework that caps a shared package below the main stack does not hold the
main stack back. It gets a uv project under `envs/<name>` (a `pyproject.toml` naming the framework and
this repo as an editable source, plus its own `uv.lock`) and a registered kernel:

```
uv run --project envs/<name> python -m ipykernel install --prefix .venv --name agentic-lab-<name>
```

Today that is `crewai` (`openai<3`, `httpx~=0.28.1`) and `strands` (`litellm<1.114`, `mcp<2.4`). When a cap is lifted,
move the framework back to an extra in `pyproject.toml` and delete its folder.

## Citations

Every claim about a framework, protocol, or tool cites a primary source (spec, official docs,
release notes, paper). **Never write a docs URL from memory** — every URL is fetched at
authoring time (via `curl` through the build proxy; the snippet confirming the claim is
recorded) and registered in `docs/citations.json`:

```json
{"url": "https://...", "kind": "docs|spec|paper|release",
 "claim": "one sentence the source supports", "fetched_at": "2026-08-15",
 "excerpt": "short verbatim phrase found on the page"}
```

`scripts/validate_notebooks.py` builds its URL/arXiv allowlists from this file and fails any
notebook citing an unregistered source. Paper sections use a three-column table:
`| Paper concept | Plain English | Where it lives in code |` under a full citation line.

## MCP version note

The course teaches protocol revision 2026-07-28 and the Python SDK 2.x (`MCPServer`, `Client`). That
revision has no `initialize` handshake and no sessions: every request carries its version and client
capabilities in `_meta`. Chapter 13 builds that shape by hand and mentions the older handshake only
because existing servers still use it.
