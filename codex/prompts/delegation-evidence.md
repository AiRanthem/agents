# Shared evidence and judgment

Give each concrete check one execution owner in the task tree. Share the target, command, working directory, relevant environment, status (`running`, `passed`, `failed`, `stale`) and accessible raw output. Wait for a running owner's result by default. Before reusing a result, check its scope, inputs, exit status and logs.

Add checks for uncovered risks, invalidated results or inaccessible evidence. For an interim review of a local fix, focus independent reassessment on the changed paths, affected behavior and evidence invalidated by the fix. Reuse evidence whose inputs and assumptions still apply. Expand the review when a change invalidates evidence across the target. For a formal re-review or sign-off, follow the applicable workflow's required mode, coverage, independence and final-target requirements.

Share facts, navigation and check results. The lead inspects critical code, test oracles and the necessary complete contract; quality and specialist reviewers focus on assigned boundaries. Avoid duplicating whole investigations or test runs, or assigning every executor a verifier. Fill essential evidence gaps and stop verification once acceptance is met.
