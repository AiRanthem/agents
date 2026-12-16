# Implementable criteria

Use these criteria for design self-checks and independent review. Apply [attribution, severity and verdict rules](assessment.md). A self-check cannot establish an independent pass.

If implemented exactly as proposed, would this solve the user's problem? Trace representative use and consequential failures through real callers and dependencies to observable results. Look for a counterexample where following the written requirements defeats the goal or breaks a guarantee. Check feasibility against the task's integration baseline. A potential coding mistake alone is no design defect when a correct implementation is feasible.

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

First review the complete design against original requirements and repository evidence. For revisions, prefer the original reviewer while independent. Reuse only coverage supported by an actual pass that still applies. Review unresolved findings, changes and affected interactions. Expand to full review when prior coverage is missing, broadly invalidated or the impact cannot be bounded.

When requirements, interfaces, guarantees, acceptance criteria, source or dependencies change, compare the original assumptions with the current evidence, including actual prerequisite delivery. Independently review invalidated coverage. Equivalent wording and contract-preserving implementation fixes alone need no new design review. Resolve user-owned changes with the user before dependent work.

Identify the prior review and target, current candidate, evidence for retained coverage and remaining gaps. Preserve superseding failures. An applicability check cannot establish a new independent pass. For managed work the authorized project operator records this in existing review or context records.

## Severity and acceptance impact

Use [shared severity rules](assessment.md#severity-and-verdict). Settle essential behavior, public and stored contracts and safety guarantees. Honor established requirements and limitations without demanding repeated text, private implementation details or production validation. Seek focused evidence for uncertain capabilities that could change the verdict.

Consolidate blockers across the available scope. Distinguish demonstrated defects from missing evidence or decisions. Low improvements, baseline warnings and implementation reminders can remain on a pass without another edit or review round.

## Verdict and official status

Bind the verdict to the exact requirements, design and source or dependency baseline. Report the effect of findings and gaps on readiness. Record `implementable` only after an independent pass, resolution of user-owned decisions, evidence of any required approval and verified authorized writeback. Follow [execution modes](design-status.md) or [project mode](design-project.md).

This status establishes design readiness only. Keep implementation authorization, actual prerequisite delivery, independent code review, human acceptance and delivery separate.
