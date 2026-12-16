---
name: explore-design
description: Establish or revise what a system must do and why. Use for pre-implementation design decisions and whole-design approval.
---

# Explore Design

Ground the design in the original requirements and repository evidence. Read [discussion and authorization](../../references/discussion-and-authorization.md). Load each applicable guide before its action. If necessary guidance is unavailable, pause that action and report the gap. Keep investigation read-only and drafts in conversation, including delegated work, until the user approves the whole design. A self-check cannot establish independent review.

For managed work, read [project mode](references/project-mode.md) from the start. Only explicit active instructions establish [read-only planning](references/planning.md). A request to plan, exploratory work, unavailable write access or a tool failure alone does not. In that mode read the planning rules immediately and keep all work read-only even after approval.

## Design decisions

- When establishing or changing the proposal, follow [evidence and discussion](references/discussion.md). Recommend the simplest design that meets the agreed outcome and preserves required guarantees. In drafts, identify relevant assumptions, open choices and gaps.
- Resolve consequential choices with the user one at a time. Explain the options, effects and recommendation. After a follow-up, return to any open choice. Once decided, apply it and continue in the same turn to the next decision or whole-design approval.
- When addressing review findings, apply [revision and reassessment](references/revision.md).
- Before presenting the complete design, asking for approval, finalizing a document or handing off to implementation, use [completeness and approval](references/finalize.md). Reuse approval of an unchanged contract.

## After approval

In ordinary execution save only the approved design and required records. For standalone work, include any unresolved path in the approval request and apply [design document rules](references/design-document.md). For a work item, follow project mode. Assign the version only when saving, using the existing convention (default first version 1). Increment once per approved revision. Reconfirmation preserves version and review status.

Invoke [independent-review](../independent-review/SKILL.md) in **design** mode only for requested design review. Report actual review status separately from user approval. Leave implementation choices, TODOs and verification steps to `$implement-design`, preserving the user's intended outcome.
