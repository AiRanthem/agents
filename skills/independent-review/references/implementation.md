# Implementation review

All reviewers use this workflow. An unsafe design cannot excuse unsafe code. For a managed item also read [project review](implementation-project.md).

## Start each review from original evidence

Start from the original requirements, decisions, source and verification evidence. Keep prior review reports, judgments and coverage claims about this target out of every reviewer's inputs, including conversation history and memory.

When metadata, project records or PR descriptions may contain earlier verdicts, select the required fields or sections **before** displaying them. Give delegates direct paths to the originals and identify mixed sources. If the facts cannot be separated safely, obtain a neutral extract with source locations or report the evidence gap.

Review the entire change against its base initially, when required by the user or repository, or when the impact of a revision cannot be bounded.

After a local fix, the task owner retains independent coverage explicitly established for unaffected behavior while its evidence and assumptions hold. Give the reviewer the previous and current snapshots, integration base, contract, relevant scenarios and raw evidence. The owner tracks retained coverage separately from the reviewer's inputs.

Independently compare the snapshots. Review the delta, affected interactions, unresolved scenarios and gaps across all dimensions below. Expand for invalidated assumptions or concrete new evidence. Judge only the scope actually covered. An unchanged target needs no repeat review absent new evidence, a coverage gap or an explicit requirement.

## Resolve review mode

Honor an explicit choice throughout review and re-review. Otherwise choose for the current scope without asking, including after a local fix. Use `single-agent` for focused changes. Choose `multi-agent` when independent specialists can materially improve coverage of distinct risks and the required assignments can run. Pass the resolved mode to delegates. Specialists stay within scope.

In `single-agent`, one independent reviewer assesses the change alone. In `multi-agent`, read [additional review requirements](multi-agent.md) before planning and dispatch. Preserve permissions and independence in both modes.

## Keep source review read-only

Run permitted non-destructive checks. Keep caches outside the repository. No editing or generating repository files, dependency changes, commits, posting, resolving threads, external changes or ad hoc artifacts. Return the assessment to the caller, with only specifically authorized project reporting under the project rules. Exclude unrelated work. Obtain a stable snapshot before judging a moving target.

## Prepare shared context and a review plan

Read applicable instructions, original requirements, the current design, any governing plan and [code quality](../../implement-design/references/code-quality.md). Check revisions against the user's goal, binding decisions and any existing design document. A clear contract in conversation suffices. Flag material contradictions and unresolved decisions. Missing Why/What blocks the affected conclusions only.

Establish repository, worktree, comparison base, HEAD where available, design version and final diff including relevant staged, unstaged and untracked contents. Identify the exact snapshot under review, including relevant dependencies and configuration. Verify that checks apply to that snapshot. A commit alone cannot identify a dirty target.

Inspect central code, changed tests, callers and surrounding behavior. Privately map rules and non-goals to code and evidence. Prepare a neutral plan of questions, primary inputs and checks across all dimensions below, without a new document or approval step. Summaries can locate evidence but never limit scope or establish a verdict.

## Require independence and mode-specific coverage

The main agent owns the full assessment and verdict in either mode whenever qualified and independent. Anyone who implemented or fixed the target or saw prior review judgments about it must recuse. Delegate the full assessment only if the main agent is ineligible. In that case, use a clean, qualified reviewer in the resolved mode or report the independence gap.

The reviewer responsible for the verdict must personally assess every dimension, inspect primary code and judge test oracles and omissions. A fresh read-only agent or separate session qualifies with original inputs and no author deliberations, even in the same model family. A design author can independently review others' code in a fresh session but cannot second their own architecture. Disclose this when relevant.

Honor user choices, required qualifications, routing constraints, fixed models and modes, and stricter repository gates. Focus verification on named uncertainties. Explicitly assess boundaries and test oracles for high-risk public or stored contracts, concurrency, lifecycle, security, compatibility and releases.

Permitted evidence collectors may map callers, trace a counterexample or run checks. Give them bounded inputs, scope, evidence and stopping conditions. Do not duplicate broad reviews, assume pricing or separate quotas, or infer permission to export data.

## Review the implementation

Cover these dimensions at a depth set by the actual boundaries:

- **Scope:** Match every required outcome, explicit constraint and non-goal to code and evidence. Identify missing, partial or unnecessary behavior. Challenge design assumptions even when the code follows them exactly.
- **Behavior:** Trace relevant success, rejection, errors, missing data, limits, cancellation, partial failure, recovery, concurrency, security, compatibility, data safety, performance, and operations. Inspect effects on callers, shared state, feature gates, deployment assumptions, and developer workflows.
- **Tests:** Treat tests as claims, not authority. For important rules, identify a plausible wrong implementation and determine whether a test would detect it. Check reachability, assertions, skipped cases, isolation, nondeterminism, mocks, and unjustified edits to expected behavior. Test success cannot validate an incorrect oracle shared with the implementation.
- **Implementation quality:** Apply the shared code-quality standard to the cumulative change within scope against its integration base. Trace what would change without added defenses and abstractions, including across component boundaries. For avoidable complexity, show the concrete cost, the simpler path and why it preserves the guarantees.

Assign each concrete check one execution owner and share its target, command/cwd, relevant environment, status and raw-output location. Wait for an existing running owner's result by default. Reuse credible completed results after inspecting scope, relevant code/dependency/configuration/environment inputs, exit status and meaningful output. Run fresh checks for uncovered risk, stale results or inaccessible evidence; independence requires your own code and test-oracle judgment, not repeating the same test command. Start narrow and expand only for a concrete gap. A prose assertion without accessible output or reliable execution provenance is not reusable verification.

A read-only reviewer may run existing tests or non-writing commands. Propose a new regression test as a finding or handoff; do not silently create a test or mutate source to reproduce a defect. A disposable experimental copy requires permission under the active harness and must not alter the target. Clearly distinguish reproduction, concrete static trace, and untested suspicion.

## Validate findings and resolve disagreement

When code diverges from a design, decide where the correction belongs. Compare the cost of restoring the design with what would break if the implementation stayed.

- Accept a simpler mechanism that preserves the contract and explicit user decisions. Flag stale design text.
- For a compatibility regression, identify the specific external promise or trace how a supported consumer depends on the old behavior. A general compatibility goal, a constructible input and a changed output alone do not establish that dependency.
- If the evidence supports only a design discrepancy, report it separately from code defects. Challenge even an approved requirement when it adds complexity for little benefit. Explain the tradeoff and recommend whether to revise the design. Keep binding requirements in force until the user approves a change. If that decision alone prevents acceptance, report **Unable to conclude** for the affected scope.

Apply the [common standard](assessment.md). Reproduce material issues or trace a concrete path, check safeguards and intended behavior, and determine whether relevant tests detect it and actually ran. Finish the assigned scope even after finding a blocker. Group symptoms by cause and state the required outcome without prescribing extra mechanisms. Report dead code when this change removes the last supported production caller or misses explicitly required cleanup. Separate unrelated baseline debt. Never implement a fix during review.

## Report acceptance and stop

Lead with introduced findings and clickable locations when available. State explicitly when none were found. Report **Pass**, **Changes required** or **Unable to conclude** with reasons. Missing resolved mode, essential contract, qualified reviewer, stable target, actual required assignments, coverage (including full assessment, high-risk boundaries, quality and test oracles) or essential verification prevents Pass.

Identify the target and base, mode, independent reviewers and actual coverage. Support the verdict with decisive code paths, test strengths and gaps, checks run or reused and their validity. Explain unresolved risk, disagreements and any departures from the requested review. Separate baseline warnings.
