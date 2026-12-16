# Production implementation

## Establish readiness and scope

Trace the requested behavior through actual callers, code and tests. Use [explore-design](../../explore-design/SKILL.md) for missing design decisions. A straightforward fix to established behavior needs no new design. A standalone design can stay in conversation.

Before dependent edits, check [existing coverage](../../independent-review/references/implementable-gate.md#reuse-independent-coverage) against actual prerequisites. For managed items and any design the work relies on, obtain [independent design review](../../independent-review/SKILL.md) wherever coverage is missing or invalid. Respect explicit deferrals and required gates. In planning alone, identify remaining reviews in the plan.

Address design blockers under [contract correction](contract-correction.md). Synchronize existing designs and reassess affected decisions before dependent work. Report unavailable gates and continue unaffected work.

## Implement and self-review

Start from the direct path through existing code. Apply [code quality](code-quality.md) before adding defenses or abstractions and again to the integrated diff. Organize work around dependencies, ownership and verification. Keep delegated edits disjoint and verify them against primary evidence. Changing repository instructions such as `AGENTS.md` requires explicit authorization.

Check consequential failure paths, including partial effects, cleanup and concurrency where relevant. Trace the finished paths and simplify redundant defenses and abstractions. Remove superseded task changes and confirmed dead code, including pre-existing dead code. Remove tests covering only deleted behavior while retaining coverage for supported behavior. Limit other cleanup to the task.

For UI work honor the design, local conventions, requested typography and assets including SVGs. Prefer realistic product-appropriate new imagery from generation or search when available. Keep required content, labels, guidance and status feedback. Remove decorative filler and repetition within scope. Use a supplied reference or create one within the approved direction when useful and feasible. Render and refine against it when possible.

## Verify behavior

Derive expectations from the requirements. For each important guarantee, identify a plausible defect and check whether existing tests would catch it. Add tests only on request, under repository rules or for a specific regression existing coverage would miss. Assert observable results. Isolate unsafe or unavailable boundaries.

Start with focused checks. Cover consequential interactions, failure and recovery paths. Run required formatting, generation, build and static checks. Verify generated output against its source. Inspect exit status, warnings, skipped checks and actual coverage. Repeat checks invalidated by changes. Distinguish prior failures from regressions.

## Independent acceptance and handoff

The task owner obtains [independent review](../../independent-review/SKILL.md) of the integrated production result from a clean reviewer outside implementation and fixes. Respect any designated workflow, explicit deferral and repository gates. Executors return evidence without launching duplicate reviews.

Resolve disputed findings against primary evidence. Fix supported blockers in scope, verify and obtain fresh review of the final result. Stop when only optional improvements remain. Report missing independent coverage honestly.

Keep routine results in conversation. For formal handoff identify the worktree, base, exact target including dirty changes, contract, verification evidence, actual review and remaining risks. Exclude secrets. Write reports only as requested or required by the project.
