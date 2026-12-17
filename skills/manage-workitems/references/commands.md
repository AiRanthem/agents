# Direct project file maintenance

## Reading and setup

Resolve the [project context](project-context.md). Read the affected metadata, requirement and any existing design, decisions and context, plus the original instructions for associated business and source workspaces. A request to change project records includes publication to the configured project branch. Preserve a read-only task's boundary.

## Progress report

Build the requested view from current item metadata and supporting evidence on demand. Write a self-contained report for the person tracking the work. Give each full ID and title, substantive status, design and implementation progress, dependencies, source branch/worktree, actual review and acceptance, delivery obligations and unresolved facts. Distinguish recorded evidence from facts verified live for the report. Reporting alone does not authorize changes or remote writes.

## Operations

Update only the affected facts at their owning paths under the [record layout](schema.md). Keep IDs, relationships and live references consistent. Inspect actual prerequisite state when relevant and record concrete gaps in context. Use Git history for superseded versions.

- For creation, allocate a full ID using a free sibling code under the [identity rules](schema.md#identity-and-relationships). Start with minimal metadata and a requirement document covering the supplied goal, scope, acceptance and delivery obligations. Leave unknown facts unresolved. Stop after publication unless additional work was requested.
- Update titles, dependencies, archive markers and any custom document routes in metadata. Archiving preserves identity and facts. For a defect in delivered work, open a separate item with `fixes` pointing to the original and retain its delivery history.
- Keep actual findings and [evidence](evidence.md) needed for decisions, resumption, review or delivery. Record real authors, reviewers, approvals, verification and outcomes. Recording a result alone establishes neither authorship nor review. Leave unperformed work unverified.

## Publication

Apply [recording and publication rules](persistence.md) before edits. Commit and push related project updates in one authorized batch. Report changes, actual publication and any separate [Aone synchronization](aone.md).
