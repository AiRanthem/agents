# Runnable proof of concept

Demonstrate one confirmed scenario quickly, or restore a failed run. Keep the result disposable and diagnosable from logs. Its success proves only that scenario. Keep POC designs, tasks and review artifacts out of repository files.

For a managed work item, read the complete requirement, design and original project and source instructions. Use the recorded source location. In execution, record confirmed scope and actual results in existing project context and metadata. Commit and push authorized record updates under [project publication](../../manage-workitems/references/persistence.md).

## Confirm the scenario

Before trimming, issuing a final plan or editing code, obtain explicit user confirmation of one runnable scenario. Establish the environment and starting state, exact inputs or actions, observable success condition and expected evidence, including required logs. Silence or a broad request to prove feasibility cannot supply acceptance criteria. When missing or ambiguous, inspect the design and relevant code, propose the smallest concrete scenario and continue only independent read-only investigation while awaiting confirmation.

## Confirm the trimmed design

Trace the confirmed scenario and its callers. Explain what the evidence can prove and how the code will become runnable. On resumption or repair, reuse the confirmed scenario and trimmed design while they still apply. Recheck the environment and code assumptions. For a failed POC, read [runtime repair](poc-repair.md) before proposing or making changes.

For a new or materially changed trim, obtain confirmation of three groups before the final plan or affected edits.

- **Do** only what the acceptance happy path requires.
- **Do not** include other goals, rollout or unrelated hardening, compatibility, recovery, cleanup, cancellation, concurrency or quality work. Retain behavior needed for correctness, security, readability or maintainability of the scenario.
- **Modify** only the explicitly identified approved behaviors that will be simplified, hard-coded, bypassed or replaced.

Show the shortest execution path, components and ownership, data flow or interfaces, environment assumptions, shortcuts, [diagnostic logging](poc-diagnostics.md) and minimal integration check. Settle choices affecting the scenario. Keep the trim in conversation or the managed plan. Confirmation authorizes in-scope implementation only. Reconfirm only if evidence changes the acceptance contract or trimmed design.

## Deliver the selected result

In read-only planning, return the confirmed scenario and trimmed design as a single plan. Include ordered actions, minimal happy-path integration check, logging and final independent diagnostic audit. For repair include the failure point supported by runtime evidence and the proposed fix. Direct the executor to resume `$implement-design` **in POC mode** with the confirmed plan. Stop without repository writes or implementation claims.

In execution, implement the confirmed trim directly. Prefer a simple existing path. Use hard-coded values or narrow bypasses only within the confirmed trim and with readable, maintainable, correct and secure behavior. Follow governing quality and safety rules. Avoid production features, unrelated defensive behavior, broad review, refactoring, cleanup or formatting churn. Restrict documentation and comments to deliberate shortcuts, invariants or safe use.

## Validate the happy path

Instrument the accepted path under [diagnostics](poc-diagnostics.md). Use the smallest integration or end-to-end check that exercises the scenario and verifies the agreed evidence. Reuse existing runnable steps. Add a check only for missing scenario coverage. Do not write unit, component, regression, negative, boundary, compatibility, concurrency or recovery tests.

Prefer real components and environment. Use a minimal substitute only for an unsafe or unavailable external boundary. Disclose the substitution and what it proves. If the real boundary is required, report partial evidence and what remains missing. Continue independent checks. Obtain user confirmation before changing the scenario or trim.

Inspect the exit status, observable result and logs. On failure use [runtime repair](poc-repair.md) and rerun the affected check. After success, keep validation within scope and complete the [independent diagnostic audit](poc-diagnostics.md#independent-diagnostic-audit).

Report the confirmed scenario and result, changed files and shortest runtime path, exact integration command, environment, observable outcome, log location, independent audit result and corrected blind spots. Explain shortcuts, exclusions and why the POC cannot establish production readiness.
