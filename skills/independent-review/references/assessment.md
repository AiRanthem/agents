# Evidence and judgment

Use the original requirements and applicable instructions. Infer the scope and baseline only when unambiguous. Resolve factual uncertainty against primary evidence, surface consequential choices to their owner and continue independent checks. Before delegating, apply [original context preparation](../../../references/delegation-context.md) within the selected review's independence rules. Report actual qualifications and any gaps. Claim model identity or a switch only with reliable evidence.

## Attribution

Compare with the established baseline, including earlier changes from the same task in the assessment. A finding needs a new defect, added cost that serves no current need, incremental regression or unmet requirement assigned to this change. Trace the causal path even across unchanged files. Discovery during review, touching a file or exposing an existing defect with a test alone cannot establish introduction.

Report an existing issue without new impact separately as a baseline warning. Regardless of severity it neither blocks acceptance nor requires a waiver or repair. Investigate uncertain attribution when material. Uncertainty about an unrelated issue cannot block a verdict.

Try to disprove each finding against surrounding safeguards and the actual contract. Merge duplicate symptoms. Include severity, location, trigger, expected and actual outcome, impact, violated rule, baseline evidence, meaningful uncertainty and required outcome. Separate observed facts from inference. Exclude speculative risks and preferences among equally effective choices with comparable cost.

## Severity and verdict

Judge severity by the consequences of the change. For each blocker, explain what materially fails beyond a mismatch with the design. The need for approval to change a constraint does not determine severity.

- **Critical** — likely security compromise, data loss or broad outage. Blocks acceptance.
- **High** — material loss of required behavior, scope expansion, serious regression or materially misleading tests. Blocks acceptance.
- **Medium** — a defect with a concrete adverse effect on a supported use, or substantial implementation, maintenance or operational burden. Normally fix before acceptance. Exceptions require explicit user acceptance and cannot waive a governing requirement.
- **Low** — supported optional improvement. Keep these few.

A credible threat to safety, security or a specific public guarantee can justify blocking without an observed incident. Respect agreed limitations. Broader coverage outside the contract is optional. To block on complexity alone, show which real task becomes substantially harder or more error-prone and why. Local redundancy with minor impact is Low.

Resolve disagreement by testing the exact claim against distinguishing evidence. Do not vote, defer to reputation or repeat debate without new evidence. State unresolved uncertainty and its impact.

Lead with introduced findings in severity order, in the user's language. Pass requires adequate coverage, all applicable gates and no blocking problem. Low findings and baseline warnings can remain. A demonstrated blocker requires changes even when gaps also remain. Otherwise report Unable to conclude for a missing essential decision, input, stable target, independence, verification or coverage. Explain what was established and what remains unknown.
