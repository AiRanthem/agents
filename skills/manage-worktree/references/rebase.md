# Rebase the current worktree

A rebase request covers local history rewrite, saving and restoring local changes, conflict resolution within confirmed intent, a safety branch on the conflict path and non-destructive verification. Do not publish rewritten history. Keep safety branches and stashes unless deletion of those specific resources is authorized, even when removing a worktree.

## Establish the replay

Identify the worktree, branch, original `HEAD` OID, target ref and OID, replay range and required merge topology. Check staged, unstaged, untracked, ignored and submodule state and active Git operations. Only resume a matching attempt based on worktree, branch, original and target OIDs, recovery refs and current Git state. Stop for other operations, an unmatched detached `HEAD`, ambiguous replay or merge policy, or work that cannot be safely preserved.

Refresh only the applicable remote ref when current state or repository rules require it. Pin the resulting target OID and reassess risk if the target changed. Stop if another process changes it during the operation. If already based on the target with nothing to replay, report that without changes.

Inspect changed paths and relevant history. If replay overlaps upstream changes, semantic dependencies cross files or local work overlaps the resulting tree, start [conflict recovery and verification](rebase-conflicts.md) before replay. A dirty tree or hypothetical risk alone does not justify this path. Without concrete risk, proceed directly with the recorded original tip and any stash OID. Skip extra worktrees, safety branches, trial runs, range diffs, independent review and broad tests on this direct path.

## Preserve and replay

For a dirty tree, record staged, unstaged and untracked changes. Stash with `--include-untracked` and a unique marker. Locate the OID by marker and verify its first parent matches the original tip. Stash positions are shared across worktrees. Preserve ignored files only when relevant and authorized. For state the stash cannot represent, including modified submodules, secure alternative recovery first. Keep recovery commits out of the replay and verify recoverability and a clean worktree before rebasing.

Choose ordinary rebase, `--onto` with a known old base, or `--rebase-merges` according to history and repository requirements. Use `--no-autostash` and `--no-update-refs`. Skip, drop, combine or accept an empty commit only with evidence of equivalent or intentionally superseding changes. If risk emerges or a direct replay or restoration conflicts, follow the [appropriate recovery path](rebase-conflicts.md) immediately.

## Verify and restore

Verify the pinned target is an ancestor of the new tip and account for omitted or empty commits. Restore any stash by recorded OID with its index state. After interruption, determine replay and restoration progress from recorded tips, recovery evidence and actual state. Never reapply over partial restoration. Compare staged, unstaged and untracked results with saved content and explain intentional differences. Check for unfinished rebase or unresolved index entries. Complete any required conflict-path verification before concluding.

Report the worktree, branch, original tip, pinned target, new tip, rebase mode, local restoration, stash OID if present, checks, results, exact cleanup candidates and uncertainty.
