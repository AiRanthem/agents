# Design review

Read the original request and relevant entry points before the proposal's rationale. Separate the user's goal from the requirements and decisions chosen to achieve it. Apply the [implementable criteria](implementable-gate.md) to the proposed change together with the contracts it inherits. Identify the requested scope, approval state, language, candidate and integration baseline. A conversational contract can be assessed without a file or formal status.

Challenge even an approved requirement or decision when evidence undermines its premise. Show the counterexample or avoidable cost, trace it to the choice and recommend the smallest effective correction. A design that demonstrably defeats the agreed goal requires changes even if it follows the decision exactly. Respect informed tradeoffs unless new evidence invalidates them. The user decides whether to change the contract.

- For a managed item, follow [project review](design-project.md), including registration and delegated report limits.
- For standalone work, follow [execution modes and status](design-status.md).

Use a clean reviewer independent of all substantive authors. If already independent, assess directly. Apply the [coverage rules](implementable-gate.md#reuse-independent-coverage) on reassessment.

## Scope

Default to read-only. Outside read-only planning, only the selected mode's authorized report, status and [mechanical corrections](implementable-gate.md#mechanical-corrections-and-authorship) are allowed. Use permitted non-destructive checks with disposable caches outside the repository. Do not edit code, instructions, tasks, plans or external systems.

For a decomposition, assess the complete parent contract, child outcomes, interactions, dependency graph and combined acceptance. For one child, check its obligations and affected interactions against the parent. A parent pass cannot pass a child. A child may rely on inherited guarantees without repeating them. Changes to parent guarantees need assessment at the parent level.

## Decision

Use the [design verdict rules](implementable-gate.md#severity-and-acceptance-impact). Return the verdict, scope, evidence and uncertainty to the task owner. Review alone ends here.
