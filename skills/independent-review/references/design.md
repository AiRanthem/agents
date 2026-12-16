# Design review

Read the original requirements and relevant entry points first. Identify observable promises, constraints and consequential failure cases before reading the proposal's rationale. Then assess the complete candidate against that evidence and the [implementable criteria](implementable-gate.md). Include the actual approval state, language, candidate identity and comparison baseline. A conversational contract can be assessed without a file or formal status.

- For a managed item, follow [project review](design-project.md), including registration and delegated report limits.
- For standalone work, follow [execution modes and status](design-status.md).

A design review request authorizes an independent reviewer. Use a clean reviewer outside the cumulative substantive authors. If already independent, no extra reviewer is required. An eligible original reviewer may reassess changes using the [coverage rules](implementable-gate.md#reuse-independent-coverage). Without an independent reviewer, report the gap.

## Scope

Default to read-only. Outside read-only planning, only the selected mode's authorized report, status and [mechanical corrections](implementable-gate.md#mechanical-corrections-and-authorship) are allowed. Use permitted non-destructive checks with disposable caches outside the repository. Do not edit code, instructions, tasks, plans or external systems.

For separate child items assess the complete parent contract, child outcomes, interactions, dependency graph and combined acceptance. A parent pass cannot pass a child. A child may pass without further design. Request supplemental design only for a blocking omission, contradiction or consequential unresolved choice. Changes to parent guarantees need assessment at the parent level.

## Decision

For a permitted mechanical correction, report the exact diff, determining evidence and unchanged contract. Assess the final corrected candidate in this round. Otherwise report the correction without writing. Route substantive blockers to a separate author via `$explore-design` and independently reassess changed and affected coverage. Preserve prior decisions unless invalidated.

Report **Independent review passed**, **Design changes required** or **Unable to conclude** with the actual gate assessment, checks, coverage and uncertainty. Distinguish design quality from user approval and official status persistence. End review before separately authorized implementation. A reviewer who later implements cannot independently accept that code.
