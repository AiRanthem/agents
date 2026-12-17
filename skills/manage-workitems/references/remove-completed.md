# Remove completed work items

Apply record removal to the selected item during an authorized close or completion. A standalone removal request applies to selected items already marked complete.

- **Git.** During close or completion, establish the terminal decision against the current records and actual evidence. Include that decision in the same publication batch as removal. For standalone removal, require `done` in item metadata (or existing legacy state) and agreement across other Git copies, including the configured branch for a published item.
- **Aone.** When Aone is configured for the item or an Aone link exists, verify that the linked item has the corresponding terminal status defined for that space and item type. Use the recorded external ID. Missing, unreadable, unmapped, or conflicting status blocks removal. See [Aone mirror](aone.md).

Resolve references from surviving child items and other records within the authorized scope before cleanup. Keep any item those relationships still require. The removal request covers dedicated local source worktrees for the selected items. Apply the [worktree removal contract](../../../references/worktree-removal.md) to each confirmed worktree or verify its directory and registration are already absent. Preserve the item record and report the blocker when an associated worktree cannot be safely removed.

Once the terminal decision, relationships, and worktree cleanup are verified, remove the selected `workitems/<id>/` directory, any remaining legacy state and any index entries. Preserve the former records in Git history and preserve any local-only records before removal. Record the terminal decision and its source, verified delivery, actual worktree removal, and recovery evidence in the deletion commit or retained project records. Preserve unresolved synchronization evidence. Changes to external items or deletion of remote refs require their own authorization.
