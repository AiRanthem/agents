# Implementable criteria

Use these criteria for design self-checks and independent review. Apply [attribution, severity and verdict rules](assessment.md). A self-check cannot establish an independent pass.

If implemented as proposed under the applicable contracts, would this solve the user's problem? Trace representative use and consequential failures through real callers and dependencies. Check feasibility against the task's integration baseline. Preserve established guarantees unless the change explicitly supersedes them. A contradictory instruction can break compatibility even when silence would have preserved it.

## Minimum sufficient design

Compare the proposal with the most direct way to deliver the same outcome. Weigh reuse against replacement by the actual work to build, migrate, verify and maintain each option, including costs passed to callers and operators. If even the direct path looks disproportionate, revisit the assumption or decision driving that cost.

Imagine removing each material addition. What current need would go unmet, what responsibility would become harder to manage, or what credible failure would escape?

- **Overengineering.** Prefer clear ownership and direct flows. Omit layers, state and extension points justified only by hypothetical future uses.
- **Over-defensive design.** Identify what can still fail after existing guarantees and how the extra check, retry or fallback changes the outcome. Preserve protection required for independent failures, distinct trust boundaries, compatibility, security and data integrity.

For avoidable complexity, show what can be removed, the cost it creates and how the simpler path preserves the guarantees. Report material findings and gaps without a checklist or extra spec sections.

## Mechanical corrections and authorship

A mechanical correction has one remedy established by the contract or primary evidence and changes no decision, behavior, interface, guarantee or acceptance criterion. It preserves approval and independence and never blocks review. With permission, a reviewer may correct it, record the exact diff and determining evidence, confirm the contract is unchanged and assess the final candidate in the same round. Otherwise report it only.

Anyone who made a substantive design decision or revision in any version cannot independently pass that design. Return substantive blockers to the design owner for correction and independently review the affected result.

## Reuse independent coverage

In every round, independently judge the current design as a whole within the requested scope. Start from the original goal and current evidence. Actively look for counterexamples across the end-to-end flow, including unchanged and previously cleared parts. Prior coverage can save repeated checks without limiting what the reviewer may challenge.

Finish independent checks even after finding a blocker. Consolidate issues with the same cause and identify independently cleared portions and remaining gaps, even when the overall design fails. Silence about an area establishes no coverage.

On reassessment, prefer the original reviewer while independent. Compare the candidates and check whether requirements, interfaces, guarantees, acceptance criteria, source or prerequisite behavior changed. Reuse detailed checks only for portions an independent reviewer explicitly cleared and only while the evidence and assumptions still hold. The overall review need not have passed. Verify each outstanding blocker against its failure scenario. Focus fresh verification on changes, affected interactions, new risks and missing or invalidated coverage. Repeat all checks when requested or when the impact cannot be bounded.

To reopen a settled point, identify what invalidates the earlier conclusion. A changed premise or a concrete missed counterexample qualifies. A new reviewer, different wording or a preference for more detail alone does not. Equivalent wording and contract-preserving implementation fixes alone need no new design review.

Identify the prior review and target, current candidate, evidence for retained coverage and remaining gaps. Preserve superseding failures. An applicability check cannot establish a new independent pass. For managed work the authorized project operator records this in existing review or context records.

## Severity and acceptance impact

Before assigning [severity](assessment.md#severity-and-verdict), establish whether a design decision must change. For each proposed blocker, show the affected requirement or goal, the decision, contradiction or essential omission, and the material consequence. State what outcome would resolve it. If the concern is an omission, check whether the inherited contract already determines the answer.

- **Design changes required** when a demonstrated blocker requires a different requirement, scope or design decision, including a missing guarantee that must be settled before implementation. Identify which level owns the correction. Resolve user-owned changes with the user before dependent work.
- **Unable to conclude** when no blocker is established but essential evidence, coverage or a user decision is unavailable. Seek the smallest decisive check first. Report what is missing and which conclusion depends on it. Missing evidence alone does not call for rewriting the design.
- **Independent review passed** when coverage is sufficient, applicable gates are met and no blocker remains. Implementation risks already constrained by the contract, baseline warnings and optional improvements may accompany a pass. Do not require an edit or another review to clear them.

## Verdict and official status

Bind the verdict to the exact requirements, design and source or dependency baseline. Report the effect of findings and gaps on readiness. Record `implementable` only after an independent pass, resolution of user-owned decisions, evidence of any required approval and verified authorized writeback. Follow [execution modes](design-status.md) or [project mode](design-project.md).

This status establishes design readiness only. Keep implementation authorization, actual prerequisite delivery, independent code review, human acceptance and delivery separate.
