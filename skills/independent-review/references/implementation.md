# Implementation review

Use this implementation path as the sole workflow for the lead and all delegated aspects. An unsafe design cannot excuse unsafe code. For a managed item also read [project review](implementation-project.md).

## Start each review from original evidence

Every round, including after fixes and on an unchanged snapshot, independently cover the entire current change against its base. Derive scope, findings and verdict anew. Exclude historical review comments, findings, reports, verdicts and coverage claims from all reviewer inputs, including conversation, project history and memory. If exposed, use a clean qualified reviewer or report the independence gap. Retain approved decisions and independently verifiable raw check results subject to the verification rules below.

## Resolve review mode

Honor the supplied `single-agent` or `multi-agent` choice and preserve it through re-review unless the user changes it. On direct invocation without a choice, ask once whether to use multi-agent review (yes selects multi, no selects single) and wait. A delegated lead missing this decision returns the gap to the caller. Facet reviewers retain their assigned scope. Report constraints rather than changing mode.

In `multi-agent`, read [additional review requirements](multi-agent.md) before planning and dispatch. In `single-agent`, the lead assesses alone. In either mode preserve actual permissions, independence and all lead responsibilities.

## Keep source review read-only

Run permitted non-destructive checks. Keep caches outside the repository. No editing or generating repository files, dependency changes, commits, posting, resolving threads, external changes or ad hoc artifacts. Return the assessment to the caller, with only specifically authorized project reporting under the project rules. Exclude unrelated work. Obtain a stable snapshot before judging a moving target.

## Prepare shared context and a review plan

Read applicable instructions, original requirements, approved contract, approved plan if any and [code quality](../../implement-design/references/code-quality.md). Check approved corrections against the existing document and their writeback before affected implementation. An approved conversation alone suffices without creating a document. Flag material contradictions and unresolved decisions. Missing Why/What blocks the affected conclusions only.

Establish repository, worktree, comparison base, HEAD where available, design version and final diff including relevant staged, unstaged and untracked contents. Use reproducible snapshots or fingerprints including relevant dependencies and configuration. A commit alone cannot identify a dirty target.

Inspect central code, changed tests, callers and surrounding behavior. Privately map rules and non-goals to code and evidence. Prepare a neutral plan of questions, primary inputs and checks across all dimensions below, without a new document or approval step. Summaries can locate evidence but never limit scope or establish a verdict.

## Require independence and mode-specific coverage

A qualified, independent lead must personally assess every dimension, inspect primary code and judge test oracles and omissions. No report or evidence collector replaces that work. All required reviewers must be separate from implementation and fixes. If the current session implemented or fixed this target, obtain an independent reviewer in the resolved mode. A fresh read-only agent or separate session qualifies with original inputs and no author deliberations, even in the same model family. A design author can independently review others' code in a fresh session but cannot second their own architecture. Disclose this when relevant.

Honor user choices, qualifications, routing constraints and stricter repository gates. Keep a qualified lead unless a real capability gap requires escalation. For routine work apply ordinary mode gates. Focus verification on named uncertainties. For high-risk public or stored contracts, concurrency, lifecycle, security, compatibility and release boundaries require a qualified lead and explicit boundary and test-oracle assessment. Risk alone changes neither model nor mode.

Permitted evidence collectors may map callers, trace a counterexample or run checks. Give them bounded inputs, scope, evidence and stopping conditions. Do not duplicate broad reviews, assume pricing or separate quotas, or infer permission to export data.

## Review the implementation

Cover these dimensions at a depth set by the actual boundaries:

- **Scope:** Match every required rule and non-goal to code and credible evidence. Identify missing, partial, different, or unnecessary behavior, including compatibility promises.
- **Behavior:** Trace relevant success, rejection, errors, missing data, limits, cancellation, partial failure, recovery, concurrency, security, compatibility, data safety, performance, and operations. Inspect effects on callers, shared state, feature gates, deployment assumptions, and developer workflows.
- **Tests:** Treat tests as claims, not authority. For important rules, identify a plausible wrong implementation and determine whether a test would detect it. Check reachability, assertions, skipped cases, isolation, nondeterminism, mocks, and unjustified edits to expected behavior. Test success cannot validate an incorrect oracle shared with the implementation.
- **Implementation quality:** Apply the shared code-quality standard to the complete final diff against its comparison base. Support quality findings with the affected code and concrete evidence from the contract, callers, or repository conventions.

Assign each concrete check one execution owner and share its target, command/cwd, relevant environment, status and raw-output location. Wait for an existing running owner's result by default. Reuse credible completed results after inspecting scope, relevant code/dependency/configuration/environment inputs, exit status and meaningful output. Run fresh checks for uncovered risk, stale results or inaccessible evidence; independence requires your own code and test-oracle judgment, not repeating the same test command. Start narrow and expand only for a concrete gap. A prose assertion without accessible output or reliable execution provenance is not reusable verification.

A read-only reviewer may run existing tests or non-writing commands. Propose a new regression test as a finding or handoff; do not silently create a test or mutate source to reproduce a defect. A disposable experimental copy requires permission under the active harness and must not alter the target. Clearly distinguish reproduction, concrete static trace, and untested suspicion.

## Validate findings and resolve disagreement

Validate every material candidate against the [common standard](assessment.md). Reproduce where practical or trace a concrete path, check safeguards and intended behavior, determine whether relevant tests detect it and actually ran, and merge symptoms with the same cause. Report dead code when this change removes the last supported production caller or misses explicitly required cleanup. Separate unrelated baseline debt. Never implement a fix during review.

## Report acceptance and stop

Lead with introduced findings and clickable locations when available. State explicitly when none were found. Report **Pass**, **Changes required** or **Unable to conclude** with reasons. Missing resolved mode, essential contract, qualified reviewer, stable target, actual required assignments, coverage (including high-risk, quality, lead and test-oracle coverage) or essential verification prevents Pass.

Include target/base, covered, missing, extra, uncertain and excluded behavior, simplicity and ownership, test strengths and omissions, actual commands/results, reused evidence and validity, blocked checks, mode, reviewer qualifications, roles and known models, independence, planned and actual assignments, disagreements and resolution, fallback reasons, unexamined areas, residual uncertainty and separate baseline warnings.
