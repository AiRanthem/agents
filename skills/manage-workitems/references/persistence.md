# Project publication

## Recording boundaries

Update durable project records only for an explicit recording request, a material change to requirements, key design decisions, dependencies or blockers, review, acceptance or delivery, or a necessary formal handoff or recovery checkpoint. A formal handoff prepares work for review, acceptance or delivery; finishing an editing turn is not a handoff.

Internal simplification, renaming, formatting, helper changes and repeated checks under an unchanged contract belong in source and conversation. They do not trigger project-document, metadata, fingerprint or verification-list updates, record commits or pushes.

At a recording boundary, keep only facts needed for decisions, resumption, review or delivery. Include source identity and verification evidence when needed for that boundary. Retain earlier evidence at the source snapshot actually checked; do not treat it as validation of later edits. Update related records together without adding an implementation diary.

## Publication

Write necessary authorized project documents, metadata and configuration directly at their final paths. Commit and normally push the task's related record changes as one coherent batch at the recording boundary when covered by the project's publication instructions. Include only authorized edits within shared files. Preserve unrelated edits, staged changes and existing source work.

Resolve the exact destination under the repository's remote and branch mapping. Before a normal push, verify that every commit and change the destination would gain is within publication scope, including earlier local commits. If unrelated history is present, preserve it locally and prepare only the authorized changes against the verified destination when they can be separated safely. Project-record publication does not authorize source submission, deployment, messaging or deletion.

A failed commit or push leaves the files and local commits available for [recovery](recovery.md). After concurrent updates, reconcile with the published records and verify the combined hierarchy and dependencies even when Git merges cleanly. If another item already published the proposed sibling code, keep its identity and reassign only unpublished IDs, updating descendants, paths and references together before retrying. Check the destination first if the earlier push outcome is uncertain. Preserve user work and use a normal push.

Use the published project item identity when creating its [external mirror](aone.md). Report Git publication and external synchronization separately. Preserve actual external IDs and unresolved outcomes so a later attempt does not duplicate work.
