# GitHub 操作与本地记录

在项目根目录运行命令。以下命令里的 `$number`、`$base_branch`、`$base`、`$head` 和 `$login` 来自已核对的 GitHub 数据。`$number` 是正整数，`$base` 和 `$head` 是完整提交 SHA。

## 身份和记录

使用 `gh api --hostname github.com user --jq .login` 取得当前账号。初审时也跳过用户已明确认领的其他账号所开的 PR。账号未知时先处理登录或确认身份。

记录位于项目 Git 已忽略的 `.project-local/review-open-source-pr/$login.json`。文件不存在时视为空，以 PR 编号字符串为键。`status` 为 `passed` 或 `needs-re-review`，`base`、`head` 和 `reviewed_at` 保存本轮核对过的版本与 UTC 时间，`evidence` 保存实际评论或已有等价讨论的 URL 列表。`passed` 记录附上本轮 `/lgtm` 的 URL。

复审时调用以下命令。用户已指定编号时追加 `$number`，脚本也查询该项，即使本地记录里已经没有它。`WORKSPACE_ROOT` 取自[主工作区绑定](../../../../.project/main-workspace.json)。

```bash
"$WORKSPACE_ROOT/.venv/bin/python" .agents/skills/review-open-source-pr/scripts/check-status.py ".project-local/review-open-source-pr/$login.json"
```

脚本批量查询 GitHub，返回按 PR 编号索引的真实状态、标题和链接。成功后用 `MERGED` 结果更新记录文件，只删本次核实合入的键。`CLOSED` 未合入项原样保留。批查失败时报告错误，有指定 PR 则单独查它。仅清除能独立确认合入的记录。

## 找到并固定版本

初审从 `gh api --hostname github.com 'repos/openkruise/agents/pulls?state=open&sort=created&direction=desc&per_page=30&page=1'` 开始，按需跟随分页直到找到候选。自己已发的实质性评审或 `/lgtm` 也视为看过。依赖 bump 指仅更新依赖、镜像依赖版本或对应锁文件的变更。混有功能改动的 PR 仍是候选。

`gh pr view "$number" -R openkruise/agents --json number,title,body,url,state,author,baseRefName,baseRefOid,headRefOid` 取得 PR 元数据。取源码使用项目内专供社区审查的裸仓库。它的工作树从 PR head 分离检出，清理时可直接移除，无须创建或发布分支。

```bash
review_repo=.project-local/review-open-source-pr/agents.git
review_tree="$PWD/worktrees/open-source-pr-$number"
git init --bare "$review_repo"
git --git-dir="$review_repo" fetch --no-tags git@github.com:openkruise/agents.git \
  "refs/pull/$number/head" "refs/heads/$base_branch"
test "$(git --git-dir="$review_repo" rev-parse FETCH_HEAD)" = "$head"
git --git-dir="$review_repo" cat-file -e "$base^{commit}"
git -c core.hooksPath=/dev/null --git-dir="$review_repo" worktree add --detach "$review_tree" "$head"
```

裸仓库首次使用时初始化。命令依次成功后再进入下一步。PR head 在拉取期间变化时重新获取元数据和源码。base 使用 PR 元数据给出的提交，即使抓取的目标分支已经前进。已有同名路径时，确认注册来源、当前审查的 head 和工作树干净后才续用，否则另选路径。`git -C "$review_tree" diff "$base...$head"` 查看 PR diff。复审比对上一轮的 head，遇到 force push 时以两次实际快照比较。旧快照取不到时说明证据缺口，并继续检查当前源码与旧线程。

首次全量拉取超时时，若已有项目源码工作树 `$source_tree` 包含 GitHub 返回的公开 `$base`，可先运行 `git --git-dir="$review_repo" fetch --no-tags "$source_tree" "$base:refs/review-cache/$base"`，再执行上面的 GitHub 拉取和版本核对。这一步只读取现有源码工作树。

## 评论和线程

读取 PR 对话、评审以及行内评论。GitHub GraphQL `pullRequest.reviewThreads` 提供 `id`、`isResolved`、`isOutdated`、`viewerCanResolve`、路径与评论作者等字段，按需分页。用实际讨论内容去重，即使已有评论落在不同的行上。复审以线程首条评论的作者确认归属，核对其 ID 与当前 PR。用 `resolveReviewThread` mutation 解决已确认修复、仍未解决且当前账号有权处理的本人线程，并回查 `isResolved`。相关字段见 [GitHub PR GraphQL 文档](https://docs.github.com/en/graphql/reference/pulls#resolvereviewthread)。

发布行内评论用 `POST repos/openkruise/agents/pulls/$number/comments`，以结构化数据提供 `body`、`commit_id`、`path`、`line` 和 `side`。新增行或上下文用 `RIGHT`，删除行用 `LEFT`，行号取对应侧的 PR diff。锚点失效时先找当前 diff 上能表达同一问题的位置。若没有可靠位置，说明哪条意见待处理。字段见 [GitHub 行内评论 API](https://docs.github.com/en/rest/pulls/comments#create-a-review-comment-for-a-pull-request)。

发布通过用 `gh pr comment "$number" -R openkruise/agents --body '/lgtm'`。重试前对照本轮版本、时间和已发布的评论。PR 已合入时结束，复审同时清除已合入的本地项。PR 关闭但未合入时报告状态并保留本地记录。已建树时继续执行清理检查。

## 续接记录

本轮涉及 GitHub 写入时，在写入前用 `.project-local/review-open-source-pr/$login-pr-$number.pending.json` 写明 PR、受审版本、用户已授权的结论及操作参数，包括评论正文和锚点或线程 ID。每次回查后记录实际 URL 或解决状态。续接先核对账号、版本与授权，并用 GitHub 回查确认哪些操作已经完成。正式评审记录写入后移除该待办文件。

## 清理

用 `git --git-dir="$review_repo" worktree list --porcelain` 核对本轮工作树和原始 head。用 `git -C "$review_tree" status --porcelain --untracked-files=all --ignored` 检查本地资产，包括忽略文件。确认工作树仍为本轮检出的干净 detached HEAD 后，用 `git --git-dir="$review_repo" worktree remove "$review_tree"`，验证路径和注册条目均已移除。裸仓库留作下次拉取的缓存。
