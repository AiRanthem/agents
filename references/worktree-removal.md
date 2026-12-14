# Local Git worktree removal

Identify the exact authorized worktree, its `HEAD` OID, and any separately authorized local branch deletions. Use repository ref mappings and actual worktree registrations. Preserve shared roots, unrelated worktrees and refs, and remote recovery refs. Keep protected, base, shared, or still-checked-out branches. Establish a rebase safety branch's identity from its recorded full ref and OID.

Before removal, establish all of the following:

- The target has no staged, unstaged, or non-ignored untracked changes and no unfinished Git operation. Check paths hidden by index flags separately. Protect any explicitly retained file.
- Submodules and nested repositories covered by the removal have no local-only work. Verify their cleanliness and remote recovery independently.
- The target `HEAD` and every authorized branch OID to be removed are reachable from retained live remote refs. Record the repository URL, full ref and observed OID. Check the exact ref on the remote and prove equality or ancestry against its live tip. Follow repository remote namespace restrictions. Local tracking refs and merge status alone do not establish recovery.

If any condition is unresolved, retain the affected resource and report the gap. Recheck the applicable evidence immediately before deletion and prevent concurrent edits to the target. From a surviving worktree, use `git worktree remove` without force. Delete authorized local branches only after confirming each ref still has the recorded OID and is safe to delete.

Remove ignored files with the worktree under the same authorization. Save an ignored file separately only when the user explicitly asks to keep it.

Verify that the removed path and Git registration are absent and that the retained remote refs still allow recovery of the recorded OIDs. When a command fails or its result is uncertain, inspect the exact paths, registrations and refs before retrying. Report actual removals, retained resources and the refs and commands needed to recover the recorded commits.
