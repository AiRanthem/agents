# Project work and evidence

Perform the authorized work under the user's requested scope. Update project records only at the [recording boundaries](persistence.md#recording-boundaries), keeping necessary current facts in place and publishing one coherent authorized batch. Routine internal implementation adjustments remain in source and conversation. See [persistence](persistence.md) and [schema](schema.md).

Creation captures supplied requirements and known acceptance/delivery obligations and ends there. Design work develops the complete current contract, decisions and tradeoffs. Record actual user decisions and unresolved consequential questions. Independent review assesses the actual design and source evidence with real reviewer attribution; an author's own checks are not an independent review.

Implementation follows the approved scope and repository instructions. At a recording boundary, record only necessary code location, changed behavior, verification and remaining work. Reuse useful source and applicable earlier review evidence, assessing changed behavior and affected interactions. An unmet prerequisite is a concrete task fact to resolve or report.

Human acceptance records the user's actual conclusion. Preserve their final code/design choices and align remaining descriptive text where requested. Acceptance, source publication and delivery remain separate facts.

Record delivery for outcomes actually established: source push, merge, release, deployment or observed end-to-end behavior. Keep incomplete obligations visible. A passing test or review does not establish these outcomes. Cleanup records authorized removals and actual recovery locations.

## Remove completed work items

Apply record removal to the selected item during an authorized close or completion. A standalone removal request applies to selected items already marked complete.

- **Git.** During close or completion, establish the terminal decision against the current records and actual evidence. Include that decision in the same publication batch as removal. For standalone removal, require `done` in the item-level state or metadata and agreement across other Git copies, including the configured branch for a published item.
- **Aone.** When Aone is configured for the item or an Aone link exists, verify that the linked item has the corresponding terminal status defined for that space and item type. Use the recorded external ID. Missing, unreadable, unmapped, or conflicting status blocks removal. See [Aone mirror](aone.md).

Resolve references from surviving child items and other records within the authorized scope before cleanup. Keep any item those relationships still require. The removal request covers dedicated local source worktrees for the selected items. Apply the [worktree removal contract](../../../references/worktree-removal.md) to each confirmed worktree or verify its directory and registration are already absent. Preserve the item record and report the blocker when an associated worktree cannot be safely removed.

Once the terminal decision, relationships, and worktree cleanup are verified, remove the selected `workitems/<id>/` directory, its current state, and its index entries. Preserve the former records in Git history and preserve any local-only records before removal. Record the terminal decision and its source, verified delivery, actual worktree removal, and recovery evidence in the deletion commit or retained project records. Preserve unresolved synchronization evidence. Changes to external items or deletion of remote refs require their own authorization.

## Child work items

Create children when decomposition is authorized for outcomes that need separate scheduling, ownership or acceptance. The complete parent design must be approved and have passed independent review. Keep shared guarantees and failure boundaries in that design. Resolve consequential gaps with the design owner before creating children that depend on them.

Give each child a stable ID, a usable outcome, its inherited design and acceptance scenarios, and its actual prerequisites. Keep behavior that must ship together in one child and assign one source repository per development child. Record hierarchy and dependencies under the [schema](schema.md). Give any remaining integration work its own child. Mark the parent as an aggregate once the children cover its original acceptance criteria. The parent retains whole-system acceptance and its [source and recovery records](resource-lifecycle.md).

Publish the parent and child documents and metadata together. Report their IDs, titles, outcomes, dependencies, design paths and publication status. Each child's inherited contract proceeds to its own [design review](../../review-design/SKILL.md) within the authorized scope.
