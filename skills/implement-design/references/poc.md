# Runnable proof of concept

Demonstrate one observable scenario quickly, or restore a failed run. Keep the result disposable and diagnosable from logs. Its success proves only that scenario. Keep internal drafts and review artifacts out of repository files.

For a managed work item, read the requirement, any existing design and original project and source instructions. Use the recorded source location. In execution, record the selected scope and actual results in existing project context and metadata. Commit and push authorized record updates under [project publication](../../manage-workitems/references/persistence.md).

## Choose the smallest meaningful demonstration

Identify the claim to test. From the request, code and actual environment, select one runnable scenario with concrete inputs, observable success and [diagnostic evidence](poc-diagnostics.md). Reuse prior decisions when applicable. For a failed run, follow [runtime repair](poc-repair.md).

Trace the shortest path that tests the claim. State what the run can prove, the shortcuts and the integration check. Omit unrelated production features. Keep correctness, security and data protections. Choose reversible shortcuts within scope. Ask only if the intended proof is ambiguous, a shortcut would change what counts as success, or permission is missing. Combine related choices into one question.

## Deliver the selected result

For planning alone, include the scenario, minimal changes, integration check, logging and independent diagnostic audit. For repair include the failure evidence and proposed fix. Resume in POC mode when execution is authorized.

In execution, implement the minimal path directly. Fixed inputs and substitutes must preserve the behavior being demonstrated. Follow governing quality and safety rules. Avoid production features, unrelated defensive behavior, broad review, refactoring, cleanup or formatting churn. Restrict documentation and comments to deliberate shortcuts, invariants or safe use.

## Validate the happy path

Instrument the accepted path under [diagnostics](poc-diagnostics.md). Use the smallest integration or end-to-end check that exercises the scenario and verifies the agreed evidence. Reuse existing runnable steps. Add a check only for missing scenario coverage. Do not write unit, component, regression, negative, boundary, compatibility, concurrency or recovery tests.

Prefer real components and environment. Use a minimal substitute only for an unsafe or unavailable external boundary. Disclose the substitution and what it proves. If the real boundary is required, report partial evidence and what remains missing. Continue independent checks. Preserve the agreed claim.

Inspect the exit status, observable result and logs. On failure use [runtime repair](poc-repair.md) and rerun the affected check. After success, keep validation within scope and complete the [independent diagnostic audit](poc-diagnostics.md#independent-diagnostic-audit).

Report the selected scenario and result, changed files and shortest runtime path, exact integration command, environment, observable outcome, log location, independent audit result and corrected blind spots. Explain shortcuts, exclusions and why the POC cannot establish production readiness.
