# Handoff and task lifecycle

Return one compact, self-contained handoff the recipient can use without reading progress updates. Include the identities of the inputs and outputs, key findings with original locations, check status and output locations, unresolved gaps and the next action. Keep large logs, source extracts and intermediate state in accessible disposable artifacts outside formal source documentation.

Consolidate settled updates to the same executor, communicate material changes promptly and request interim updates only for a decision or blocker. Use a new turn to resume a completed agent.

Close completed threads when supported, preserving results first. At capacity, reclaim completed threads or reuse a suitable executor within its scope and role; otherwise continue useful work or wait for relevant running work. Report a blocked required gate when eligible direct work is exhausted. Do not retry spawning without changed capacity. Use event-driven waiting within progress-update requirements; a timeout alone creates no new task or polling need.

Briefly report dispatched or reassigned tasks. Include the selected model and reasoning effort, why they suit the assignment, and whether parallel work, isolated evidence, or independent review justifies delegation. Name the applicable reason and the lead's parallel work when relevant. Identify settings as inherited or defaulted when their values are unavailable. Do not inspect subagent runtime settings or claim capabilities that did not run.
