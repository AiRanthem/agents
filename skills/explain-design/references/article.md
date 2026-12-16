# Content and writing criteria

Build a causal account from the problem. Explain what the system does for users, the roles involved and what the state or information they exchange means. Use the source requirements to check accuracy. Include a detail only when it helps readers understand the design or judge the tradeoffs, even for mandatory implementation or security requirements.

## Select what matters

- Explain who interacts, what they exchange or decide and how that produces the promised behavior. Preserve consequential choices and their supported reasons, including relevant alternatives, costs, assumptions, security and data protection boundaries, compatibility effects and failure outcomes.
- Omit code organization, internal object ownership, helper algorithms, startup and shutdown calls, testing instructions, code tours and operational recipes, including in appendices.
- Explain interfaces and configuration through their effects, including what happens without a protection. Omit ports, endpoint paths, field names, commands, status codes and exact settings. Keep an identifier only when the identifier change itself is the subject or no plain description distinguishes the behavior.
- Retain a quantity only when its magnitude matters, such as the length of a recovery window. Otherwise explain the consequence, such as a short deadline causing a slow connection to fail. Omit irrelevant values without approximating or inventing reasons for them. Avoid inventories of retry counts, byte layouts and validation checks.
- Preserve the exact subject, trigger, scope and exceptions of consequential guarantees, including when they begin and what happens on failure.

For example, when the design explicitly requires all-or-nothing visibility because partial imports are hard to undo, explain that an import becomes visible only after every entry passes validation. If any entry is invalid, users have no partial changes to find and undo. Leave out the validation functions and error codes. A plausible reason needs evidence before it belongs in the article.

## Develop the account

Open with a few paragraphs establishing the concrete situation, problem, principal change and benefit. Then develop the mechanism, choices and limits. Let the subject determine structure and length.

- Explain local roles and concepts before relying on them. Use ordinary language and established terminology, defining specialized meanings in place. Avoid insider shorthand, invented labels, buzzwords and compressed noun chains.
- Write complete sentences with clear actors, actions, conditions and consequences. Develop one main point per paragraph with enough connected explanation for a newcomer.
- Keep reasons and tradeoffs near each decision. Show causal links and avoid repeating rules or appending a catalog of rejected options.
- Use concrete scenarios when useful without inventing incidents or promises. Use diagrams or tables only where they clarify relationships or comparisons better than prose. They need not resemble the source.
- Anchor the baseline to the time before the change. Omit task labels, progress reports, code navigation and review checklists. Mention future reconsideration only when supported by the design.
- Make the article self-contained. Optional references may support claims, but all necessary background, reasoning and limitations belong in the text.
