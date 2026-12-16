---
name: manage-worktree
description: Create a Git worktree and tracked remote branch, or rebase the current worktree onto a selected ref.
---

# Manage a Git worktree

Identify the repository, worktree and requested operation. Respect repository naming, ref mappings and remote restrictions. Preserve unrelated work and configuration. Resolve ambiguous targets or scope before changing state. Read the applicable instructions before each operation. If unavailable, preserve the current state and pause that operation.

- [Create](references/create.md) a branch and linked worktree, including create-only remote publication and upstream tracking. Leave existing worktrees intact.
- [Rebase](references/rebase.md) the current branch locally. Pushes, PR changes, sign-off rewrites and recovery ref deletion require separate authorization. Read [conflict recovery and independent verification](references/rebase-conflicts.md) only when replay or restoration has concrete conflict risk or actually conflicts.

Verify the actual local and applicable remote state. Report partial outcomes and retain recovery evidence when blocked.
