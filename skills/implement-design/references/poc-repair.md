# Repair a failed POC from runtime evidence

Read the available logs for the failed run before changing code. Correlate them by run and resource identifiers, reconstruct the execution and compare the observed steps with the accepted scenario. For startup failures or missing application logs, inspect available scheduling, launch, exit or log collection evidence. Locate the earliest observable divergence, trace it to the owning code or external boundary and distinguish the root fault from later symptoms.

- When runtime evidence identifies the fault, state that evidence and, in execution, repair the owning path within the selected scenario.
- When the cause is unclear, collect the evidence that distinguishes the remaining explanations. In execution, add focused [diagnostics](poc-diagnostics.md) only if the unresolved interval is in a path the POC can instrument. Rerun the same scenario when permitted by the active mode and authorization. If the validation environment is unavailable, request the specific run or evidence needed.
- Change the approach as needed within scope. Obtain the user's decision before changing the claim, acceptance criteria or an explicit constraint.

In read-only planning, return the evidence-backed proposal in the POC plan. After an authorized repair, repeat the [happy-path check and diagnostic audit](poc.md#validate-the-happy-path) on the repaired state.
