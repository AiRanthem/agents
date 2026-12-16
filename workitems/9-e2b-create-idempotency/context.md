# 工作项 9 上下文

2026-12-07，用户批准[正式设计 v3](https://github.com/AiRanthem/agents/blob/b425d57f2bce71c10c04f5a5af99dbad6376191d/workitems/9-e2b-create-idempotency/spec.md)。Manager 继续以 Lease 裁决创建占用，所有新交付增加一次 Sandbox 完成写入，默认 30 分钟回收待交付实例。[决定](decision.md)记录批准来源。Qoder 在同日独立只读会话中完成 v3 评审，结论为 pass，见 [v3 审查报告](records/design-review-v3.md)；用户随后授权登记为可实现状态。

## 2026-12-16 v4 实现交接

基线与 HEAD 为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，工作树 `worktrees/9-e2b-create-idempotency`，分支 `feat/e2b-create-idempotency-261216`。46 个已跟踪修改和 13 个新文件，指纹 `683fd84ee9c19fefe8375dc43e68f96cc8e4acf526212282d8c7e573c0a77a30`。源码未暂存、未提交或推送。升级时除下方 Lease 命名空间和 RBAC 外，启用 `--sandbox-label-selector` 的部署需要预先检查标签。无 key 的 Claim、Clone 也必须匹配，详见[用户决定](decision.md)。

主代理在该源码目录核验 `git diff --check`、变更文件 gofmt、`go build ./...` 和 `go vet ./...`，均通过。golangci-lint 2.13.2 扫描下列常规测试的包，仍报基线 10 条告警，无新增。在第六轮 Sol 评审快照 `89ca63db` 上，12 个有测试的包及 6 包定向竞态检测通过，inlinepolicy 解码由调用方测试覆盖。常规包测试启动后补齐了 `claim_test.go` 的一个冷启动用例输入，随后在该评审快照上单独复跑该用例通过。修正显式 null 规则后，在当前快照上重跑了 sandboxcr 和 E2B 两包常规测试、构建、vet、lint 及格式检查。两包通过，lint 仍有相同的 10 条告警。两个 envtest 用例分别验证了真实 Lease API 下两份独立缓存的重试，以及实际 Sandbox CRD 在标签筛选下的轮次查询和回收。前者使用模拟 Sandbox 和网络策略后端，后者使用真实 Sandbox informer。尚未在业务集群验证双副本完整链路、初始化及挂载阻塞、滚动升级、时钟偏差和 RBAC，未人工验收。

```sh
export KUBEBUILDER_ASSETS="$HOME/Library/Application Support/io.kubebuilder.envtest/k8s/1.35.0-darwin-arm64"
go test -p 1 -count=1 ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/config ./pkg/sandbox-manager/errors ./pkg/sandbox-manager/infra ./pkg/sandbox-manager/infra/sandboxcr ./pkg/proxy ./pkg/servers/web ./pkg/servers/e2b ./pkg/sandboxroute ./pkg/inlinepolicy
go test -p 1 -race -count=1 -run '^Test(NewSandboxWaitReadyTask.*|RepeatedPeerDeleteDoesNotExtendRecoveryFence|Store.*|RefreshDeletionForNewerObservationOfSameUID|NewServeMuxRefresh|RecoverCreate.*|CreateLease.*|ReapPendingDelivery|SandboxDelivery.*|CreateIdempotencyAcrossReplicas)$' ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b ./pkg/proxy ./pkg/cache ./pkg/sandboxroute
go test -p 1 -count=1 -run '^TestInfra_ClaimSandbox$/^create_on_no_stock_with_inplace_update$' -v ./pkg/sandbox-manager/infra/sandboxcr
go test -p 1 -count=1 ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```

## 2026-12-16 独立实现评审

用户指定一名 Astra 以 xhigh 独立评审。GPT-6.3 Astra（`/root/astra_review`）在干净上下文审查下方交接快照，结论为[需要修改](records/implementation-review-v3-1.md)。两项高严重性问题涉及 Connect 初查后同名替换和标签筛选下的交付恢复与回收。另有一项中严重性的内联 JSON 摘要问题和一项低严重性的错误诊断建议。四项均采纳。主代理新增回归用例，修正前复现了 Connect 改写替代实例、出界标签被接受和等价 JSON 摘要不同。修正后，刷新和重试写入绑定原 UID，网络更新保留原有未找到错误；内联策略只在摘要计算时规范化；交付失败按脱敏原因分类。相关回归、网络更新、冲突后替换及错误脱敏检查均通过。

用户要求每轮由一名 GPT-6.2 Sol 以 xhigh 在独立上下文完整审查，主代理按 `receiving-code-review` 核实并修正。[第一轮 Sol 评审](records/implementation-review-v3-2.md)要求修改，目标指纹为 `91eab3e6a810725f8e564d3a6b5edbfbd23d2340215eb51521caa9f4293029d4`。四项均采纳。用户明确接受筛选范围外请求返回 400，已更新[设计 v4](spec.md)及升级说明。其余三项已修正，覆盖 JWT 签发前删除和替换的 75 秒边界、缓存延迟一秒后的完成写入、两个时长配置独立更新。

[第二轮 Sol 评审](records/implementation-review-v4-1.md)对 v4 提出 3 高、3 中和 1 低，均采纳。主代理补上客户端日志脱敏、策略摘要和长度限制、已删除实例的重试判定、存储操作超时与筛选测试，收窄 Clone 接口。用户批准的 400 行为保留。v4 尚未单独开展独立设计评审。

[第三轮 Sol 评审](records/implementation-review-v4-2.md)发现已知删除和失败诊断保留两处竞态，主代理均已复现并修正。现在从 pending 发起的删除也记录被删除实例的 UID，重试优先处理删除证据。待交付实例的物理回收为失败诊断处理和时钟偏差分别留出 30 秒和 1 分钟，仍按创建时的截止时间终止请求。

[第四轮 Sol 评审](records/implementation-review-v4-3.md)后，主代理复现并修正了超过 75 秒仍有就绪等待证据时的响应和已收到删除通知的副本重放问题。用 HTTP 路由接收端模拟对端删除。保留导出的单次 Clone 兼容入口，筛选部署走 Infra 实例方法。源码 proposal 已说明 E2E 编排也需要预置 Lease 命名空间和权限，该编排按仓库约定另行处理。

[第五轮 Sol 审查](records/implementation-review-v4-4.md)在形成发现后接触了历史结论，仅用于源码修复。主代理复现并修正了新版规格观察与实际就绪等待的差异、JWT 复核后返回旧信息、重复删除通知延长 UID 保留期限三项问题。等待要求随绑定写入，随交付完成清除，不增加写入次数。

[第六轮 Sol 独立评审](records/implementation-review-v4-5.md)提出 1 高、1 中。显式 null 安全规则与缺省值混同已复现并修正。尚待决定原请求存活证据的口径。其他副本只能看到未就绪的实例和绑定时的等待要求，无法区分真实等待和进程退出遗留。当前实现可能在 75 秒后仍答 409，直至总交付截止时间。建议只有能确认原请求仍活跃时才继续答 409，缺少活跃证据时答 422，保留 Lease。确认后继续修正并用全新上下文的单名 Sol xhigh 完整复审。

## 2026-12-16 v3 初始实现交接

用户要求按 `implement-design` 实现工作项 9。Codex 主代理负责创建流程、重试结果、可见性、回收和整体验证，Codex 子代理分别实现 Lease（lease）、配置与缓存（settings）、请求摘要与日志（digest）、Sandbox 交付存储（delivery）。在核验开源远端并执行 `git fetch upstream master` 后，新建 `worktrees/9-e2b-create-idempotency`，分支 `feat/e2b-create-idempotency-261216`，初始和当前 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。34 个已跟踪文件修改，12 个新文件，内容指纹为 `baf31c5a3a36ecd458d356dc16ca7f75defefe989d9be63c2229ae4ea7bd9f00`。源码未暂存、未提交、未推送。人工验收、业务集群 E2E 和部署均待完成。

设计及需求指纹与 Qoder 审查的 v3 一致。相对原基线 `e607a483c`，上游 [#1265](https://github.com/openkruise/agents/pull/1265) 已将 Claim 和 Clone 的网络策略安装与失败清理移入 Manager，交付前置条件已满足。新代码在该步骤成功后写入完成标记，保留原有配额与失败诊断规则。重试先于卷和来源查询，按原实例身份重验 JWT。待交付实例在生命周期检查前对 Describe 和 Connect 隐藏，存量实例沿用上游 Provisioning 行为。以上为实施时的适用性核对，原设计评审仍对应原审查对象。

源码仓库要求架构变更附 proposal，故在本地实现中复用 `cbad3fd46` 的 v3 文本并更新前置状态及部署说明，子项 91 和 PR #1322 保持关闭。部署时先创建专用命名空间（默认 `sandbox-create-leases`），按 `docs/proposals/20261204-e2b-create-idempotency.md` 中的 Role 和 RoleBinding 为实际 Manager ServiceAccount 授权。所有副本共用同一命名空间，缓存启动需要 list/watch。Config Secret 的 `CREATE_LEASE_RETENTION`、`CREATE_PENDING_TIMEOUT` 默认分别为 24 小时和 30 分钟。主副本每分钟扫描，Lease 删除留 1 分钟时钟偏差缓冲。未验证生产时钟偏差、容量和部署授权。

### 验证和复核

Go 1.26.3，darwin/arm64。在上述源码工作树执行，以下命令可复核。全部相关包测试、定向竞态检测、构建、vet 和格式检查通过。本地 envtest 1.35.0 启动真实 API Server 和 etcd，两副本使用独立 Lease 缓存，Sandbox 和网络策略使用测试后端。用例覆盖创建中不可见且 Connect 不改超时、四条创建路由、删除模板或快照后的重试、删除已交付实例、不同调用者、参数冲突、完成响应丢失、JWT 失败及恢复和条件回收。golangci-lint 2.13.2 在同一组包和干净上游基线上均报告相同的 10 条告警（7 goconst、1 gocyclo、2 gosec），退出码 1。

```sh
git ls-files -mo --exclude-standard | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256
git diff --check
git ls-files -mo --exclude-standard -z -- '*.go' | xargs -0 gofmt -l
go build ./...
go vet ./...
export KUBEBUILDER_ASSETS="$HOME/Library/Application Support/io.kubebuilder.envtest/k8s/1.35.0-darwin-arm64"
go test -count=1 ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/config ./pkg/sandbox-manager/infra/sandboxcr ./pkg/proxy ./pkg/servers/web
go test -count=1 -p 1 ./pkg/servers/e2b ./pkg/sandbox-manager ./pkg/sandbox-manager/infra ./pkg/sandbox-manager/errors
go test -race -p 1 -count=1 ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b -run '^Test(CreateLease.*|ReloadCreateTiming|RecoverCreateAfterLostDeliveryResponse|ReapPendingDelivery|SandboxDelivery.*|NewDeliveryProvisioningVisibility|CreateIdempotencyAcrossReplicas)$'
bin/golangci-lint run ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/config ./pkg/sandbox-manager/errors ./pkg/sandbox-manager/infra ./pkg/sandbox-manager/infra/sandboxcr ./pkg/proxy ./pkg/servers/web ./pkg/servers/e2b
```

## 设计依据

- OpenKruise Agents 核查基线为 `e607a483c021fbb2ae4249743f13c07065a0a10f`。原生及 Kruise 路由先检查就绪和鉴权，再由同一创建入口选择模板领取或检查点克隆。SystemKubernetes 已为独立于 Sandbox 后端的系统能力提供 Kubernetes 客户端和缓存。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L45-L57) · [创建分流](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L101-L135) · [系统侧 Kubernetes](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/system_kubernetes.go#L34-L54)
- SDK 把 key 作为请求头提交，快照也走同一个创建入口。上游在创建函数外进行幂等裁决。其官方实现采用 24 小时默认保留期、70 秒请求期限和 5 秒结果保存预算。本项目的 75 秒仅用于解释 Infra 报告的未知结果。[SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/sandbox_sync/sandbox_api.py#L224-L258) · [官方快照文档](https://docs.e2b.dev/sandbox/snapshots) · [上游幂等执行](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/api/internal/middleware/idempotency/executor.go#L66-L124) · [保留期](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/shared/pkg/featureflags/flags.go#L753)
- 现有 Claim 写入绑定后仍有后处理，API 还可能在网络策略创建失败时返回错误。响应转换能读出 Sandbox 的当前属性与 envd token；Gateway JWT 是本次签发的临时值。Clone 对结果不明的 Kubernetes Create 会停止本轮重试。[Claim 绑定](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L324-L357) · [网络策略处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L217-L234) · [流量令牌](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/interface.go#L264-L275) · [Clone 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L1352-L1364)
- 单集群内的 Lease 记录数取决于保护窗口内新增的不同 key 数与清理积压。每轮正常产生一次 Lease 创建和一次删除。每个成功的新交付另有一次 Sandbox 完成写入。1 万条是讨论时的容量算例，吞吐上限、实际时钟偏差及现网待交付耗时分布尚待验证。[ACK 单集群容量限制](https://help.aliyun.com/zh/ack/product-overview/limits)
- 新增完成标记的 List 和 Connect 收益由 `completion_benefits` 子代理作只读源码核查。现有 List 和 Describe 会将 `Provisioning` 映射成 `running`，Connect 已按底层状态拒绝 `Provisioning`。进入 Running 后，创建后处理仍可能在执行。完成标记可统一管理面的初次交付边界，实际连接仍取决于当时的路由和鉴权。该核查用于设计探索，独立评审另行记录。[状态映射](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/sandbox.go#L170-L178) · [Connect 测试](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/services_test.go#L2583-L2607)

Qoder 的 pass 对应 [v1 审查对象](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)，见 [v1 审查报告](records/design-review.md)。用户指定的 `gpt-6.2-astra / xhigh` 子代理独立审查 [v2](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md)，结论为 changes-required，见 [v2 审查报告](records/design-review-v2.md)。v3 采用待交付完成记录和 409／422 规则处理两项发现，并调整缓存到期与清理流程；Qoder 于 2026-12-07 独立复审通过，见 [v3 审查报告](records/design-review-v3.md)。

## 子需求

[91-e2b-create-idempotency-proposal（单独提交 proposal 评审）](../91-e2b-create-idempotency-proposal/context.md) 的英文 proposal 已更新到正式设计 v3。用户于 2026-12-16 取消该子项，[文档 PR #1322](https://github.com/openkruise/agents/pull/1322) 已关闭且未合并。
