# Additional implementation reviewers

Apply [original context preparation](../../../references/delegation-context.md). Include the implementation review workflow and resolved mode in every assignment. Keep other reviewers' hypotheses and judgments out of each initial assessment.

The main agent assigns at least two read-only specialists directly. When independent, it leads the review itself. When [recusal is required](implementation.md#require-independence-and-mode-specific-coverage), it assigns an independent lead alongside the specialists. All delegates report directly to the main agent without further delegation.

The reviewer responsible for the verdict personally covers the entire [required scope](implementation.md#start-each-review-from-original-evidence). Cover every relevant dimension of that scope across specialist assignments. Combine related aspects where practical. Give implementation quality an explicit owner. Each named high-risk boundary needs a qualified targeted perspective distinct from general quality coverage. Add a specialist when the existing assignments cannot supply it. These targeted assignments supplement the full review and must actually run.

Give each reviewer the current contract, stable target/base and diff, applicable conventions, original inputs or eligible shared context, assigned aspects, evidence requirements and stopping conditions. Ensure reviewers assigned implementation quality have read the shared code-quality standard before assessment. Ask for each reviewer's own supported findings, covered rules, test-oracle assessment, actual checks and remaining gaps. If a required reviewer cannot run, complete useful permitted checks and report the missing execution as Unable to conclude.

The reviewer responsible for the verdict forms independent conclusions across all dimensions before considering specialist reports. When that reviewer is a delegate, the main agent relays the reports after the independent assessment. The reviewer validates findings against original code and test oracles, resolves disagreements on evidence and confirms full and specialist coverage. Reuse valid checks.

A facet reviewer performs the assigned read-only assessment on original evidence, reports the requested evidence and gaps, and stops. Return conflicting or missing inputs to the caller.
