# Reference — The framework comparison

A single table for the ten agent libraries this course meets, plus the dependency conflicts we
hit resolving them. The deep dives are chapters [16](../16-langgraph.ipynb) (LangGraph),
[17](../17-smolagents.ipynb) (smolagents), and [18](../18-crewai.ipynb) (CrewAI); the rest live in
the appendices. Chapter [15](../15-framework-thinking.ipynb) is the map this page is a legend for:
every framework repackages machinery you built by hand in Parts 1-4.

## How to read this

- **Archetype** is the shape the library sorts into once you strip the branding. Chapter 15 names
  five — `graph`, `typed`, `team`, `model-driven`, `code-as-action`; this page adds `workflow`
  (fixed, event-driven control flow you own, not a loop the model steers), the other side of
  Anthropic's [workflow-vs-agent line](https://www.anthropic.com/engineering/building-effective-agents).
  **Every archetype cell links to the primary source that supports it** (all URLs registered in
  `docs/citations.json`). Other columns are engineering facts from our own runs, not marketing.
- **Conflict notes** are the unique data here: what actually happened when we resolved each library
  against the course's main stack (`litellm 1.116`, `openai 3.77`, `mcp 2.4`, `pydantic 2.14`,
  Python 3.12). Eight co-install in the main environment; two need their own environment and
  kernel. Measured 2027-01-01. The [resolver evidence](#resolver-evidence-our-own-data) section
  expands each note with exact pins and observed versions.
- **Install weight** is the transitive base-dependency closure (no extras) of the top-level
  package, counted from the lockfiles on 2027-01-01 — a like-for-like proxy, not a
  disk figure.
- **The seam moves in every row.** Each library routes model calls through its own client, so the
  cost `LEDGER` and disk cache you built in ch01/ch03 stop seeing them unless you re-instrument. The
  fixed appendix ticket **TKT-2205** (opened boots, member/non-vip, in-window) is the constant that
  makes the appendices comparable: every framework lands on the same gold from `shoplab.rules.decide`
  — **`partial_refund` / `pol-restocking` / `170.99`** ($189.99 x 0.90), approval-gated wherever the
  framework has a primitive for it.

## The table

| Framework | Archetype | State model | Persistence / checkpointing | HITL | MCP | Model access (agnostic?) | Weight (deps) | Conflict notes |
|---|---|---|---|---|---|---|---|---|
| **LangGraph** (ch16) | [graph](https://docs.langchain.com/oss/python/langgraph/overview) | `TypedDict` state + reducers (`add_messages`) | first-class [checkpointer + store](https://docs.langchain.com/oss/python/langgraph/persistence) | [`interrupt`](https://docs.langchain.com/oss/python/langgraph/interrupts) / `interrupt_before` | via `langchain-mcp-adapters` (separate pkg) | LangChain integrations; ch16 used `ChatOpenAI`, **had to strip `openrouter/`** (not LiteLLM-native) | medium ~37 (extra also pulls langchain + langchain-openai + deepagents) | co-installs (Py 3.12) |
| **smolagents** (ch17) | [code-as-action](https://huggingface.co/docs/smolagents/index) ([CodeAct](https://arxiv.org/abs/2402.01030)) | `agent.memory.steps` trajectory; code vars in the executor namespace | in-memory only | no per-tool gate; keep risky tools out of `CodeAgent` scope / sandbox | `mcp` extra (still `mcp<2`; unused here) | `LiteLLMModel` — course `MODEL` string, `openrouter/` prefix intact | medium ~27 | co-installs |
| **CrewAI** (ch18) | [team](https://docs.crewai.com/) | `Task` outputs + `context=[...]` handoff | crew memory (opt-in); in-memory default | task-level `human_input` (coarse; not exercised in ch18) | optional (no longer a base dep) | `LLM("openrouter/...")` through its own client (LiteLLM is an optional dep) | heavy ~63 | **own environment:** `openai<3`, `httpx~=0.28.1` |
| **OpenAI Agents SDK** ([appendix](A-openai-agents-sdk.ipynb)) | [model-driven](https://openai.github.io/openai-agents-python/) ([ReAct](https://arxiv.org/abs/2210.03629)) | `result.new_items` / `to_state()`; sessions | serializable run state; session memory | `needs_approval=True` + `state.approve()` | built-in `agents.mcp` (`mcp<3`) | default OpenAI; `LitellmModel` for provider-agnostic (we used it) | medium ~37 | co-installs; can't share with CrewAI (`openai>=3.48` vs `<3`) |
| **PydanticAI** ([appendix](A-pydantic-ai.ipynb)) | [typed](https://pydantic.dev/docs/ai/overview/) | message history + typed `output_type` result | serialize history + `DeferredToolRequests` to resume | `requires_approval=True` + `DeferredToolRequests` | `mcp` extra via `fastmcp-slim` | "every model a string swap away" (cited); we used `OpenAIChatModel` + `OpenRouterProvider` | light ~16 (`-slim`) | co-installs (`pydantic-ai-slim[openai]`) |
| **Google ADK** ([appendix](A-google-adk.ipynb)) | [model-driven](https://adk.dev/) + team (multi-agent) | `Session` + `State` via a session service | session service (`InMemoryRunner`; pluggable backends) | `require_confirmation=True` + `adk_request_confirmation` | `mcp` extra (`>=1.24,<3`) | native Gemini; `LiteLlm(model=MODEL)` for others (we used it) | heavy ~50 | co-installs |
| **Microsoft Agent Framework** ([appendix](A-microsoft-agent-framework.ipynb)) | [model-driven](https://learn.microsoft.com/en-us/agent-framework/overview/) + graph workflows | `AgentThread` / `AgentSession` | session carries the paused run; middleware hooks | `approval_mode="always_require"` + `to_function_approval_response` | `mcp>=2.2,<3` in the `all` extra | model client is a **separate package**; we wrote a LiteLLM `BaseChatClient` | light ~10 (`-core` only) | co-installs (`agent-framework-core`) |
| **AWS Strands** ([appendix](A-aws-strands.ipynb)) | [model-driven](https://strandsagents.com/) (cited: "model-driven") | `Agent.messages` across turns; `SessionManager` | session manager (opt-in) | `BeforeToolCallEvent` + `cancel_tool` (light); heavier interrupt system available | base dep `mcp<2.4` | `LiteLLMModel(model_id=MODEL)` | medium ~47 | **own environment:** `litellm<1.114`, `mcp<2.4` |
| **LlamaIndex Workflows** ([appendix](A-llamaindex-workflows.ipynb)) | [workflow](https://developers.llamaindex.ai/python/llamaagents/workflows/) | `Context.store` + `Event` objects between `@step`s | `Context` (serializable); event-driven | `InputRequiredEvent` / `HumanResponseEvent` | via separate `llama-index` MCP tool spec (not the engine) | any LlamaIndex `LLM`; we used `LiteLLM` | light ~8 (standalone engine) | co-installs (`llama-index-workflows` + `-llms-litellm`) |
| **Agno** ([appendix](A-agno.ipynb)) | [model-driven](https://docs.agno.com/) + team + workflow (cited: "agents, teams, and workflows") | session message list (`run.messages` / `get_chat_history`) + `session_state` | session `db` / `memory_manager` (opt-in; in-memory in the appendix) | `@tool(requires_confirmation=True)` + `run.is_paused` / `continue_run` | `mcp` extra (`>=2.1,<3`) | native `OpenRouter` model class (multi-provider built-ins) | medium ~30 | co-installs (`agno` extra) |

Archetype cells carry two or three shapes for the libraries whose own docs advertise more than one
(ADK, Agno, Microsoft) — the linked term is the one this course exercises; the trailing terms are
what the same cited page also claims.

## Resolver evidence (our own data)

Resolved with `uv lock` on 2027-01-01, Python 3.12. The main environment lands on `litellm 1.116.0`,
`openai 3.77.0`, `mcp 2.4.1`, `pydantic 2.14.4`: the latest release of each. Every framework below
co-installs there **except** two.

- **CrewAI — own environment.** `crewai 1.15.56` requires `openai<3,>=2.30.0`, a major version behind
  the main stack, so `envs/crewai` lands on `openai 2.54.0`. It also pins `httpx~=0.28.1`, and the main stack is on 0.29. The clash with the OpenAI Agents SDK
  (`openai>=3.48.0`) is absolute: no environment can hold both.
- **AWS Strands — own environment.** `strands-agents[litellm] 1.72.0` caps `litellm<1.114.0` and
  `mcp<2.4`, so `envs/strands` lands on `litellm 1.113.7` and `mcp 2.3.0`. It *would* resolve beside the
  main stack, by pulling both packages back for every chapter. Its own environment avoids that.
- **The co-installers.** LangGraph, smolagents, PydanticAI (`-slim`), Google ADK, the OpenAI Agents SDK,
  Microsoft `agent-framework-core`, LlamaIndex Workflows, and Agno all resolve onto the main stack.
  ADK is the heaviest (~50); `llama-index-workflows` (~8) and `agent-framework-core` (~10) are the
  lightest — both ship the runtime and leave the model client to a separate package or extra.

**These facts expire.** Between August 2026 and January 2027, CrewAI dropped its `mcp` dependency and its
`pydantic<2.13` cap, LiteLLM lifted its `openai<3` cap (which let the OpenAI Agents SDK back into the main
environment), and the ecosystem moved from `mcp` 1.x to 2.x. Re-resolve before you trust a table like this.

## Which to reach for

Start from a requirement and read off the archetype — the same move as ch15's checklist, now with a
concrete library on the end. None of these beats the plain `run_agent` loop until its defaults earn
the abstraction; Anthropic's [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
is right that the first answer is usually the simplest thing that works.

- **A durable, pausable run you can draw and audit** — an approval before money moves, state that
  survives a crash: **LangGraph** (ch16). Its checkpointer and `interrupt` are your ch08
  `Checkpoint` and `require_approval`, first-class.
- **The model should write code as its action** — multi-step arithmetic, chaining, looping in one
  block: **smolagents** (ch17). The one genuinely new execution model; keep the money-moving tools
  behind a validated gate and a sandbox.
- **Several scoped specialist roles on one job** — a triager and a policy checker holding different
  toolsets: **CrewAI** (ch18). Reach for it only when a second role buys isolation or a toolset, not
  a tidier diagram.
- **Typed, validated IO with the least ceremony** — declare the output shape, never write a parser:
  **PydanticAI** (appendix). Light (`-slim`), typed end to end.
- **A provider-agnostic model-driven loop with few abstractions** — `run_agent` with a logo, model
  swapped by a LiteLLM string: **OpenAI Agents SDK** or **AWS Strands** (appendices). Strands needs
  its own environment.
- **A Gemini-native, session-backed enterprise runtime** with multi-agent orchestration:
  **Google ADK** (appendix). Heaviest co-installer, but a real `Session` service and a first-class
  confirmation pause.
- **AutoGen lineage plus Semantic Kernel enterprise features and graph workflows**, model client
  kept separate: **Microsoft Agent Framework** (appendix).
- **A fixed, known process pinned down as events** — no runtime planning, the model confined to one
  adjudication step: **LlamaIndex Workflows** (appendix). The `workflow` archetype; wrong when you
  want the model to find the process.
- **Batteries-included agents + teams + workflows with a production runtime (AgentOS)**: **Agno**
  (appendix). Its `@tool(requires_confirmation=True)` pause is your ch08 `require_approval`, and the
  session message list it threads is your ch02 loop state — assembled for you.

## Cross-references

- **Chapters:** [15 — Framework thinking](../15-framework-thinking.ipynb) (the five archetypes and
  the checklist), [16 — LangGraph](../16-langgraph.ipynb), [17 — smolagents](../17-smolagents.ipynb),
  [18 — CrewAI](../18-crewai.ipynb). MCP is [ch13](../13-mcp.ipynb); the machinery each framework
  repackages is Parts 1-4.
- **Appendices** (all on the fixed TKT-2205 scenario): [Agno](A-agno.ipynb),
  [PydanticAI](A-pydantic-ai.ipynb),
  [Google ADK](A-google-adk.ipynb), [Microsoft Agent Framework](A-microsoft-agent-framework.ipynb),
  [LlamaIndex Workflows](A-llamaindex-workflows.ipynb), [OpenAI Agents SDK](A-openai-agents-sdk.ipynb),
  [AWS Strands](A-aws-strands.ipynb).

## Sources

Every framework-identity claim above links to its `docs/citations.json` entry. URLs used, all
registered: LangGraph [overview](https://docs.langchain.com/oss/python/langgraph/overview) /
[persistence](https://docs.langchain.com/oss/python/langgraph/persistence) /
[interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts);
[smolagents](https://huggingface.co/docs/smolagents/index) and [CodeAct](https://arxiv.org/abs/2402.01030);
[CrewAI](https://docs.crewai.com/); [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
and [ReAct](https://arxiv.org/abs/2210.03629); [PydanticAI](https://pydantic.dev/docs/ai/overview/);
[Google ADK](https://adk.dev/); [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview/);
[AWS Strands](https://strandsagents.com/); [LlamaIndex Workflows](https://developers.llamaindex.ai/python/llamaagents/workflows/);
[Agno](https://docs.agno.com/); [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk); and Anthropic's
[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Version,
dependency-count, and pin figures are from the the course lockfiles on 2027-01-01.
```
