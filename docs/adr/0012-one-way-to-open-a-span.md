# ADR 0012 — One way to open a span: `@observe`; the LangChain callback only for the graph

Date: 2026-11-24 · Status: accepted

## Context
Tracing used two mechanisms side by side:
- the LangChain `CallbackHandler` bound to the LangGraph graph;
- hand-opened context managers (`with langfuse.start_as_current_observation(...)`) in
  `run.py`, `approve.py` and the submission runner.

Two ways to do the same thing made the code harder to read. Worse, Ron's question ("did we use
the decorator?") exposed a gap. `llm.converse()` calls Bedrock directly, not through
LangChain, so no Vendor extraction, Renewal recommendation or reply extraction ever appeared
as a generation. And Vendor/Renewal were traced ONLY when the submission runner wrapped them,
not when called from the CLI, the API or the worker.

## Decision
- **Our own code opens spans only with `@observe`** (Lesson 11):
  - `run._traced_turn` is the root agent span `novaops-turn`;
  - `approve._resume` joins the paused turn's trace through `langfuse_trace_id`;
  - `vendor.extract` is a chain span;
  - the three Renewal entry points are chain spans;
  - `run_submission.vendor_case` / `renewal_case` are the root spans of one run each.
  Input and output that the judges map are set explicitly with `update_current_span`, so the
  span the rules read is unchanged.
- **Every `llm.converse` call inside a trace is a `generation`** (`bedrock-converse`), with its
  input, output, model parameters and token usage. Outside any trace (the MCP server's
  reranker has no trace context) it is not recorded, to avoid one orphan trace per search.
- **The LangChain `CallbackHandler` stays, for LangGraph only.** It is how Langfuse instruments
  LangChain's internals (each node, each chat-model call, each tool call). `@observe` cannot
  see inside a compiled graph. Its spans nest under the `@observe` root automatically.
- `propagate_attributes` stays: it opens no span; it sets session = thread and user = caller
  for every span in the turn.

## Consequences
- One rule to read the tracing code. `tests/test_tracing.py` asserts there are no hand-opened
  spans left, and checks the real nesting (run → `vendor-extraction` → `bedrock-converse`
  generation with usage) through an in-memory exporter.
- Token usage and cost of the non-LangChain calls become visible in Langfuse.
- The reranker's model calls are still not traced: that needs the trace id passed across the
  MCP boundary, not done.
