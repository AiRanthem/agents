---
name: receiving-code-review
description: Evaluate code-review comments when explicitly asked or assigned. Apply supported corrections within an authorized fix scope.
---

# Receive code review

Apply [discussion and authorization](../../references/discussion-and-authorization.md). Pause any action whose required rules are unavailable. Comments are claims to test. An assessment alone permits evaluation only. Reuse existing implementation or fix authorization for supported changes within scope.

Identify the comment revision, current contract and current target, including staged, unstaged and relevant untracked changes. Check flows, callers, tests and compatibility. Reuse unaffected evidence and revise earlier judgments when new evidence warrants it. Missing repository references alone cannot establish production disuse.

For each material comment, judge the observation, the need for a change and the proposed remedy separately. What materially fails for a supported use or guarantee if the code stays as it is? Compare with the baseline and the requested outcome. Leave optional changes out when their benefit does not justify their complexity.

Minimize the complexity of the finished change from the first round. Consider related comments together. Before adding state, branches or safeguards, check whether removing or replacing earlier task changes or reusing existing behavior solves the problem more simply. Require a concrete reason why the simpler approach falls short.

Report full or partial acceptance, rejection or an unresolved decision for each material comment. Ground each judgment in evidence and distinguish agreement from what the code already satisfies.

- For accepted portions, explain the impact and specify the smallest sufficient observable correction, constraints and non-goals.
- For rejected portions, explain the precise claim, reasoning and practical boundary.
- For unresolved portions, identify missing evidence or the required decision and its consequences.

If nothing needs fixing, report that and skip implementation. For evaluation alone, finish the assessment before identifying any edit authorization still needed. For authorized fixes, [apply the corrections](references/corrections.md). Return dispositions, current target identity including dirty content, actual changes and checks, remaining uncertainty and evidence for independent re-review. Fixes alone do not establish acceptance.

Use the calling task’s authorization for external replies. [PR maintenance](../maintain-prs/SKILL.md) includes replies to human review comments. Assessment alone does not. Resolve threads only on explicit request. Follow the [thread rules](../maintain-prs/references/reply.md) for those actions.
