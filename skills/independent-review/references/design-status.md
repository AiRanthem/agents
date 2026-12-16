# Execution modes and document status

In read-only planning, return the assessment in conversation. No role writes files or status. A pass without a document or permission to write it is **Review passed without document status**. It can support later authorized writeback only while the reviewed contract and assumptions remain valid.

After an independent pass with [authorized writeback](implementable-gate.md#verdict-and-official-status), set `design_status: implementable` in the reviewed document's YAML frontmatter. Preserve unrelated metadata and the body except for permitted mechanical corrections. Verify the result before reporting **Implementable**.

Substantive revisions or a failed review invalidate prior status. Restore `review-pending` when permitted, otherwise report the stale status. Leave substantive corrections to the design owner.
