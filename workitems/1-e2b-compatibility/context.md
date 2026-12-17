# 恢复与未决事项

- v7 的独立设计和实现评审、本轮人工验收与合并交付见 [metadata.yaml](metadata.yaml)。处理 PR 前核查实际 head、CI、评论、线程与合并状态，最后一次项目记录核对见[核验记录](records/source-evidence.md)。目前没有本轮部署、多副本运行或 E2E 证据。
- 既有 Pause 源码曾允许 `memory:true`，与已批准设计要求任何显式 memory 均返回 400 存在差异。后续批准来源待核对，11 月反馈处理与用户确认未覆盖 Pause。
- 按 [metadata.yaml](metadata.yaml) 的 `cleanup` 从 OKAWorkspace 根目录恢复隔离工作树。以 `git -C agents fetch` 获取记录的 URL 和 ref，再用 `git -C agents worktree add --detach` 将记录的 commit 检出到 `projects/e2b-compatibility/` 下指定工作树路径。优先核对本机保留的两个 ref 与精确 commit，远端分支可能前移。
- 原工作树内 Git 忽略的 `.qoder/repowiki/`、`.vscode/`、`bin/` 与 `tags` 保存在 OKAWorkspace 的 `local-storage/pr-worktree-cleanup-261120/1-e2b-compatibility/`，目录结构已保留。核验日志的本机位置见[核验记录](records/source-evidence.md)。
