---
name: manage-workitems
description: Create, find, update, close, complete or archive project work items. Record acceptance and delivery. On close or completion, clean up dedicated local development resources and remove the item from active project records. Remove previously completed records, clean up local resources, or split a reviewed design on request. Publish authorized record updates and report actual progress. Exclude routine internal code adjustments with no recording request.
---

# Manage Work Items

Read the selected project's `AGENTS.md`, configuration and affected work-item documents. Locate associated repositories and original instructions through [project context](references/project-context.md). Maintain Markdown and YAML directly at their existing paths under the [record layout](references/schema.md). Local files are the working state.

Apply the [recording boundaries](references/persistence.md#recording-boundaries) before changing project records. Publish necessary authorized updates as one coherent batch at that boundary under [persistence](references/persistence.md). Preserve unrelated edits and retain local work if publication fails. Project-record publication does not authorize source code publication, deployment, messaging or deletion. Optional [Aone mirroring](references/aone.md) is a separate outcome.

For creation, record the user's goal, known scope, acceptance and delivery obligations. Leave unknown facts unresolved. Allocate a full ID using a free sibling code under the [identity rules](references/schema.md#identity-and-relationships) and create its requirement/context documents. Creation ends after these records are persisted; design, decomposition and implementation follow the user's requested scope.

For requested decomposition, use the [child work item rules](references/workflow.md#child-work-items) to publish the parent and children together.

For an update, change the complete current document and corresponding metadata together. Keep IDs, dependency references and document paths consistent. Archiving preserves identity and facts. A defect in delivered work gets a separate item with `fixes` pointing to the original; preserve its delivery history. [Workflow](references/workflow.md) describes the business facts to maintain.

For an authorized close or completion, [finalize the item and remove its active records](references/complete-workitem.md#close-or-complete-an-item) in the same task. For a standalone request to remove previously completed items, apply the [record removal requirements](references/workflow.md#remove-completed-work-items).

In necessary records, identify actual authors, reviewers, user decisions, verification and delivery. A registrar is not automatically an author or reviewer. Human acceptance records the user's actual conclusion about the current work. Preserve user-finalized code and design and distinguish acceptance from independent review. Unperformed work remains unverified.

Use [develop-workitem](../develop-workitem/SKILL.md) for requested design or implementation. Load [completion and cleanup](references/complete-workitem.md) for acceptance, delivery, closing or completing an item, or a standalone cleanup request.

## Progress report

Read the current project and selected item files. Write a self-contained report for the person tracking the work. Give each full ID and title, substantive status, design and implementation progress, dependencies, source branch/worktree, actual review and acceptance, delivery obligations and unresolved facts. Distinguish recorded evidence from facts verified live for the report. Reporting alone does not authorize changes or remote writes.

At a recording boundary, maintain only necessary findings in existing context or [evidence](references/evidence.md). Report what changed and the actual commit/push or external synchronization outcome. Read-only planning remains read-only.
