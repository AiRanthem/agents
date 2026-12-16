# 工作项 9 上下文

2026-12-07，用户批准[正式设计 v3](spec.md)。Manager 继续以 Lease 裁决创建占用，所有新交付增加一次 Sandbox 完成写入，默认 30 分钟回收待交付实例。[决定](decision.md)记录批准来源。Qoder 在同日独立只读会话中完成 v3 评审，结论为 pass，见 [v3 审查报告](records/design-review-v3.md)；用户随后授权登记为可实现状态。

## 2026-12-16 独立实现评审

用户指定一名 Astra 以 xhigh 独立评审。GPT-6.3 Astra（`/root/astra_review`）在干净上下文审查下方交接快照，结论为[需要修改](records/implementation-review-v3-1.md)。两项高严重性问题涉及 Connect 初查后同名替换和标签筛选下的交付恢复与回收。另有一项中严重性的内联 JSON 摘要问题和一项低严重性的错误诊断建议。四项来自静态调用链，现有定向测试未直接覆盖。本轮未修改源码，待修正后按单代理模式独立复审。

## 2026-12-16 实现交接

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
