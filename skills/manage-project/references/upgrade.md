# Upgrade Project

Upgrade the selected project's instructions **and existing records** to the current [layout](../../manage-workitems/references/schema.md) and [workspace template](../assets/workspace/AGENTS.md). A preview reports proposed changes only. Respect narrower requests. Leave other projects, business checkouts, local resources, skill installations and external systems untouched.

Read the project's original instructions, business constraints, configuration, Git changes, item documents and existing state. Include archived, cancelled, custom and partially upgraded records. Compare old and current locations by stable ID. Protect unrelated changes and unpublished material.

## Consolidate in place

- Reconcile each item's metadata, separate state (including `.project/state/`), decisions, context, logs and original evidence. Move unique current facts to their homes in the layout before removing duplicates. Preserve identity, reservations, relationships, obligations, approvals and their sources, substantive authorship, reviews at the versions assessed, human acceptance and actual delivery.
- Preserve active work, retained implementations, slices, external IDs, unresolved outcomes and exact recovery paths, refs and commits with their respective versions. A newer design does not establish implementation or review. Keep original reports and user-finalized requirements and designs intact.
- Remove superseded choices, progress diaries, redundant content hashes and process-only fields from current records. Preserve any unique evidence identifying the work reviewed or accepted. Keep live decisions and recovery details concise. Remove empty optional documents and retired state files once their useful content is accounted for and references have been updated. Use Git for committed history. Preserve local-only evidence before removal. Do not move the old ledger into a new file.
- Move item-specific information out of project context before dropping progress tables. Preserve project background, shared constraints and outstanding facts without a surviving item. Update project and item instructions, workflow, recovery guidance and live links to the new locations. Remove obsolete commands and bypasses. Preserve project-specific rules and match the [recording boundaries](../../manage-workitems/references/persistence.md#recording-boundaries).
- Resolve conflicts from original evidence. If a saved snapshot differs from live work, preserve the original evidence at its target and flag the discrepancy. Keep material of uncertain ownership or meaning in place and report it. Continue independent cleanup. Ask only for consequential choices that require the user.

## Verify and publish

Compare before and after for complete item coverage, relationships, effective decisions, evidence and recovery. Check configuration, paths, references and resolved template fields. Compare stale links with the original version. Preserve access to historical evidence without rewriting the assessment. A repeat upgrade with unchanged inputs should produce no changes. Publish the authorized batch under [project publication](../../manage-workitems/references/persistence.md) only when there is a diff. Report what was consolidated, retained or unresolved and the actual publication outcome.
