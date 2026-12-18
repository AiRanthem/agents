# Address review findings

Check each finding against the goal, original requirements, confirmed decisions, current design and applicable baseline. First ask whether the counterexample challenges a requirement or the scope itself. Bring material contract changes to the user before designing around them.

Use the [design verdict rules](../../independent-review/references/implementable-gate.md#severity-and-acceptance-impact) to test the claim before editing. Correct the requirement, scope or decision responsible for a supported blocker. Where evidence settles the issue, supply it for reassessment without changing the design. Within scope, replace stale restatements with the governing reference and any essential local guarantee.

Keep the design focused on the settled outcome. Put review dispositions in the response or review record, separate from the design. Explain changes and rejected claims there, citing an existing contract when it already settles the case. Keep verification evidence and implementation reminders in the handoff. Recheck affected interactions and reuse valid evidence.

A substantive revision makes its author ineligible to independently approve the design. Return the exact revised artifact, changed decisions, affected interactions and evidence for independent assessment under the [coverage-reuse rules](../../independent-review/references/implementable-gate.md#reuse-independent-coverage). Keep review pending and prefer the original reviewer while independent. Uniquely determined [mechanical corrections](../../independent-review/references/implementable-gate.md#mechanical-corrections-and-authorship) preserve independence.

Before handoff, check completeness and authorization. Stop revising once the applicable review passes. If the same objection recurs, identify the disputed premise and seek evidence that distinguishes the interpretations. With no new evidence, change or outstanding check, report the unresolved decision or review gap and keep the gate open. Do not cycle through rewrites or reviewers to obtain a pass. Follow the [handoff rules](../SKILL.md#handoff).
