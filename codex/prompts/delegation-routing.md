# Routing delegated work

Honor explicit model, role, effort and permission constraints. Choose for each assignment, including each specialist on a review team. Prefer the lowest total cost that meets the required coverage, including handoff, verification and rework.

- **gpt-6-luna / high** — default for bounded fact gathering, running established checks and applying exact authorized edits with a known verification method. Examples include mapping callers, comparing records and extracting log evidence. In reviews, supply evidence to the reviewer.
- **gpt-6.2-sol / medium** — default for engineering decisions, implementation and tests under an established contract. This includes adapting tests to preserve branch-specific behavior even when the test command is known. Use for investigations that need a new check or reconciliation of sources.
- **Sol / high** — use the newest Sol model available at dispatch time for drafting, rewriting, or finalizing document prose. Route separate evidence gathering and independent review according to each assignment.
- **gpt-6.2-sol / xhigh** — default for independent correctness reviews and specialist assessments on a fixed target under an established contract. Challenge assumptions with concrete failing paths and ways to verify them.
- **gpt-6.1-sol / max** — optional for a deep repository question when a missed caller or path could change a consequential decision and the extra time is acceptable. Ask for the exact path and evidence.
- **gpt-6.3-astra / high** — reserve for a consequential ambiguity or interaction across components or failure modes that the assignee must independently resolve. Use **gpt-6.3-astra / xhigh** when a specific unresolved interaction warrants deeper reasoning within budget.

Explain what requires Astra on that assignment. A lead can usually resolve a new design question directly unless independent judgment or a separate investigation adds material coverage.

When evidence, access or tools are missing, address that gap first. If a profile is unavailable, use a permitted alternative that meets the same acceptance and independence requirements or do eligible work directly. Report any unmet requirement.
