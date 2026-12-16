# Correct the production design

When evidence invalidates the approach, trace the failure or unnecessary cost to its cause. Replace the mechanism directly if the contract and the user's explicit decisions still hold. For a material change in the design use [explore-design](../../explore-design/SKILL.md) to revise it. If meeting the goal requires changing the contract, show the consequences and recommendation to the user. Pause only dependent work until they decide.

Reassess the implementation, plan and review evidence against the revised design. Preserve valid work. Verify internal corrections directly. For substantive design revisions, obtain independent review of the affected scope before dependent edits.

- In execution, synchronize any existing design in its language and mark substantive revisions `review-pending`. For managed work follow [project rules](project-workflow.md). Keep implementation tasks and history out of the design.
- In read-only planning, leave all files unchanged. Carry forward the correction and any required synchronization for execution.
- For a conversation-only design, state the revised design in conversation.
