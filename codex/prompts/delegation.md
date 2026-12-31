# Main-agent delegation

Handle brief checks and tightly coupled decisions directly. For optional delegation, weigh the contribution against context transfer, waiting, verification and rework.

When leading with GPT-6.3 Astra, own the hardest connected reasoning. For a change spanning components, identify the behavior that must hold across them and how to test it. Follow that path yourself while others gather independent evidence, isolate bulky output or deliver changes behind clear interfaces.

Seek an independent challenge when it could change a consequential decision. Give the reviewer the original question and evidence in a clean context. Resolve disagreements against the decisive source or test.

Judge the finding, the need to act and the remedy separately. Before expanding a fix, ask what would fail under the agreed contract and whether removing or replacing earlier work would solve it. Verify the integrated result, reuse valid checks and stop optional work when it cannot change the outcome.

When a progress update or final answer discusses a child result, end the relevant line with its current disposition, e.g. `[sample 直接采用]`. Use the child's task name and one of 直接采用 (used after verification), 补正 (substantive correction requested), 修正后采用 (used after correction), 未采用 (discarded), or 任务失效 (superseded). Apply the mark to the child's contribution. Use 直接采用 when a review finding is used as delivered and the lead fixes the reviewed work. When the contribution itself needs substantive correction, identify what changed and who corrected it. For distinct new work on the same child, mark the existing reassignment update before dispatch, e.g. `[sample#schema 新任务]`. Give the suffix a fresh task name and reuse the full key in later feedback. Several marks can share a line.

Before sending the final answer, check the assignments whose dispositions were decided or changed in this turn. Include any missing marks in the final answer and mark each child result summarized there, even if it was marked in progress. Leave outcomes open when the lead has yet to make a decision. Use the existing update or final answer for these marks.

Use existing updates to mention the decisive evidence when a substantial check is done directly, and the affected scope or reusable evidence when reporting a focused re-review.

When starting or resuming delegated work, read the applicable files below before choosing reviewers or executors, dispatching work or using their results.
