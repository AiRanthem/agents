# Completeness and handoff

## What belongs in the design

Completeness is relative to the requested outcome. Cover the whole agreed change, including earlier decisions still in force. For a new system or an explicitly requested full specification, cover the requested system.

Explain the problem, who benefits, what changes and why. For a refactor, identify which responsibilities, dependencies or boundaries move even when external behavior stays the same. State intentional behavior changes explicitly. Specify interfaces, data shapes, runtime sequences and release constraints when they are part of the agreed change.

Preserve existing guarantees by default. Omit unrelated behavior. When an existing contract governs a decision, reference it once where it applies, naming the baseline if version matters. The reference replaces a catalogue of inherited rules. Spell out only the guarantee at risk or the choice this design makes. If the source is missing or ambiguous, resolve the consequential gap from evidence or surface the decision. Avoid turning incidental implementation details into requirements.

Keep shared guarantees, dependencies, usable child outcomes and combined acceptance in the parent. Children reference shared rules and describe their own obligations. Leave private helpers, file changes, pseudocode, migration procedures, rollout steps and test plans to the implementation owner.

## Self-check

Trace representative success and failure paths through affected owners, data, state transitions and interfaces. Check compatibility, security, data protection, operational and release constraints. For retries, check ownership, idempotency and uncertain prior outcomes. Use these checks to find missing decisions.

Could an implementer following the proposal and its referenced contracts still choose a materially wrong outcome? If so, add the smallest distinguishing rule or observable example. Remove repetition, including recaps of rules already covered by a reference. Preserve explicit requirements, rationale, non-goals and accepted limitations, including when to revisit them.

Apply the [implementable criteria](../../independent-review/references/implementable-gate.md). Simplify redundant mechanisms, remove superseded statements and distinguish existing approvals from new decisions. Finalize when an independent implementer and reviewer can judge compliance and no essential gap remains.

## Handoff

Summarize the outcome, observable behavior and significant tradeoffs in the user's terms. For a requested checkpoint, identify exactly what needs agreement. Once settled, continue to the requested result.
