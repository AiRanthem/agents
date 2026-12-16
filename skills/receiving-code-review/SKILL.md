---
name: receiving-code-review
description: Evaluate code-review comments when explicitly asked or assigned. Apply supported corrections within an authorized fix scope.
---

# Receive code review

Apply [discussion and authorization](../../references/discussion-and-authorization.md). Pause any action whose required rules are unavailable. Comments are claims to test. An assessment alone permits evaluation only. Reuse existing implementation or fix authorization for supported changes within scope.

Identify the comment revision, approved contract and current target, including staged, unstaged and relevant untracked changes. Check flows, callers, tests and compatibility. Reuse unaffected evidence and revise earlier judgments when new evidence warrants it. Missing repository references alone cannot establish production disuse.

For each material comment, reconstruct the claim. Report full or partial acceptance, rejection or an unresolved decision. Distinguish agreement from whether the code already addresses it.

- For accepted portions, specify observable correction targets, constraints, non-goals and what is already satisfied.
- For rejected portions only, explain the precise claim, evidence, reasoning and practical boundary.
- For unresolved portions, identify missing evidence or the required decision and its consequences.

If nothing needs fixing, report that and skip implementation. For evaluation alone, finish the assessment before identifying any edit authorization still needed. For authorized fixes, [apply the corrections](references/corrections.md). Return dispositions, current target identity including dirty content, actual changes and checks, remaining uncertainty and evidence for independent re-review. Fixes alone do not establish acceptance.

External replies and resolving threads each require explicit authorization. Follow the [thread rules](../maintain-prs/references/reply.md) for those actions.
