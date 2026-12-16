# 工作项 9 · v3 第一次独立实现评审

2026-12-16，**需要修改（changes-required）**。2 项高、1 项中、1 项低。前两项阻断验收，中严重性项应在验收前修正。四项均通过本轮静态调用链确认，现有用例未直接复现下述反例。未修改源码。

## 发现与验收要求

### 1. 高 · Connect 可能改写并返回尚未交付的同名替代实例

[设计第 43、73 行](../spec.md#sandbox-交付完成)要求待交付实例对 Connect 不可见，且不能修改其超时。定时实例 A 通过所有权、交付及状态检查后，若 A 被删除，同一命名空间按指定名称 Clone 出仍在初始化或挂载的 B，Connect 的后续读写可能转到 B。

- `pkg/servers/e2b/pause_resume.go:303,342–347,423–453` 在初查后更新超时，再用包装对象中的 envd token 构建成功响应。
- `pkg/sandbox-manager/infra/sandboxcr/sandbox.go:113–125,231–263,382` 和 `pkg/lifecycle/claim/sandbox.go:225–275,293–298` 按名称取回最新对象。缓存已经换为 B，或写 A 发生冲突后直读到 B 时，重试没有核对最初授权的 UID。乐观锁保护的是后取回的版本。请求结束时间更晚时可能写入 B，即使无需延长也可能采用更新版本的 B 并返回其凭据。若 B 属于另一 API key，还会产生越权风险。
- 基线已有按名重读逻辑。本次新增的 Manager 检查只在首次查询执行，`InplaceRefresh` 新增的 UID 检查未覆盖 `retryWrite` 和 Resume 的直读刷新。本项阻断仅针对 v3 承诺的待交付隔离。

修正后，刷新、重试写入和构建响应都必须绑定首次获准的实例身份。替换后按不可见处理。补测缓存换代、写冲突后换代及暂停恢复，断言未改写 B 的版本和超时、未返回 B 的凭据。现有 `TestCreateIdempotencyAcrossReplicas`、`TestNewDeliveryProvisioningVisibility` 检查了初查即处于待交付状态的情形。

### 2. 高 · 标签筛选可能让新实例永久脱离重试查询和回收范围

例如部署指定 `--sandbox-label-selector=env=prod`，用户热领取时在 metadata 中把 `label:env` 设为 `dev`。绑定写入后实例离开该部署的缓存。Clone 的新 CR 从空标签集合开始，即使来源可见，也可能缺少筛选标签。

- `pkg/cache/cache.go:161–191` 限定 informer 的观察范围。`pkg/servers/e2b/create.go:580–595` 允许覆盖普通标签。`pkg/sandbox-manager/infra/sandboxcr/clone.go:513–560` 设置新实例标签。
- `pkg/lifecycle/claim/engine.go:415–456,1190–1208` 的热领取可以无需额外就绪等待。跳过初始化且无需策略资源时，`pkg/sandbox-manager/infra/sandboxcr/delivery.go:97–124` 在缓存未找到对象后仍可用刚写入的版本完成 PATCH，首次返回 201。此后 `FindDeliveries` 和 `ExpiredDeliveries` 只查筛选后的缓存（同文件第 129–168 行）。调用方可能持续收到 409，达到 75 秒后收到 422。若绑定后进程退出，待交付实例可能永远无法被回收，尤其是 `neverTimeout` 实例。
- 标签筛选及覆盖能力在基线中已存在。本次新增的按轮次恢复和到期回收依赖该缓存，健康检查、索引和条件删除无法补回观察范围之外的对象。对应设计第 33、37、67、75 行。

修正后，负责管理的部署应能观察到每次接受的 Claim 和 Clone 最终写入，或在写入前明确拒绝无法管理的交付，同时保持隔离。补测真实标签筛选下的热领取覆盖、Clone 缺少标签、成功重试和无 key 的退出回收。`TestBuildCacheConfig` 只验证配置，跨副本测试使用未模拟标签筛除的 Sandbox 后端。

### 3. 中 · 两种内联网络扩展仅改变 JSON 字段顺序也会被判为参数冲突

`pkg/servers/e2b/create.go:456–457` 和 `models/sandbox.go:164–166` 将 `security-profile`、`security-rules` 保存为字符串。`pkg/servers/e2b/create_digest.go:52–60` 对外层结构编码，未规范化字符串内的 JSON。基线的 `pkg/sandbox-manager/infra/sandboxcr/securityprofile.go:41–79,143–151` 及 `securityrules.go:58–76` 按 JSON 解析这些扩展。

例如内联 profile 从 `{"rules":[],"tcpRules":[]}` 调整为 `{"tcpRules":[],"rules":[]}`，策略结果相同，新增摘要却不同。重试会得到 409、`idempotency_request_mismatch` 和 `Should-Retry: false`。依据设计第 33 行，识别为 JSON 的创建扩展也应满足对象字段换序等价。该要求不扩展到任意字符串 metadata。

补测两种有效扩展内部对象的换序，保留数组顺序、真实参数差异和原有输入校验。`TestCreateRequestDigest` 目前只覆盖外层换序及 rules 是否存在。

### 4. 低 · 完成写入失败的原因难以区分

`pkg/sandbox-manager/delivery.go:126–127` 使用固定消息包装错误。`pkg/sandbox-manager/errors/error.go:52–69` 只渲染类别和消息，故调用处无法从日志和首个响应区分对象替换、冲突、超时与权限不足。`TestRecoverCreateAfterLostDeliveryResponse` 只验证错误链。建议在授权和脱敏边界内保留可区分原因，避免输出 Lease 原文、摘要或凭据。本项不单独阻断。

## 评审对象和覆盖

- 用户指定一名 Astra，独立评审者为 `/root/astra_review`，GPT-6.3 Astra / xhigh，`single-agent`。使用干净上下文，未参与实施或修复，未再委派。主代理核对源码证据并登记。评审未使用作者过程或历史评审结论。
- 项目提交 `d68069f2c27be6a2add295bbd0af76b8fe4c693d`。[需求](../requirement.md) SHA-256 为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`，[设计 v3](../spec.md) 为 `37035f2c7b0350060bda552ddffe3d9ab4820220236da3b3cf9b6e258cf97ff1`。设计文件头保留 `review-pending`，批准依据为[当前决定](../decision.md#当前决定)第 1–11 行及匹配的批准元数据。
- 源码目录 `worktrees/9-e2b-create-idempotency`，分支 `feat/e2b-create-idempotency-261216`，基线与 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。首尾暂存区为空，34 个修改、12 个未跟踪文件全部纳入，含 proposal。按[交接记录](../context.md#验证和复核)复核，首尾指纹均为 `baf31c5a3a36ecd458d356dc16ca7f75defefe989d9be63c2229ae4ea7bd9f00`。
- 评审者覆盖入口、身份、摘要、错误和重试提示、Lease 唯一执行权和直读边界、条件写入与回收、热更新、失主、诊断保留、配额、路由、JWT、旧实例、分层、代码质量、依赖、日志、文档及测试断言。基线已在 Manager 安装网络策略，完成写入位于其后。提交结果不明时保留占用，避免无条件删箱。未发现其他有证据的阻断项。

## 本轮验证

评审者在源码目录用 Go 1.26.3（darwin/arm64）运行以下检查。`git diff --check` 和变更 Go 文件的 `gofmt -l` 无输出。

```sh
export KUBEBUILDER_ASSETS="$HOME/Library/Application Support/io.kubebuilder.envtest/k8s/1.35.0-darwin-arm64"
go test -p 1 -count=1 -run 'Test(ParseSecretConfig|BuildCacheConfig|AddIndexesToCache|Sandbox_RefreshFuncKeepsCachedFieldsReadOnly|CreateLease|CreateIdempotency|CreateRequestDigest|CreateReservationErrors|NewDeliveryProvisioningVisibility|SandboxDelivery|ReapPendingDelivery|RecoverCreate|ReloadCreateTiming|SandboxManagerBuilder|Infra_ClaimSandbox$|Infra_CloneSandbox$)' ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
go test -p 1 -count=1 -run '^TestCreateIdempotencyAcrossReplicas$' ./pkg/servers/e2b
go test -p 1 -race -count=5 -run '^TestCreateLease(ConcurrentOccupancy|ReapStopsOnLeadershipLoss)$' ./pkg/sandbox-manager
go test -p 1 -count=1 -run '^Test(CreateSandbox|CloneSandbox|ConnectSandbox|UpdateConnectTimeout|SandboxManager_(ClaimSandbox|CloneSandbox|GetSandbox)|NetworkPolicyFailure|E2BNetworkAnnotationLifecycle|DescribeSandbox|DeleteSandbox)' ./pkg/sandbox-manager ./pkg/servers/e2b
```

首条测试的前五包通过，E2B 跨副本 envtest 因沙箱无法清理端口锁而启动失败，提权单独重跑该用例通过（4.505 秒）。其余两条命令通过。envtest 使用真实 Lease API 和两个独立的 Lease 缓存，Sandbox 分配、策略和标记使用共享测试后端。未运行全仓测试、业务集群 E2E 或部署验证。人工验收与交付仍待进行。
