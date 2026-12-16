# 工作项 9 · v4 第三次独立实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_4`）以 single-agent 模式在干净上下文审查，结论为 **需要修改**。评审者没有实现或修复代码，也没有派生评审者。主代理登记原结论及下列处理。

## 对象与覆盖

项目基线 `1c48e00`，需求和用户批准的 v4 设计指纹分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`9b79abe31243f5c3b2fd50eac1e63a3c2d7637bbccc7a25052bfe1a6bf1a8218`。源码目录为 `worktrees/9-e2b-create-idempotency`，比较基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存为空，45 个已修改、13 个新文件，首尾内容指纹均为 `d2096e1b735974f2a1b6744ea1e1bbec37554ce9cacf7cd83c81f6688a42429b`。

核对全量差异、四个 HTTP 入口、团队和调用方隔离、参数摘要、Lease 占用和自然到期、冷热 Claim、Clone、运行时及 CSI 后处理、网络策略、可见性、JWT、配额回收、筛选、升级及[上游接口](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L5079-L5172)。批准的响应重建、安全失败后保留占用及筛选时含无 key 在内的 400 按 v4 评估。

## 原发现与主代理处置

1. **高 · 部署前置条件，部分采纳。** 审查者渲染 Kustomize 清单后认为缺少 Lease 专用命名空间和其中的删除授权应阻止本次源码交付。缺失会影响带 key 的请求及自然回收，已补充 E2E 启动前的准备说明。源码仓库 `config/AGENTS.md` 明确要求代码审查跳过该目录，清单只用于仓库 E2E 编排，不代表生产部署，明确纳入部署工作才修改。该项越出评审范围，不据此调整编排或扩大 RBAC。源码 proposal 已提供专用命名空间和最小 Role、RoleBinding 示例。
2. **高 · 等待就绪时越过 75 秒错误返回 422，采纳。** `pkg/sandbox-manager/delivery.go` 跳过全部 pending，遗漏超时前有明确启动、就绪或原地更新等待证据的实例。已优先查已交付结果，未发现完成实例时再检查尚未过期、没有删除证据的就绪等待。仅有 pending 标记、已 Ready 的未完成实例和确定的启动失败不能单独证明仍在等待。
3. **中 · 对端收到同 UID 删除通知却仍能重放，采纳。** `pkg/sandboxroute/store.go` 按资源版本拒绝旧通知。如果删除从版本 10 发起，另一副本已见版本 11，收到前一版本的删除通知仍可能返回 201。已让 `pkg/proxy` 在同一入口短时保存本机和对端已确认删除的命名空间、名称与 UID，供重试查询。现有路由版本排序、删除水位和同名新 UID 保持独立。尚未收到通知或 informer 事件的副本仍有传播窗口。
4. **低 · 单次 Clone 导出入口，保留兼容。** 当前仓库内仅测试直接调用原 `sandboxcr.CloneSandbox`，无法据此排除仓库外调用。保留既有函数签名，注明仅适用于未筛选缓存。受管流程均走实例方法，应用实际筛选配置。

## 验证与限制

审查者运行 `git diff --check`、`kustomize build config/sandbox-manager`、`go test -p 1 -count=1 -run '^Test(BuildCacheConfig|AddIndexesToCache|RetryWriteRejectsReplacementAfterConflict|StoreSuperseded)$' ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandboxroute`，均退出 0。清单检查的范围偏差见第一项。复用同快照 4 包测试（35605，5a108f）、3 包定向 race（94423，0f9326）、全量 build 及 vet，lint 报 10 条基线告警。未部署或运行 E2E。

第 2、3 项为静态分析。主代理补测 `TestRecoverCreateReadinessAfterUnknownWindow` 和 `TestRefreshDeletionForNewerObservationOfSameUID`，修正前启动、准备、原地更新三种等待以及收到较旧版本删除通知的断言均失败（99821，072c20）。后续快照的验证见[上下文](../context.md)。
