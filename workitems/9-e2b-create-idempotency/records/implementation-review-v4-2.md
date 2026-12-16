# 工作项 9 · v4 第二次独立实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_3`）以 single-agent 模式在独立上下文审查，结论为 **需要修改**。审查者未参与实现或修复，没有派生评审者。主代理根据返回的结论及复现结果登记。

## 对象和范围

项目基线 `1c48e00`，需求和用户批准的 v4 设计指纹分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`9b79abe31243f5c3b2fd50eac1e63a3c2d7637bbccc7a25052bfe1a6bf1a8218`。源码目录 `worktrees/9-e2b-create-idempotency`，比较基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。暂存为空，45 个已修改、13 个新文件，首尾内容指纹均为 `652cb614a12b9f309c9d2b1527fff3c34c40e39d906e5589c7f69f2842c97256`。

评审者核查全量差异、四个入口、鉴权与摘要、Lease 原子占用与碰撞、冷热 Claim、Clone、挂载和网络策略、标签筛选、条件完成写入、可见性、JWT、热加载、选主及配额回收，核对[上游协议](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)和 v4 兼容性差异。依仓库约定排除 config 目录和 E2E 编排，曾只读渲染本地测试清单，结果未用于判定。

## 发现和处理

1. **高 · 已知删除仍返回旧结果。** 在 `pkg/sandbox-manager/api.go` 中，从 pending 开始的 Delete 可以在同 UID 完成交付后成功，但原代码仅对从 completed 开始的删除保存 UID。路由版本已前进时，旧版本删除不能建立有效水位。`delivery.go` 又先判断就绪状态，旧的 Provisioning 或 JWT 重验错误会跳过删除证据。已满 75 秒的重试可能错回 201 或 409。主代理采纳，删除确认覆盖两种状态，优先判断删除证据，JWT 返回后也先重验。保留未观察到删除的副本传播窗口。
2. **中 · 回收可能抢在失败诊断保留之前。** `infra/sandboxcr/delivery.go` 从请求截止时间起判定可删除，此时 `pkg/lifecycle/claim/engine.go` 的 ClearFailedSandbox 才开始用独立上下文写诊断标签。若回收先提交，UID 和版本前提不能保护还没写出的标记。主代理采纳，物理回收为既有失败处理预留 30 秒，并复用 1 分钟时钟偏差缓冲。请求的超时和已写保留标记的语义不变。

## 验证

评审者运行 `git diff --check`、`go list -deps ./cmd/agent-sandbox-controller`，未发现 Controller 对 Manager 或 API 的依赖。复用同快照常规测试（会话 7174，输出 a628e3）、6 包定向竞态检测（34495，c9429e）和 build、vet 通过结果。lint 仍报 10 条基线告警。跨副本 HTTP 测试的两份 Lease 缓存真实独立，Sandbox 后端为共享测试后端。另有真实 Sandbox informer 测试。尚无真实部署和完整集群传播证据。

两项发现均来自静态分析。主代理在修改生产代码前补测，`TestRecoverCreateAfterAcceptedDelete` 中从 pending 删除、旧就绪状态及签发期间删除三个子例失败，`TestSandboxDeliveryLifecycle` 在诊断处理预算内提前枚举出可回收对象（21716，367d9a）。修正后上述测试及 `TestReapPendingDelivery`、`TestRecoverCreateDuringTokenRevalidation` 通过（98039，eab075）。修复后版本另行评审。
