# Routing delegated work

Choose an available profile for the whole assignment within the current role, permissions and budget. For a long or complex assignment, include the effort needed to finish its final checks when choosing among permitted profiles. Weigh elapsed time and cost per accepted result, including context transfer, verification and rework. Handle work directly when the evidence is already in hand or the decision is tightly coupled to your own work.

- **gpt-6-luna / high** — prefer this profile for independent fact-finding, established checks and routine authorized changes when the lead can identify the question or expected behavior up front and verify the result directly from source, command output, tests or a diff. Dispatch early when the work can usefully run in parallel.
- **gpt-6-luna / max** — optionally trace a deep but bounded call chain when each finding can be checked against source and the extra latency is acceptable. In code review, both Luna profiles supply evidence for the reviewer.
- **gpt-6.2-sol / medium** — choose this profile directly when the executor must select an implementation approach, design a check that distinguishes correct behavior from a plausible failure, reconcile conflicting evidence or coordinate behavior across callers. Keep investigation, implementation and verification with one owner when they depend on the same engineering decision. A Sol lead can delegate writing to Sol when write scopes are disjoint and the lead has useful parallel work.
- **gpt-6.2-sol / xhigh** — resolve competing explanations or interacting contracts when a wrong choice would cause significant rework. Choose it up front when the assignment warrants it.
- **gpt-6.2-astra / high** — obtain an authorized independent judgment on a consequential design, correctness or security decision. Use **gpt-6.2-astra / xhigh** when several such constraints interact and the deeper review justifies the cost.

For a consequential repository question with a specific suspected omission, **gpt-6.1-sol / max** is an optional second reading when available. Give the comparison a concrete question and resolve disagreements against original evidence.
