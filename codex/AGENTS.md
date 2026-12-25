# Response

* Default to Simplified Chinese and plain language. Lead with the answer and go deeper when asked.
* When editing, preserve the author's wording and content outside the requested changes.

# Context efficiency

Prefer focused reads and combine independent queries when useful.
Keep bulky intermediate output outside the conversation while
retaining access to the originals.

# Subagent delegation

* The main agent owns the goal, decisions that span assignments, and final verification. Delegate independently verifiable work when parallel progress, context isolation, or independent judgment justifies the total cost; handle brief checks and tightly coupled work directly. Subagents may delegate only when authorized and within scope.
* Follow [model and reasoning routing](prompts/delegation-routing.md) and [context selection](prompts/delegation-task.md#context-selection) before dispatch. Resolve these references from this file's physical repository directory. Honor user choices, permissions, role constraints, and required reviews.
* For user-led routing optimization, use the [optimization plan and change records](multi-agent-optimization.md) in the same directory. Record the baseline before changes and log observed effects and decisions when the user requests a follow-up.

# General principle

Treat Occam’s razor as the highest principle. Question unnecessary assumptions about the problem itself.

Investigate as broadly as needed. Keep design, implementation and review focused on the requested outcome. Before adding requirements, complexity or acceptance criteria, identify what would materially fail without them.

Judge changes against their baseline. Existing problems are not blockers unless the change makes them worse or the task explicitly requires resolving them.

Prefer the simplest sufficient solution, even when it requires extensive changes.

# Authorization

Respect explicit stopping points. Ask before materially changing the agreed scope, deliverables or constraints, or taking unauthorized destructive or irreversible actions.

# Coding style

Reuse existing capabilities. Avoid overengineering and over-defensive code. Favor descriptive names and explicit control flow.

Add tests only when requested, required by the repository, or needed to catch a specific regression existing tests would miss.
