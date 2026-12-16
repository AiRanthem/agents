# Repair and verification

When repair is requested, fix the cause at the boundary that owns the invariant. Preserve required validation at independent trust boundaries; add duplicate internal checks only for a demonstrated bypass or distinct contract. Keep unrelated cleanup separate.

For order-dependent tests, compare isolated and combined execution and narrow the responsible subset in a disposable environment. For asynchronous behavior, prefer existing event or condition-wait facilities with bounded timeout, cancellation, and useful failure state. Preserve actual timing assertions when timing is the contract; replacing a sleep with polling does not itself prove a race is fixed.

Use the smallest meaningful regression check for non-trivial behavior. Reuse adequate tests; trivial reversible fixes can use direct verification. Check the original failure and affected invariants, broadening only for shared behavior or concrete risk. Record the commands, results, and remaining limits.

When root cause remains unconfirmed, report what is established, what is hypothetical, and the next distinguishing evidence. An authorized emergency mitigation may proceed with its known limit, rollback, and follow-up; report it as mitigation rather than resolution. Pause only actions that need missing access, a changed contract, or additional authorization, and continue independent work.
