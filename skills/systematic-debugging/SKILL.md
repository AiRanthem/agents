---
name: systematic-debugging
description: Trace failures to their cause when explicitly invoked. Diagnosis stays read-only unless repair is requested.
---

# Systematic Debugging

Establish what failed, why the evidence supports that explanation, and whether the requested repair resolves it. Scale investigation to uncertainty and consequence; a clear local defect can need only a short trace and focused check.

## Evidence and diagnosis

Identify expected versus observed behavior, the affected version and environment, and the smallest available reproducer. Inspect errors, relevant changes, callers, and a working comparison when useful. For intermittent failures, preserve timing, ordering, and frequency; an unsuccessful reproduction does not disprove the failure.

Trace invalid data or state backward to its producer and forward through affected consumers. Across components, find the first boundary where the observed result differs from the contract. Prefer existing logs and read-only inspection. Add narrowly scoped diagnostics only within authorized repair or instrumentation work; collect allowlisted, redacted state rather than credentials, full environments, or sensitive payloads.

State the leading explanation and what observation would distinguish it from plausible alternatives. Use the smallest safe experiment that resolves that uncertainty. For diagnosis-only work, keep checks on the affected system read-only. Use an authorized disposable environment or obtain authorization for experiments that change state, including replay or integration tests with side effects. After a failed experiment, update the explanation using new evidence. If repeated attempts yield no new evidence, choose a different observation or identify the specific missing input.

## Decision

For an authorized repair or emergency mitigation, read [repair and verification](references/repair.md). For diagnosis alone report the cause, evidence, uncertainty and next distinguishing check, without modifying the target.
