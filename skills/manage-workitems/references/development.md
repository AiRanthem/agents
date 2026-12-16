# Project development

Use [discussion and authorization](../../../references/discussion-and-authorization.md). Read the current requirement, design, decisions and original project, main-workspace and source instructions. Use the management project for records and the recorded worktree for code. Preserve useful prior work and evidence. For a replacement implementation or execution-mode change, follow [resource preservation](resource-lifecycle.md).

Follow the requested stage and its project rules. Registration alone authorizes none of these stages.

- **Design.** Use [explore-design](../../explore-design/SKILL.md). Keep discussion in conversation until whole-design approval. Record actual decisions, authors and approval sources. Follow the [project handoff](../../explore-design/references/project-mode.md) for implementation or requested decomposition.
- **Design review.** For authorized [independent design review](../../independent-review/SKILL.md), supply the stable original inputs under [design project rules](../../independent-review/references/design-project.md). Check changed assumptions and interactions before [reusing coverage](../../independent-review/references/implementable-gate.md#reuse-independent-coverage). Record the assessed design without adding unreviewed changes.
- **Implementation.** Read the approved contract, review findings and actual prerequisite behavior. Reuse the source location or create one within scope under repository conventions. Record repository, branch, base and path. Resolve missing requirements or dependencies before affected edits and continue independent authorized work. Use [implement-design](../../implement-design/SKILL.md) in the requested mode.
- **Implementation review.** For each authorized [independent implementation review](../../independent-review/SKILL.md), preserve the user's mode choice and follow the [implementation handoff](../../independent-review/references/implementation-project.md). Keep earlier review judgments out of reviewer inputs.

At a [recording boundary](persistence.md#recording-boundaries), update the actual source location, verification and remaining uncertainty. Record reviews with their real targets, reviewers, findings, reports and results. At human acceptance, preserve [user-finalized code and design](complete-workitem.md#human-final-drafts).
