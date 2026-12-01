---
name: simplify-code
description: Simplify existing production code and verify equivalent behavior when the user explicitly requests a dedicated cleanup of a diff, branch, or selected files.
---

# Simplify Code

Read and apply the shared [code quality criteria](../implement-design/references/code-quality.md) and [authorization rules](../../references/discussion-and-authorization.md). For requests limited to advice or read-only work, report candidate changes and their evidence in conversation.

## Identify the code and behavior

Use the target the user specifies. Otherwise, use staged, unstaged and relevant untracked changes in the current worktree. With a clean worktree, use the current branch's diff against its established integration base. Resolve the target to a writable worktree before editing. Preserve unrelated changes, including edits in the same files.

Use the approved contract when available and trace current callers, runtime paths and tests to establish the behavior to preserve. With no approved contract, use the current behavior supported by that evidence. Surface a material conflict between the contract and current behavior as a separate issue for the user to decide, and continue with independent simplifications.

## Simplify and verify

Apply simplifications that meet the shared criteria to the selected production code and any necessary supporting code within scope.

Verify equivalence on affected paths with the smallest relevant behavior checks and any repository-required checks. Where tests leave a gap, use a concrete trace or a focused permitted check. Include a simplification in the final diff only when the evidence supports equivalence.

Report the target, changes and concrete maintenance benefits, checks actually run, and material gaps. If no candidate is justified, report that result with the reason.
