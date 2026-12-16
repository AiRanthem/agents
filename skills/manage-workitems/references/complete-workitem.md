# Work-item completion and cleanup

Read the current requirement, design, acceptance and declared delivery obligations. Apply [discussion and authorization](../../../references/discussion-and-authorization.md). Inspect actual source and external evidence before updating the item's existing records and metadata. Publish the outcome and cleanup evidence together under [persistence](persistence.md). Source publication, deployment and external actions require covering authorization.

Record each obligation with its actual evidence and result. Distinguish source-branch publication, PR creation, merge into the target branch, build, release, deployment and end-to-end behavior. A project commit alone does not establish delivery. Record verified outcomes even if other obligations remain pending. Before reporting completion, compare those outcomes with the full set of declared obligations.

## Human final drafts

During human acceptance, preserve the user's final code and design, including intentional behavior, interface and constraint changes. Record the actual final-edit source; file differences alone do not prove authorship or acceptance. Keep the work in acceptance/delivery unless the user requests a return to ordinary development.

Record an explicit acceptance conclusion for the actual current implementation. Reuse an existing conclusion that covers subsequent finalization, preserving its real source. Without a covering conclusion, report acceptance as pending. Keep independent review records attached to the targets actually reviewed; human acceptance must not be relabeled as an independent review.

Compare the accepted implementation with this item's current spec. Preserve user-finalized design text and align remaining outdated descriptions only where the user left them for reconciliation. Record the accepted code target, inspected scope, user source, intentional differences and remaining delivery obligations. This factual alignment needs no additional approval or independent review when covered by the user's acceptance. Downstream items retain their designs and assess relevant prerequisite changes in their own work.

A PR, tests or an AI pass do not establish human acceptance. For an aggregate, assess evidence against every original acceptance criterion. A defect or unfinished prerequisite affects the obligations that actually depend on it; retain the original delivery history and describe the outstanding work explicitly.

## Close or complete an item

Record successful completion when the applicable acceptance and delivery obligations are established. Record cancellation when the user closes the item as cancelled. Preserve verified delivery history and record the user's actual decision. Verify requested and authorized PR, issue or mirror transitions separately and record any pending result.

Once the selected item reaches its authorized terminal state, read the [record removal rules](remove-completed.md) before [local resource cleanup](#cleanup). Complete cleanup and removal of the item directory and current project entries in the same task. Publish the result in the same batch and retain the terminal decision, delivery and recovery evidence in Git history. If record removal is blocked, keep the item at its verified terminal state and record what remains.

## Cleanup

An authorized close or completion includes cleanup of the selected item's dedicated local worktrees and local branches once the item reaches that terminal state. Perform it in the same task without a separate cleanup request. Acceptance, delivery in progress, and status reporting alone do not trigger cleanup. A standalone cleanup request covers the specified local resources.

Identify resources from the item records and live Git state. Apply the [worktree removal contract](../../../references/worktree-removal.md) to each candidate. Honor explicit requests to retain resources. Keep active or shared resources, any source still needed for pending work, and any worktree or branch with unpreserved changes or insufficient recovery evidence. Preserve main-workspace roots, shared environments, repositories, sibling resources, and remote recovery refs. Remote ref deletion requires separate authorization.

Verify removals and record the actual results, retained recovery refs, and any blockers. A cleanup blocker leaves the item's verified closure or delivery intact. Keep requirements, designs and source history. If the user explicitly discards unfinished work, record that decision and its source. Apply [resource preservation](resource-lifecycle.md) to snapshots, caches and replacement workspaces.
