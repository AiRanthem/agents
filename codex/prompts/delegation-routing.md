# Routing delegated work

Choose an available profile for the whole assignment within the current role, permissions and budget. Weigh elapsed time and cost per accepted result, including context transfer, final checks, and rework.

- **gpt-6-luna / high** — use for independent fact-finding, established checks, and routine authorized changes when the question or expected behavior and the method of checking it are clear at dispatch. Verify the result from source, command output, tests, or a diff.
- **gpt-6-luna / max** — optionally trace a deep but bounded call chain when each finding can be checked against source and the extra latency is acceptable. In code review, both Luna profiles supply evidence for the reviewer.
- **gpt-6.2-sol / medium** — use when the executor must select an implementation approach, design a check that distinguishes correct behavior from a plausible failure, reconcile conflicting evidence, or coordinate behavior across callers. Also use for an independent reading of a short explanation against established sources. Keep investigation, implementation, and verification with one owner when they depend on the same engineering decision. A Sol lead can delegate writing to Sol when write scopes are disjoint and the lead has useful parallel work.
- **gpt-6.2-sol / xhigh** — use for independent correctness review of a fixed target and a bounded question under an established contract, or for resolving competing explanations when a wrong choice would cause significant rework.
- **gpt-6.2-astra / high** — use for authorized independent judgment when the review risk or breadth warrants stronger reasoning, such as a consequential design or behavior change that affects several components. Use **gpt-6.2-astra / xhigh** when interacting correctness, compatibility, or security constraints justify deeper review.

For a consequential repository question with a specific suspected omission, **gpt-6.1-sol / max** is an optional second reading when available. Give the comparison a concrete question and resolve disagreements against original evidence.
