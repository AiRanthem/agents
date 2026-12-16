---
name: explain-design
description: Write a standalone article explaining an established design to technical experts unfamiliar with the repository. Exclude design exploration, literal translation and code walkthroughs.
---

# Explain Design

Give a busy senior technical reader enough background to assess the problem, solution and consequential choices without local knowledge or access to the source design. Use English unless the user explicitly requests another document language.

Base the explanation on confirmed decisions in documents or conversation. Use primary sources, history and code to verify facts when needed. Implementation alone cannot establish intent or rationale. Never invent motives, alternatives, guarantees or delivery status. Report discrepancies separately from the article without assuming a bug or changing the design. Leave deliberately open decisions open.

## Author

Write only the requested explanation. Preserve the source design, code and unrelated artifacts. Commits, pushes and pull requests require separate authorization. Reuse the chosen destination or an unambiguous repository convention. Ask if neither identifies the output. If a missing reason or discrepancy prevents accurate explanation of a consequential choice, ask and leave that part open pending the answer.

Apply [content and writing criteria](references/article.md) while drafting. [Check the draft](references/check.md) before assigning [independent content review](references/review.md). Delivery requires that review and resolution of material findings. If independent delegation is unavailable, report the missing review and leave completion pending.

Run only relevant documentation checks. Report path, language, actual review outcome, checks performed and any source discrepancy.

## Assigned content reviewer

Follow [independent content review](references/review.md) and return findings to the author. Do not rewrite the article or commission another review.
