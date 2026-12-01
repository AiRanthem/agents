# Implementable criteria

Use this standard for explore-design's completeness reflection and review-design's independent assessment. Apply the attribution, severity and Pass principles of the [implementation review standard](../../review-implementation/references/review-standard.md) to the design being reviewed; its code-specific execution gates remain with implementation review. Pass means adequate review found no blocking problem introduced by the proposed change, including an unmet requirement assigned to it. It does not require zero findings or a defect-free design.

## Minimum sufficient design

- When even the most direct solution requires more interacting conditions, exceptions or coordination than the user outcome warrants, reopen the problem definition. Return to the user's observable need and examine assumptions about scope, ownership and constraints. Reframe around the need, then justify any remaining complexity with requirements and evidence.
- Choose the simplest coherent design that fully delivers the agreed outcome and preserves required behavior, compatibility, correctness, security and data protection. Favor clear ownership and direct flows. Judge simplicity by the total cost of changing, operating, troubleshooting and verifying the system, including work passed to callers and operators. Reuse existing mechanisms where they fit and consider replacing them when that would simplify the overall system after accounting for transition cost.
- Tie each material abstraction, interface, component, state or branch to a current requirement, confirmed constraint or credible failure with a consequential impact. Omit speculative extension points and compatibility paths for unneeded contracts. Leave room for later changes by keeping today's responsibilities clear.
- Put safeguards at the boundary that owns the guarantee. Use existing guarantees where they cover the affected paths. Omit checks, retries and fallbacks that add no protection or recovery capability. Keep safeguards required by distinct trust boundaries, independent failure modes or explicit safety requirements.

## Scope and evidence

Identify the approved requirements, current design and task's established integration baseline or existing system. An earlier revision of this same proposal is not a baseline that turns its unresolved defects into pre-existing warnings. Review the affected outcome/scope, end-to-end behavior, failure/lifecycle, safety/compatibility, feasibility/dependencies, observable acceptance and implementation cost at a depth justified by the change. These are coverage dimensions, not separate certification gates. Keep the coverage mapping private; report material findings, essential gaps and relevant evidence without requiring a per-row proof table or new spec sections.

Attribute each candidate before assigning acceptance impact:

- **Introduced or assigned to this change:** Show new faulty behavior, an incremental regression, avoidable complexity with a demonstrated cost, or an unmet explicit requirement assigned to this design. For an existing problem made worse or newly reachable, report only the added impact and causal link.
- **Pre-existing:** A baseline problem with no demonstrated new impact is a separate warning. It does not affect Pass or become a mandatory fix for this change, regardless of severity. If fixing it is an explicit requirement of this change, assess that unmet requirement instead.
- **Attribution unresolved:** State the uncertainty and investigate when it could materially affect this change. Only a concrete gap in essential assessment can prevent Pass; an unrelated unknown cannot.

For each retained finding, establish severity, location, trigger, expected versus proposed behavior, consequence, any violated requirement or repository rule, evidence of introduction, and meaningful uncertainty. For excess complexity, identify the removable mechanism, its concrete cost, and how the simpler path preserves required behavior and safeguards. Trace the relevant path and try to disprove the finding against surrounding safeguards. Merge duplicate symptoms under the supported cause. A concern about a possible bad implementation is not a design defect when the contract already defines the correct outcome and feasible internal choices remain available.

## Mechanical corrections and authorship

A mechanical correction has one remedy determined by the approved contract or primary evidence, needs no design choice, and changes no behavior, interface, guarantee or acceptance criterion. Examples include a spelling/formatting error, a broken reference with a uniquely established destination, or synchronizing an already-settled symbol. A missing design decision, an ambiguous intended behavior or a changed promise is not mechanical.

Do not classify a mechanically correctable issue as blocking. When candidate writes are authorized, the reviewer may correct it directly, record the exact diff, determining evidence and preservation of the contract, then assess the final exact candidate in the same round. Such a correction is not substantive design authorship and does not require another author, reviewer or approval round. The reviewer must still be independent of the original substantive authors; an author cannot relabel its own design as mechanical to review it. Actual user approval covering the unchanged contract and the final exact candidate identity remain required; a byte change alone does not revoke that semantic approval. Optional polishing remains optional. When no candidate write is permitted, report the supported correction without bypassing host or path permissions; read-only planning remains read-only.

Substantive design authorship means establishing or changing design decisions or consequential content beyond these mechanical corrections. Authorship accumulates across the design’s versions: authors of the original design and every substantive revision remain in the author set even after another author changes it again. None can independently pass a later version of that design. Only an evidenced mechanical correction under this rule adds no substantive author. Substantive blocking corrections go to a separate author/revision worker, followed by affected independent review.

## Reuse independent coverage

The first independent review covers the complete design against original requirements and relevant repository evidence. Later assessment reuses still-valid coverage and examines the delta, unresolved findings and affected interactions. Prefer the original reviewer while it remains available and did not substantively author or revise any version of that design; replacing a context is not an independence requirement.

Material changes to requirements, public or stored interfaces, guarantees, acceptance criteria, or key dependency assumptions require independent review of their affected scope. Resolve user-owned contract changes through actual user approval before affected work continues. Broaden to a full review only when the impact cannot be bounded or prior coverage is broadly invalidated.

Equivalent wording or document organization, unrelated context changes and implementation corrections that preserve the approved contract do not by themselves require a full design review. A changed source/dependency baseline, including actual prerequisite delivery, requires a design-applicability assessment: compare changed assumptions and interfaces with the original contract and prior coverage, then independently review only invalidated coverage. Independent code review of the formal result remains required.

Record the earlier review identity and inputs, current artifacts, inspected changes, preserved coverage, affected interactions and remaining gaps. In a managed project, the authorized project operator records this applicability assessment directly in the existing review/context records. Retain the original reviewer's verdict and actual target; an applicability assessment is not a new independent Pass. Missing genuine earlier coverage, a newer failed review or an unresolved material contract decision requires the corresponding assessment or decision. If equivalence cannot be established, independently review the affected scope. Never fabricate reviewer confirmation or treat registration by the project operator as independent review.

## Severity and acceptance impact

Apply severity to substantive introduced or assigned findings remaining after permitted mechanical correction, using the same scale as implementation review:

| Severity | Design impact | Review consequence |
| --- | --- | --- |
| Critical | Likely security compromise, data loss or broad outage. | Blocks Pass. |
| High | Missing or incorrect required behavior, unintended scope, serious regression or an infeasible essential promise. | Blocks Pass. |
| Medium | A realistic design defect or substantial maintenance or operational burden, including avoidable complexity. | Normally fix before Pass; an exception needs explicit user acceptance and must not violate a governing requirement. |
| Low | A supported non-blocking improvement. | May remain with Pass; keep these few. No spec edit or re-review is required. |

Do not report cosmetic preferences or speculative risks. Private helpers, file layout, pseudocode, test commands, rollout procedures, missing reflection paperwork and opportunities to further optimize an adequate design do not by themselves block Pass. Required public/stored contracts, safety guarantees and consequential behavior must still be settled; do not disguise those gaps as implementation details. Existing authoritative requirements can establish an outcome without repeating it in every spec section. Do not require implementation or production validation merely to approve a design; seek focused evidence for a genuinely uncertain essential capability.

A necessary user decision or essential evidence gap is not a demonstrated defect. Explain the exact missing input and why a consequential conclusion depends on it. Ordinary implementation choices and nonessential uncertainty remain compatible with Pass. Preserve approved limitations consistent with governing requirements; neither author nor reviewer may waive a required guarantee.

Consolidate established blockers after reviewing the available scope. Re-review fixes and affected assumptions, preserving valid coverage. Do not reopen settled issues without new evidence or keep adding unrelated low-value comments after blockers are resolved.

## Verdict and official status

Return **Independent review passed** when adequate coverage and required independence found no blocking introduced or assigned problem and no essential assessment gap remains. Low findings, pre-existing warnings and implementation reminders may coexist with Pass. Return **Design changes required** for a concrete blocking finding; return **Unable to conclude** for a missing essential contract, stable target, independence, decision or evidence. If a blocker is demonstrated, report it and disclose additional gaps rather than hiding it behind uncertainty.

Bind the report to the exact requirement/design identity and source/dependency baseline. Separate blocking findings, non-blocking findings, baseline warnings and essential gaps as applicable; state the acceptance impact explicitly. A nonempty findings list is not a failed review. If only non-blocking issues remain, return `pass` on the final exact candidate, recording any permitted mechanical corrections; do not turn optional polishing into `revised`, another approval request or another design-review round.

An independent quality pass is only one part of official `implementable` status. Formal design publication records prior user approval for the authorized review and status writeback. Recording that status requires evidence of reviewer independence and the exact approved design assessed, plus successful persistence through the active mode's authorized workflow. Follow [execution modes](execution-modes.md) or [project mode](project-mode.md). A report-only reviewer returns the assessment to the caller. Read-only planning never writes status.

An independent assessment must cover the current contract and relevant assumptions through retained coverage and any required incremental review. A substantive author of any version of this design cannot independently pass the candidate; permitted mechanical corrections retain independence. `Implementable` does not establish implementation authorization, prerequisite delivery, production correctness or human acceptance. Project implementation requires actual predecessor delivery; independently reviewed source, human acceptance and actual delivery remain separate facts.
