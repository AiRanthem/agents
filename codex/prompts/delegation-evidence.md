# Shared evidence and judgment

Give each concrete check one execution owner in the task tree. Share the target, command, working directory, relevant environment, status (`running`, `passed`, `failed`, `stale`) and accessible raw output. Wait for a running owner's result by default. Before reusing a result, check its scope, inputs, exit status and logs.

Add checks for uncovered risks, invalidated results or inaccessible evidence. For an interim review of a local fix, focus independent reassessment on the changed paths, affected behavior and evidence invalidated by the fix. Reuse evidence whose inputs and assumptions still apply. Expand the review when a change invalidates evidence across the target. For a formal re-review or sign-off, follow the applicable workflow's required mode, coverage, independence and final-target requirements.

The lead inspects critical code, test oracles and the necessary complete contract. For interacting changes, trace a representative operation across owners and test the failure most likely to break the shared behavior. For example, check whether a retry after replacement still targets the original object. A specialist's local pass covers only its stated scope.

Resolve conflicting findings with a distinguishing check. Ask the owner for missing evidence or a bounded correction. When the underlying assumption fails across assignments, the lead revisits the shared decision before authorizing more work. Avoid duplicating whole investigations or assigning every executor a verifier. Stop verification once acceptance is met.
