# Project source and resource lifecycle

Keep active source locations in item metadata and recovery details for preserved implementations in item context. A change in execution mode does not move or discard source. Continue useful work and retain original contributor attribution.

When an authorized task replaces an implementation or baseline, identify current work and preserve source needed for continued work or recovery. Record the new location and the disposition of the previous source. Keep historical review evidence associated with the work it assessed.

For item cleanup, use the [completion and cleanup scope](complete-workitem.md#cleanup). Use exact paths and refs, inspect actual contents and recovery locations, and preserve unrelated worktrees and shared roots. Do not infer ownership from prefixes or erase uncommitted work because a record calls it obsolete.

Apply the [worktree removal contract](../../../references/worktree-removal.md) to local Git worktrees and use [manage-project in delete mode](../../manage-project/SKILL.md) for selected project removal. For item cleanup, the authorized project session owns the project update. A delegated cleanup executor returns actual removals, failures and retained recovery references to that owner, who records and publishes the result once. Remote ref deletion and external history removal remain separately scoped actions.
