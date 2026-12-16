# Design review

Read the original request and relevant entry points before the proposal's rationale. Separate the user's goal from the requirements and decisions chosen to achieve it. Assess the complete candidate against the [implementable criteria](implementable-gate.md). Include the actual approval state, language, candidate identity and comparison baseline. A conversational contract can be assessed without a file or formal status.

Challenge even an approved requirement or decision when evidence undermines its premise. Show the counterexample or avoidable cost, trace it to the choice and recommend the smallest effective correction. A design that demonstrably defeats the agreed goal requires changes even if it follows the decision exactly. Respect informed tradeoffs unless new evidence invalidates them. The user decides whether to change the contract.

- For a managed item, follow [project review](design-project.md), including registration and delegated report limits.
- For standalone work, follow [execution modes and status](design-status.md).

Use a clean reviewer independent of all substantive authors. If already independent, assess directly. Apply the [coverage rules](implementable-gate.md#reuse-independent-coverage) on reassessment.

## Scope

Default to read-only. Outside read-only planning, only the selected mode's authorized report, status and [mechanical corrections](implementable-gate.md#mechanical-corrections-and-authorship) are allowed. Use permitted non-destructive checks with disposable caches outside the repository. Do not edit code, instructions, tasks, plans or external systems.

For separate child items assess the complete parent contract, child outcomes, interactions, dependency graph and combined acceptance. A parent pass cannot pass a child. A child may pass without further design. Request supplemental design only for a blocking omission, contradiction or consequential unresolved choice. Changes to parent guarantees need assessment at the parent level.

## Decision

Report **Independent review passed**, **Design changes required** or **Unable to conclude** with evidence, coverage and uncertainty. Return the verdict to the task owner. Review alone ends here.
