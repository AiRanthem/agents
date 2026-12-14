# Routing delegated work

Honor explicit model, role, effort and permission constraints. Choose an available profile for the whole assignment. Spend extra reasoning where a missed issue changes the result. For equivalent coverage, prefer the lower total cost including handoff, verification and rework.

- **gpt-6-luna / high** — gather bounded facts, run established checks or make routine authorized changes with a known verification method. In reviews, supply evidence to the reviewer.
- **gpt-6.2-sol / medium** — own a self-contained engineering decision, implementation and tests under an established contract. Use for independent investigation that needs a new check or reconciliation of sources.
- **gpt-6.2-sol / xhigh** — challenge a specific assumption or independently review correctness on a fixed target under an established contract. Look for a concrete failing path and how to verify it.
- **gpt-6.1-sol / max** — optional for a deep repository question when a missed caller or path could change a consequential decision and the extra time is acceptable. Ask for the exact path and evidence.
- **gpt-6.3-astra / high** — independently judge consequential behavior spanning components, ambiguous contracts or interacting failure modes. Use **gpt-6.3-astra / xhigh** when a specific unresolved interaction warrants deeper reasoning within budget.

An Astra lead can often settle a newly exposed design question directly. Bring in another Astra when independent judgment or a separate difficult investigation adds material coverage. A Sol lead can call on Astra for a difficult cross-component question. Neither lead needs a second complete solution by default.

When evidence, access or tools are missing, address that gap first. If a profile is unavailable, use a permitted alternative that meets the same acceptance and independence requirements or do eligible work directly. Report any unmet requirement.
