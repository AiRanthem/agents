# Production implementation

Read [discussion and authorization](../../../references/discussion-and-authorization.md). Use the approved requirements, decisions, rationale, non-goals and accepted limitations. An approved final plan or authorized corrections from `$receiving-code-review` define the current implementation target. A design file is optional.

## Establish readiness and scope

Outside managed projects, check that any `design_status: implementable` still applies. Without current review status, including for a conversation-only design, explain the missing assurance and concrete uncertainty before affected edits. Ask whether to proceed unless the user has already agreed to this unchanged contract. Agreement waives only missing status. Invoke [independent design review](../../independent-review/SKILL.md) only when authorized.

Trace ownership and behavior through applicable instructions, code, callers, tests and relevant history. Map requirements and invariants privately to implementation and evidence. A difference between the current system and its target is expected. For a material contract defect use [contract correction](contract-correction.md). When assessing prior design review, apply [coverage reuse](../../independent-review/references/implementable-gate.md#reuse-independent-coverage) to changed assumptions and interactions. Equivalent documentation and contract-preserving corrections alone need no new design review.

Choose implementation details within the contract. Keep durable local reasoning in concise code comments where useful. Decompose work into actionable TODOs with ownership, dependencies, useful component and function boundaries, failure behavior, generated outputs, verification and handoff. Keep tasks in conversation or available task tracking. Require a plan only when requested or required by the active mode. For planning alone, follow [planning](planning.md) and stop before execution.

Resume approved work directly. Verify relevant assumptions and synchronize approved deferred changes to existing documents before affected code edits. Reconsider the approach only when new evidence or a user change invalidates it. Keep documentation within scope and require explicit authorization to change repository instructions such as `AGENTS.md`.

For authorized delegation, respect actual capabilities and user model choices. Bound assignments by scope, ownership, constraints, evidence and stopping conditions. Keep edits disjoint and review stable inputs. The implementation owner retains interpretation, decisions, integration, critical verification and reporting. Inspect delegated diffs and verify claims against primary evidence. Never assume model switching, separate quotas or external access. A model change cannot settle user decisions. Report unavailable gates and continue independent work.

## Implement and self-review

Apply [code quality](code-quality.md) throughout. Address relevant errors, cancellation, cleanup, uncertain outcomes, partial failure and concurrency. Check consequential boundaries before dependent work. A focused behavior or diff check can suffice for straightforward reversible changes. Verify generated changes through their sources and generation checks.

Simplify the accumulated diff. Remove superseded task changes and confirmed dead code, including pre-existing dead code. Remove tests covering only deleted behavior and keep coverage for supported behavior. Limit other cleanup to the task.

For UI work honor the design, local conventions, requested typography and assets including SVGs. Prefer realistic product-appropriate new imagery from generation or search when available. Keep required content, labels, guidance and status feedback. Remove decorative filler and repetition within scope. Use a supplied reference or create one within the approved direction when useful and feasible. Render and refine against it when possible.

## Verify behavior

Derive expectations from requirements and accepted counterexamples. For each important invariant identify a plausible defect and check whether existing tests detect it. Add tests only on request, under repository rules or for a specific regression existing coverage would miss. Cover relevant success, rejection, boundaries, missing data, errors, recovery, compatibility, concurrency and cancellation within scope. Assert observable results or state. Mock unsafe, unavailable, slow or nondeterministic boundaries. Avoid coupling tests to library internals or incidental call order.

Start with the smallest meaningful checks. Run required formatting, generation, build and static checks and broaden for shared behavior, persistence, public interfaces, concurrency or release risk. Where practical, demonstrate regression detection in a permitted disposable copy.

Inspect actual exit statuses, warnings, significant output and skipped checks. Unmatched tests, stale caches and mock-only checks cannot substantiate broader behavior. Repeat checks invalidated by changes to code, dependencies, settings or environment. Separate prior failures from regressions. Report missing checks and unresolved relevant failures without claiming full verification.

## Independent acceptance and handoff

Assess risk by consequences for public and stored contracts, concurrency, lifecycle ownership, security, compatibility, release safety and hard-to-observe failures. Early focused challenges may help. Implementers cannot independently accept their own work. Honor repository gates and report unexecuted reviews as pending. When a separate final review is scheduled, prepare the handoff without duplicating that assessment. Invoke a review skill only with authorization. For [independent implementation review](../../independent-review/SKILL.md), follow the [current-round evidence and mode rules](../../independent-review/references/implementation.md).

Refresh changed or missing inputs and required instruction reloads. Check the final diff against the contract, non-goals and quality criteria, including generated outputs, dependencies and actual evidence. Report routine internal corrections and checks in conversation. Write a report file only at a required recording boundary or by request.

A formal handoff covers these points in the user's language.

1. Implementation and verification outcomes and blockers.
2. Repository, worktree, base, HEAD, contract path or conversational version, changed and untracked files and exclusions. Identify dirty contents by fingerprint or reproducible snapshot.
3. Covered behavior and primary evidence, deviations, pending decisions and unverified boundaries.
4. Commands, working directory, relevant configuration, actual results and accessible evidence without secrets or log dumps.
5. When applicable, review status, independence, findings and disposition, pending gates and critical review areas. Claim independent acceptance only with qualifying evidence for the final contents.
