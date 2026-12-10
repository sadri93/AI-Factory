---
name: ai-factory-supervision
description: Coordinate native Hermes workers and an independent reviewer, preserving every observation through synthesis.
version: 1.0.0
---

# Bounded research and independent review

Use ai-factory-research for acquisition. Select the workflow using ai-factory-model-routing. Declare the planned scopes and review requirement before launching work.

- Use a single agent for a small, low-risk task. For consequential results with one scope, do the work inline and delegate the independent check. For two independent, nontrivial scopes, use one delegate_task batch with at most two Workers. Keep the parent as Supervisor. A single delegation level is sufficient in this release.
- Use skill_view with name ai-factory-supervision and file_path references/packet.schema.json for each Worker's output_schema. Pass each Worker the goal, its scope ID and limits, exact allowed sources or original closed records, as-of date, relevant domain rules, and the instruction to identify each observation as <scope-id>-<local-id> before summarizing. Return at most four observations per Worker. When more remain, mark the scope partial and say what still needs work. Workers return scoped evidence, including pending and excluded leads.
- Wait for native delivery in interactive chat. Reconcile all planned scopes against returned scopes. Keep each received observation verbatim in the report, including rejected or duplicate leads. Preserve every evidence ID on a merged finding. If a Worker errors, times out, is truncated or returns schema_valid: false, record an explicit gap. Mark that scope partial or blocked and treat recovered or reacquired evidence as pending until checked. Never count an empty packet as completed coverage of an unexamined scope.
- Send one fresh delegate_task to check the proposed decisions against the original inputs. Use references/review.schema.json as output_schema. Supply the scope and rules, all observation IDs, exact original records or authorized locations to re-read, the proposed claims and evidence IDs, and ask for an independent verdict on each. Ask the reviewer to seek contradictory evidence, alternative explanations, missing scopes, unsupported dates, unit or source-role inferences and lost or altered observations. Request unavailable if the original cannot be inspected.
- Allow one targeted repair pass after a gap or review finding. A repair can downgrade or exclude a decision, reconcile IDs, or reacquire evidence within the approved scope and budget. A changed substantive claim or newly acquired evidence remains pending until independently checked. Report any unresolved disagreements and coverage gaps. If delegation is unavailable or review cannot finish, label the answer as preliminary and leave consequential claims pending.

For export, use references/report.schema.json. Each observation ID must appear exactly once and be linked to a decision, including pending and excluded decisions. Each planned scope has a final status and reason. A verified decision uses only observed evidence. In reviewed work it must have a supported independent verdict on the exact claim and evidence IDs. Keep the report JSON and the human-readable summary in the chat. Describe which checks actually ran. Use ai-factory-learning to capture a measurable lesson only when requested.
