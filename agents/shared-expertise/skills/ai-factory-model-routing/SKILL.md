---
name: ai-factory-model-routing
description: Select a validated, authorized execution strategy for the complexity, risk, budget and latency of the task.
version: 1.0.0
---

# Model and workflow selection

1. Handle format, arithmetic and identity checks with deterministic rules where available. For semantic work, use the configured, authorized model only. Establish the budget for time, tools, model calls and spend with the operator. If a budget or route is unknown, stay with the approved profile and a smaller task. Do not select or enable a provider, switch to a paid model or activate fallback on your own.
2. Start with one model on a simple or bounded qualification task. Prefer a low-cost model whose relevant tool calling, quality and latency were measured under comparable conditions. For a complex web task with shared evidence or costly synthesis, default to the strongest validated single-model route within budget. Use parallel workers only for independent scopes where coverage or elapsed time justifies the extra handoff. For consequential claims, reserve budget for the independent review before research.
3. Escalate when the evidence conflicts, a material scope is uncovered, an output is incomplete or an error repeats. First reduce or clarify the scope and use one bounded repair. Recommend a specific, stronger authorized route when the current model cannot perform the work reliably. If no such route is available, show the partial result and state what remains pending.
4. A single native delegation backend can give the parent and all children different routes. Fresh reviewer context gives independent checking even with the same model. Record that distinction. Only use per-task routing when the installed Hermes backend exposes it and the operator has authorized the exact routes.
5. Report model and provider only when known, and record the measured rationale, elapsed time, token use and actual cost where observed. Use unknown for missing usage or price. Historical benchmark prices are observations, not authorizations or current quotes.
