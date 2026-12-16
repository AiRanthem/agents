# Completeness and handoff

## Define observable Why and What

Make the target state sufficient for an independent implementer and reviewer to determine compliance. Define the following where applicable.

- The problem, affected users, expected benefit and why the change is needed.
- Scope, non-goals, ownership, boundaries, relationships, state transitions and data flow.
- Visible behavior, public or stored interfaces, compatibility, operations and data protection.
- Invariants, failure outcomes, and behavior when information is absent or uncertain.
- Observable examples distinguishing correct behavior from a plausible wrong result.

Use observable outcomes instead of commands. For retries, cover ownership, idempotency and ambiguous prior outcomes where relevant. Avoid unsupported precision.

Specify interfaces and data shapes when contractual. Define the usable outcomes, shared contracts, dependencies and combined acceptance coverage of separately managed child items in the parent. Include required runtime sequences, compatibility guarantees and release constraints. Leave private helpers, file changes, pseudocode, migration procedures, rollout steps and test plans to the implementation owner.

State the complete design in ordinary language with rationale, non-goals and accepted limitations, including when to revisit them. Remove repetition and superseded statements. Distinguish existing approvals from new decisions.

## Self-check

Use the shared [implementable criteria](../../independent-review/references/implementable-gate.md) to challenge the complete proposal. Simplify safeguards and abstractions made redundant by later decisions. For revisions, recheck changed behavior and affected guarantees, retaining valid evidence. Finalize only when the intended outcome is clear enough to implement and no blocker or essential gap remains.

## Handoff

Summarize the outcome, observable behavior and significant tradeoffs in the user's terms. For a requested checkpoint, identify exactly what needs agreement. Once settled, continue to the requested result.
