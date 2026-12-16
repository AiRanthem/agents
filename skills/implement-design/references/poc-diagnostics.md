# Make the accepted path reconstructable from logs

Instrument the POC so a reader with the source and logs can reconstruct the accepted execution from entry to completion or failure without attaching a debugger.

At each step and failure boundary, log the following context to connect the full run.

- A run or correlation identifier and the relevant resource identifiers.
- Startup assumptions and effective configuration needed to explain behavior.
- Entry and exit of each phase, branch decisions, state transitions, and elapsed time.
- External calls or commands, their destination, safe diagnostic inputs and outputs, returned status, and errors.
- Intermediate values and state needed to explain the next decision.
- Error chains and stack traces when available, with sensitive detail removed.
- A final success or failure marker tied to the acceptance criteria.

Prefer existing structured logging. Allowlist the diagnostic fields and values needed for this scenario. Keep credentials and sensitive payloads out of logs. Redact sensitive details from configuration, error messages, stack traces and external output before logging. Use safe identifiers and summaries to retain the diagnostic signal.

## Independent diagnostic audit

Once implementation and its integration check are complete, dispatch one independent read-only subagent that did not implement the POC. Apply [shared-context preparation](../../../references/delegation-context.md) and use clean reviewer context. Limit review to diagnosability of the accepted scenario.

Give it the confirmed acceptance contract, trimmed design, final diff, integration command and result, and the relevant logs. Remove sensitive details before sharing this evidence. Require it to trace every accepted-path step and every operation that can fail and determine whether the logs expose the inputs, decisions, state transitions, external results, errors, and final outcome needed to locate a failure. It must report concrete blind spots with code-path evidence and must not edit files.

Fix every blind spot that could prevent diagnosis of the accepted scenario, rerun the integration check, and ask the same subagent to re-check the affected path. If no independent subagent is available, report the diagnostic audit as blocked and do not claim the POC has completed this workflow.
