# Project record layout

Keep one current home for each fact. Use these paths by default. Respect custom locations and existing JSON equivalents. Read legacy state when present and use [project upgrade](../../manage-project/references/upgrade.md) for structural changes.

| Path | Content |
| --- | --- |
| `.project/project.yaml` | Project identity, Git destination, repositories, workspace association and optional backend. |
| `.project/main-workspace.json`, `.project/repositories.yaml` | Separate local bindings when used. |
| Root and item `AGENTS.md`, `.project/business-instructions.md`, `.project/main-workspace.md` | Applicable instructions, constraints and routes to originals. |
| `.project/context.md` | Durable background and cross-item constraints, including reserved IDs. Derive progress from items on demand. |
| `workitems/<id>/metadata.yaml` | The item's single current status record. |
| `workitems/<id>/requirement.md` | Goal, scope, acceptance criteria and delivery obligations. |
| `workitems/<id>/spec.md` | Current design, rationale and tradeoffs when designed. |
| `workitems/<id>/decision.md` | Only consequential user choices still in force, their reasons when known and their sources. Replace superseded choices. |
| `workitems/<id>/context.md` | Only open questions, blockers, handoff and recovery details needed to resume. |
| `workitems/<id>/records/` | Original review, acceptance, delivery and cleanup evidence with actual authors, targets and outcomes. |
| `.project/sync/<id>.yaml` | External identity, actual synchronization outcome and uncertainty when applicable. |
| `evidence/<id>.md` and optional matching YAML | Reusable knowledge and sources. |

Create optional documents only when they carry useful information. Remove stale entries as decisions change or blockers clear. Keep summaries short and link to details once. Git keeps previous versions. Avoid activity diaries, duplicate status tables and empty placeholders.

Use design versions, Git revisions and links to original evidence to identify work. Do not compute or refresh content hashes for project records, even when older metadata contains them.

## Identity and relationships

New IDs use `<code>-<phrase>`, such as `123-quota-lock`. Each code character identifies a hierarchy level. Siblings use `1`–`9`, then `A`–`Z`. Phrases use lowercase ASCII words separated by hyphens.

A sibling code is free when no current item or descendant occupies it and the project has no explicit reservation for it. Prefer the first free code in the sibling sequence, including gaps left by removed items. Archived and cancelled records still occupy their codes while present. Give each new item a distinct full ID, even when reusing a code. Preserve the full IDs and references of existing items during maintenance. Use the original full ID and Git revision to cite a removed item.

Hierarchy and `split_from` describe decomposition. `depends_on` lists prerequisite items; `fixes` links a new defect item to the original delivered item. Cancellation does not establish delivery. Use full stable IDs without self references or dependency cycles.

known-limit: this convention permits 35 siblings per level. A project needing more should adopt an explicit encoding extension while preserving existing references.

## Progress and evidence fields

Start with `id`, `title` and `status`. Add relationships, repository, archive state, nonstandard paths or other business fields only when informative. Omit defaults, empty collections, routine bookkeeping and inferred next steps. Status grants no authority.

Keep design version, actual approval and independent review outcome distinct. A simple approval updates only metadata, with its source tied to the approved version. A skipped review is never a pass. Example:

```yaml
id: 123-quota-lock
title: Quota lock
status: ready
design:
  version: 3
  approved: true
  approval_source: 'User approved v3 on 2026-12-07'
  review: pass
```

Record substantive authorship once, in the design, item metadata or its supporting evidence. Keep the exact reviewed target and findings with their [evidence](evidence.md). On revision, reassess applicability before carrying any decision or result forward. Keep prior results with their reports. Preserve inherited contracts for child items.

Add `development` when work exists, with the actual repository when needed, branch, worktree, baseline and applicable design version. Track relevant review, acceptance, delivery and cleanup outcomes separately as they occur. Preserve distinct source push, merge, release, deployment and end-to-end results. Keep exact recovery locations for unpublished work. Verify changing external status when needed instead of copying it into multiple summaries.
