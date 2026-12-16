# Project decomposition

## Child work items

Create children when decomposition is authorized for outcomes that need separate scheduling, ownership or acceptance. The complete parent design must have passed independent review with any required user decisions resolved. Keep shared guarantees and failure boundaries in that design. Resolve consequential gaps with the design owner before creating children that depend on them.

Give each child a stable ID, a usable outcome, its inherited design and acceptance scenarios, and its actual prerequisites. Keep behavior that must ship together in one child and assign one source repository per development child. Record hierarchy and dependencies under the [schema](schema.md). Give any remaining integration work its own child. Mark the parent as an aggregate once the children cover its original acceptance criteria. The parent retains whole-system acceptance and its [source and recovery records](resource-lifecycle.md).

Publish the parent and child documents and metadata together. Report their IDs, titles, outcomes, dependencies, design paths and publication status. Each child's inherited contract proceeds to its own [design review](../../independent-review/SKILL.md) within the authorized scope.
