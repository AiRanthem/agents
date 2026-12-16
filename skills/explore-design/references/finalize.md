# Completeness and approval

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

Assess the design directly against the shared [implementable criteria](../../independent-review/references/implementable-gate.md). The first formal check covers the whole design. For local revisions, reuse checks whose evidence and assumptions still hold, and recheck the changed behavior, affected guarantees and interactions with callers and dependencies. Broaden the check when the impact cannot be bounded or earlier coverage is missing or invalidated.

Revisit the original requirements and intended outcome using the [discussion lenses](discussion.md). Trace representative success and consequential failure scenarios through the affected flow. Try to find a counterexample to each critical guarantee in scope and check it against primary evidence and existing safeguards. Use the shared criteria to check for both missing behavior and avoidable complexity, and distinguish blockers from Low improvements, baseline warnings and implementation choices.

Resolve blockers within the agreed scope and recheck the affected behavior after each substantive change. If essential evidence or a user-owned decision is missing, state what is missing and continue unaffected work. Finalize only when the consequential Why/What is clear enough to implement and no blocking problem or essential evidence gap remains. Low improvements and baseline warnings may remain.

## Approval

For ordinary standalone execution, settle the destination under the [path rules](design-document.md#confirm-the-path) with the design. Keep read-only planning free of path proposals.

Ask for approval with a brief, self-contained summary. Lead with the outcome in the user’s terms, then give only the observable behavior and tradeoffs they need to judge whether the design meets their requirements. Use short bullets if helpful. Ask whether they approve the whole design. If they request changes, resume discussion and seek approval of the revised design when ready.
