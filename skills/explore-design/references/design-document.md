# Design document during execution

Use this reference to write a standalone design document in ordinary execution.

## Confirm the path

Inspect applicable instructions, design directories, templates, metadata, naming patterns, and nearby documents. Use the exact path the user specifies or has already approved. Otherwise follow a clear repository convention or choose a safe new path in scope. Ask if the intended target remains ambiguous.

- Maintain exactly one authoritative document per design, in one language. Use the user's requested language. Otherwise preserve an existing document's language or use Simplified Chinese for a new design.
- New designs use `<base>.md` unless repository naming conventions apply. Update an existing design in place, preserving its path.
- Follow repository formatting and metadata conventions, otherwise the conventions of the document's language.
- In YAML frontmatter, set `design_status: review-pending` when recording a settled design or substantive revision. Only [`$independent-review`](../../independent-review/SKILL.md) in **design** mode may set it to `implementable` after independent review passes. Preserve unrelated frontmatter fields.
- Write only to the authorized destination. Delegate writing only within those paths with non-overlapping ownership, and verify the resulting text yourself.

## Record the design

Use these top-level sections, with headings in the document’s language.

1. **摘要** — open with a concise summary of the intended outcome.
2. **背景** — the problem, benefits, and significance of the change.
3. **设计终态** — the intended system after the change.

Add Alternatives or Risks only for material content. A completed document records settled decisions, with observable behavior, ownership, boundaries, invariants, failure outcomes, rationale, and accepted limitations as applicable.

Stable facts about the existing system may explain the background. Keep transient snapshots, superseded designs, implementation history, and migration narratives out of the contract. Examples describe runtime outcomes, not test commands.

Implementation TODOs, file-by-file edits, pseudocode, migration procedures, rollout steps, and verification plans belong to `$implement-design`. A later implementation agent may add approved **Implementation Notes**, titled in the document's language, only for essential release, compatibility, or design-boundary constraints. Keep task lists and work logs out.

## Validate

Confirm `design_status: review-pending` and verify that the written target state is observable and reflects the settled contract. Correct any discrepancy. Seek the user's decision for a contract change.

Confirm one document in the selected language, the three sections, and absence of implementation-process content. Check that only the intended path was written and run relevant narrow documentation checks. Report path, version, checks and pending-review status.
