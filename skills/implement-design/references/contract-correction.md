# Correct the production contract

When the approved contract contradicts itself or proves infeasible, retain the failing scenario, affected requirement and proposed correction. Investigate the alternatives and explain effects on callers, runtime behavior and maintenance. Combine related questions for the decision owner. Pause only dependent work. Preserve the agreed guarantees and acceptance criteria until the user approves a change.

After the user approves a material Why/What correction, reassess the whole implementation, TODOs and review evidence against it, retaining still-correct work and evidence. Approval of a previous contract does not approve a material contract change.

- In execution, approval of a concrete correction authorizes updating the existing design in its language. For a standalone document, set its frontmatter to `design_status: review-pending`. For a managed project, update the item's spec and record pending review in project metadata under the [project workflow](project-workflow.md). Keep implementation tasks and history out of the design.
- For an existing design in read-only planning, leave all files unchanged, restate the approved correction in conversation and retain the existing paths and agreed edits for execution synchronization. This does not authorize creating a design file.
- For a conversation-only design, restate the revised approved contract without creating a document.
