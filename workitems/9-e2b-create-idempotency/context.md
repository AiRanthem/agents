# 工作项 9 上下文

## 2026-12-17 v11 独立设计评审

**评审通过，用户已[批准整案](decision.md#当前决定)。v11 可实施，尚未开始。** Codex 本会话独立主审完整核对了 [v11 需求与设计](https://github.com/AiRanthem/agents/tree/e92847b8ed08f638f2769ab6bb83cf5c51dc0e64/workitems/9-e2b-create-idempotency)和源码基线 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。与 [v10](https://github.com/AiRanthem/agents/blob/896a06711f51a6871aaa09a941633036a13fc00f/workitems/9-e2b-create-idempotency/spec.md) 相比，用户明确排除节点间时钟差，删除回收余量及对应验收。v10 的提前回收反例依赖该偏差，超出本版范围，历史评审结论保留。v8、v9 未经独立评审。

四条[创建路由](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/servers/e2b/routes.go#L49-L53)共用鉴权和处理函数。匹配须使用调用方提交的参数及扩展，在解析卷、模板和检查点依赖前处理重试。现有 [Claim 和 Clone](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/api.go#L128-L226) 均可在必要后处理成功后再登记短 ID。独立专项审查员 `identity`（GPT-6.2 Sol，xhigh）核查了短 ID、归属和凭据，主审复核采用。满足不复用前提时，可按原调用方和短 ID [查询](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/api.go#L252-L294)，仅在实例启用流量认证时[重签 JWT](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/traffic_token.go#L273-L288)。已核对 [E2B 创建协议](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml#L5362-L5381)及用户接受的兼容差异。

已核对 Lease 占用、结果提交不明、条件回收、配额、代理和客户端日志保护及升级边界。按 24 小时到期时的规则枚举回收读取与删除、迟到的旧删除、原请求写入及两个新请求占用的 360 种顺序，未见同轮重复授权或旧写覆盖新轮次。这是设计推演，未运行 v11 代码或集群验证。旧 v5 工作树原地保留，其验证不适用于 v11。

两项低优先级验收建议，不阻塞设计通过。

- **成功登记传播。** 按[查询结果和后续观察规则](spec.md#已有记录的响应)判断。若副本 A 在第 75 秒前刚写入短 ID，副本 B 的 [Lease 缓存](https://github.com/kubernetes/client-go/blob/v0.37.2/tools/cache/shared_informer.go#L61-L80)仍只有占用记录，B 在第 75 秒可暂答 422。[Python SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/retry.py#L62-L80) 收到 `Should-Retry: false` 会停止自动重试。建议覆盖同步后用原 key 再查返回原实例，全程只建一次。
- **配额临界值。** [配额准入更新用量](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/admission/plugin/resourcequota/controller.go#L274-L303)发生在[存储检查同名冲突](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/registry/generic/registry/store.go#L572-L598)之前。同名并发 Create 即使最终返回 `AlreadyExists`，也可能暂占配额，让其他新 key 提前收到 503。建议容量验证包含缓存未命中的并发重试和用量重新同步。

## 2026-12-17 v10 独立设计复审

Qoder 独立子代理 `item9-v10-design-rereview` 只读复审 v10，结论为 `changes-required`。项目比较基线 `caaf4e8229d1b26ffae4f0bd23417865623350d4`，源码基线 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`；目标以 metadata 和 state 中的 v10 需求、设计指纹绑定，评审后未改正文。

- 高：[v10 的回收条件](https://github.com/AiRanthem/agents/blob/896a06711f51a6871aaa09a941633036a13fc00f/workitems/9-e2b-create-idempotency/spec.md#保留与运行)仅约束读副本与回收副本相互之间的钟差，不约束相对写入 `creationTimestamp` 的 API Server 的偏差。两者一起快 75 秒、而写时间戳的 API Server 不偏时，实际仅过 23 小时 59 分 45 秒就可触发 24 小时加 1 分钟的删除门槛；下个同名 Create 能过早开启新轮次。UID、版本前提不能防提前删除；同一偏差也会使 75 秒分流提前。见 [API Server 的创建时间赋值](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/registry/rest/meta.go#L38-L42)和固定基线的 `pkg/sandbox-manager/leader.go:136–164`。最小修正方向是把写时间戳的 API Server 纳入同一时间边界，不恢复提交延迟上界或灾备流程。

原子占用、不预查、旧缓存与配额拒绝按 503 处理、迟到写入、四条入口、短 ID、响应构建及日志分层均已核对，未发现其他阻塞。未运行部署验证，整案用户批准仍待确认。

## 2026-12-17 v7 独立设计复审

Qoder 独立子代理 `item9-v7-design-rereview` 按用户要求复审[项目候选 v7](https://github.com/AiRanthem/agents/blob/47fbd345416bf0678bc9b37efa9607aec71e5dad/workitems/9-e2b-create-idempotency/spec.md)，源码基线 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，结论 `changes-required`。入口与 Lease 日志、对象数配额已在设计层面关闭，仍待实现或部署验证；两个剩余阻塞是：

- 换新前缀不能证明旧 Lease 中的短 ID 在失信期间未被复用。恢复须验证旧结果仍可信，不能确认时既不返回实例也不再建箱（`pkg/sandbox-manager/worker_id_allocator.go:134–159`）。
- API Server 在校验和存储 Create 前设置 `creationTimestamp`。回收余量还须覆盖这段延迟，失信后的保护不能因重启或换主提前结束（锁定的 [apiserver store.go:545–594](https://github.com/kubernetes/apiserver/blob/v0.37.3/pkg/registry/generic/registry/store.go#L545-L594)）。

本轮独立复审未改文档、源码或 Git，未核验线上环境；结论不及于 v8。

## 2026-12-17 v6 独立设计评审

Qoder 独立子代理 `item9-v6-design-review` 对[已获用户批准的 v6](https://github.com/AiRanthem/agents/blob/3b6bcd9357bef9c4f536f2221598a9160a188c99/workitems/9-e2b-create-idempotency/spec.md)及固定源码基线 `ee698860865b8ffb9cf0b439d5efe9fd78886c47` 做只读评审，结论为 `changes-required`，没有修改文件或运行集群验证。

- 高：短 ID 分配域、回绕或恢复前提未闭合，单凭短 ID 可能查询到同一调用方的新交付（`pkg/sandbox-manager/worker_id_allocator.go:42–55,94–115`）。
- 高：现有代理分流前记录全量请求头，Lease 客户端详细日志可能记录对象体（`pkg/proxy/ext_proc.go:98–110`，固定依赖的 `rest/request.go:1132–1135,1289–1301`）。
- 中：选主和删除前提不能提供时钟边界，需验证不会提前删除（`pkg/sandbox-manager/leader.go:136–164`）。
- 中：Lease 占用在现有建箱配额前，失败会保留 24 小时，缺独立容量上限（`pkg/sandbox-manager/api.go:64–88,128–153`）。

评审核对了创建入口、调用方和参数、条件提交、过期、短 ID 取箱及现有令牌能力；已接受的三项上游差异不阻断。未核验线上 RBAC、路由、时钟及非 Kubernetes 后端。

2026-12-07，用户批准[正式设计 v3](https://github.com/AiRanthem/agents/blob/b425d57f2bce71c10c04f5a5af99dbad6376191d/workitems/9-e2b-create-idempotency/spec.md)。Manager 继续以 Lease 裁决创建占用，所有新交付增加一次 Sandbox 完成写入，默认 30 分钟回收待交付实例。[决定](decision.md)记录批准来源。Qoder 在同日独立只读会话中完成 v3 评审，结论为 pass，见 [v3 审查报告](records/design-review-v3.md)；用户随后授权登记为可实现状态。

## 2026-12-16 v5 实现交接（历史保留快照）

基线与 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，工作树 `worktrees/9-e2b-create-idempotency`，分支 `feat/e2b-create-idempotency-261216`。48 个已跟踪修改和 13 个新文件，指纹 `ea22314be5951ce26d29d9cfb802e7502b9ad9a9e134d25760ec2a2fee98c5fa`。源码未暂存、未提交或推送。部署前需准备下方 Lease 命名空间和 RBAC。启用 `--sandbox-label-selector` 的部署需检查请求标签，包括无 key 的 Claim 和 Clone。v5 统一按 Lease 年龄解释暂无可返回结果的重试，详见[当时的用户决定](https://github.com/AiRanthem/agents/blob/d0fce6972e03fe1ee6d7511c2e2ec4488a22c5d9/workitems/9-e2b-create-idempotency/decision.md)和[v5 设计](https://github.com/AiRanthem/agents/blob/d0fce6972e03fe1ee6d7511c2e2ec4488a22c5d9/workitems/9-e2b-create-idempotency/spec.md)。

用户要求第八轮 Sol 评审为最后一轮，按要求修复后停止。末轮结论为需要修改，主代理已处理并本地验证。修正后的快照未再独立复审，v5 未单独进行设计评审，尚未人工验收或交付。普通缓存延迟和等待就绪统一按 75 秒规则处理。后端不可用仍返回 503。

主代理在该源码目录核验 `git diff --check`、变更文件 gofmt、`go build ./...` 和 `go vet ./...`，均通过。相关 12 包常规测试通过，inlinepolicy 和 consts 无独立测试文件（68693，1ed328，指纹 `ce493aa2`）。随后统一 `claimedSandboxLookup.staleReason` 的方法接收者类型。最终快照通过 8 包定向竞态检测（4754，f61f4b）、构建和 vet，golangci-lint 2.13.2 退出 1，保留基线的 10 条告警，未新增（12771，2bc16d）。

两个 envtest 用例分别验证真实 Lease API 下两份独立缓存的重试，以及实际 Sandbox CRD 在标签筛选下的轮次查询和回收。前者使用模拟 Sandbox 和网络策略后端，后者使用真实 Sandbox informer。尚未在业务集群验证双副本完整链路、初始化及挂载阻塞、滚动升级、时钟偏差和 RBAC，未人工验收。

```sh
export KUBEBUILDER_ASSETS="$HOME/Library/Application Support/io.kubebuilder.envtest/k8s/1.35.0-darwin-arm64"
go test -p 1 -count=1 ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/config ./pkg/sandbox-manager/errors ./pkg/sandbox-manager/infra ./pkg/sandbox-manager/infra/sandboxcr ./pkg/proxy ./pkg/servers/web ./pkg/servers/e2b ./pkg/sandboxroute ./pkg/inlinepolicy ./pkg/sandbox-manager/consts
go test -p 1 -race -count=1 -run '^Test(DeleteSandbox.*|Infra_ClaimSandbox|Infra_CloneSandbox|Infra_GetSandbox.*|ManagerClientLogBodies|CreateRequestDigest|CreateReservationErrors|ConnectCannotAdoptPendingReplacement|NewDeliveryProvisioningVisibility|RetryWriteRejectsReplacementAfterConflict|InfraIssueTrafficAccessToken.*|ReloadCreateTiming|NewSandboxWaitReadyTask.*|RepeatedPeerDeleteDoesNotExtendRecoveryFence|Store.*|RefreshDeletionForNewerObservationOfSameUID|NewServeMuxRefresh|RecoverCreate.*|CreateLease.*|ReapPendingDelivery|SandboxDelivery.*|CreateIdempotencyAcrossReplicas)$' ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b ./pkg/proxy ./pkg/cache ./pkg/sandboxroute ./cmd/sandbox-manager ./pkg/lifecycle/claim
bin/golangci-lint run ./cmd/sandbox-manager ./pkg/cache ./pkg/lifecycle/claim ./pkg/sandbox-manager ./pkg/sandbox-manager/config ./pkg/sandbox-manager/errors ./pkg/sandbox-manager/infra ./pkg/sandbox-manager/infra/sandboxcr ./pkg/proxy ./pkg/servers/web ./pkg/servers/e2b ./pkg/sandboxroute ./pkg/inlinepolicy ./pkg/sandbox-manager/consts
```

## 2026-12-16 独立实现评审

用户指定一名 Astra 以 xhigh 独立评审。GPT-6.3 Astra（`/root/astra_review`）在干净上下文审查下方交接快照，结论为[需要修改](records/implementation-review-v3-1.md)。两项高严重性问题涉及 Connect 初查后同名替换和标签筛选下的交付恢复与回收。另有一项中严重性的内联 JSON 摘要问题和一项低严重性的错误诊断建议。四项均采纳。主代理新增回归用例，修正前复现了 Connect 改写替代实例、出界标签被接受和等价 JSON 摘要不同。修正后，刷新和重试写入绑定原 UID，网络更新保留原有未找到错误；内联策略只在摘要计算时规范化；交付失败按脱敏原因分类。相关回归、网络更新、冲突后替换及错误脱敏检查均通过。

用户要求每轮由一名 GPT-6.2 Sol 以 xhigh 在独立上下文完整审查，主代理按 `receiving-code-review` 核实并修正。[第一轮 Sol 评审](records/implementation-review-v3-2.md)要求修改，目标指纹为 `91eab3e6a810725f8e564d3a6b5edbfbd23d2340215eb51521caa9f4293029d4`。四项均采纳。用户明确接受筛选范围外请求返回 400，已更新[设计 v4](https://github.com/AiRanthem/agents/blob/7d7b783d26a3d7e8fbdeb90660c58021a9f913c9/workitems/9-e2b-create-idempotency/spec.md)及升级说明。其余三项已修正，覆盖 JWT 签发前删除和替换的 75 秒边界、缓存延迟一秒后的完成写入、两个时长配置独立更新。

[第二轮 Sol 评审](records/implementation-review-v4-1.md)对 v4 提出 3 高、3 中和 1 低，均采纳。主代理补上客户端日志脱敏、策略摘要和长度限制、已删除实例的重试判定、存储操作超时与筛选测试，收窄 Clone 接口。用户批准的 400 行为保留。v4 尚未单独开展独立设计评审。

[第三轮 Sol 评审](records/implementation-review-v4-2.md)发现已知删除和失败诊断保留两处竞态，主代理均已复现并修正。现在从 pending 发起的删除也记录被删除实例的 UID，重试优先处理删除证据。待交付实例的物理回收为失败诊断处理和时钟偏差分别留出 30 秒和 1 分钟，仍按创建时的截止时间终止请求。

[第四轮 Sol 评审](records/implementation-review-v4-3.md)后，主代理复现并修正了超过 75 秒仍有就绪等待证据时的响应和已收到删除通知的副本重放问题。用 HTTP 路由接收端模拟对端删除。保留导出的单次 Clone 兼容入口，筛选部署走 Infra 实例方法。源码 proposal 已说明 E2E 编排也需要预置 Lease 命名空间和权限，该编排按仓库约定另行处理。

[第五轮 Sol 审查](records/implementation-review-v4-4.md)在形成发现后接触了历史结论，仅用于源码修复。主代理复现并修正了新版规格观察与实际就绪等待的差异、JWT 复核后返回旧信息、重复删除通知延长 UID 保留期限三项问题。当时采用的等待标记已随 v5 简化移除。

[第六轮 Sol 独立评审](records/implementation-review-v4-5.md)提出 1 高、1 中。显式 null 安全规则与缺省值混同已复现并修正。等待标记无法区分真实等待和进程退出遗留，用户决定简化。v5 删除了 v4 的就绪等待标记与进度推断逻辑。只要原调用方与参数匹配、查询正常却暂无可返回的结果，未满 75 秒答 409，满 75 秒起答 422，保留 Lease。首次创建照常执行，之后仍能查询成功交付的结果。新增测试在修改前复现了等待就绪及交付后暂不可用两种场景越过阈值仍返回 409，修改后均通过。

[第七轮 Sol 独立评审](records/implementation-review-v5-1.md)提出 2 高、1 中。主代理已复现并修正启动中的待交付实例无法删除、调低创建超时上限影响已有轮次查询、已知缓存落后仍返回旧状态三项问题。新建请求仍受当前上限约束。带 key 的新轮次在占用后因超过上限返回 400 时保留 Lease。该轮修正中把已知缓存延迟归为 503，已在末轮按 v5 更正。

[第八轮 Sol 独立评审](records/implementation-review-v5-2.md)针对 `83fc0d9e`，提出 1 高、3 中和 1 低。主代理复现并修正前四项，正常同步延迟按 409／422 分流，重试签发 JWT 前后只查 Sandbox 缓存，空网络参数与省略等价，调试日志遮蔽完整 Lease 名称。已有 Infra 实例的单次 Clone 测试改用生产方法，原导出函数按已发布的 Go 接口保留。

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

## 历史设计依据（v1–v5，不作为现行设计要求）

- OpenKruise Agents 核查基线为 `e607a483c021fbb2ae4249743f13c07065a0a10f`。原生及 Kruise 路由先检查就绪和鉴权，再由同一创建入口选择模板领取或检查点克隆。SystemKubernetes 已为独立于 Sandbox 后端的系统能力提供 Kubernetes 客户端和缓存。[路由](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/routes.go#L45-L57) · [创建分流](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L101-L135) · [系统侧 Kubernetes](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/system_kubernetes.go#L34-L54)
- SDK 把 key 作为请求头提交，快照也走同一个创建入口。上游在创建函数外进行幂等裁决。其官方实现采用 24 小时默认保留期、70 秒请求期限和 5 秒结果保存预算。本项目的 75 秒仅用于解释 Infra 报告的未知结果。[SDK](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/sandbox_sync/sandbox_api.py#L224-L258) · [官方快照文档](https://docs.e2b.dev/sandbox/snapshots) · [上游幂等执行](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/api/internal/middleware/idempotency/executor.go#L66-L124) · [保留期](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/shared/pkg/featureflags/flags.go#L753)
- 现有 Claim 写入绑定后仍有后处理，API 还可能在网络策略创建失败时返回错误。响应转换能读出 Sandbox 的当前属性与 envd token；Gateway JWT 是本次签发的临时值。Clone 对结果不明的 Kubernetes Create 会停止本轮重试。[Claim 绑定](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L324-L357) · [网络策略处理](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L217-L234) · [流量令牌](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/interface.go#L264-L275) · [Clone 回归用例](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/infra/sandboxcr/clone_test.go#L1352-L1364)
- 单集群内的 Lease 记录数取决于保护窗口内新增的不同 key 数与清理积压。每轮正常产生一次 Lease 创建和一次删除。每个成功的新交付另有一次 Sandbox 完成写入。1 万条是讨论时的容量算例，吞吐上限、实际时钟偏差及现网待交付耗时分布尚待验证。[ACK 单集群容量限制](https://help.aliyun.com/zh/ack/product-overview/limits)
- 新增完成标记的 List 和 Connect 收益由 `completion_benefits` 子代理作只读源码核查。现有 List 和 Describe 会将 `Provisioning` 映射成 `running`，Connect 已按底层状态拒绝 `Provisioning`。进入 Running 后，创建后处理仍可能在执行。完成标记可统一管理面的初次交付边界，实际连接仍取决于当时的路由和鉴权。该核查用于设计探索，独立评审另行记录。[状态映射](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/sandbox.go#L170-L178) · [Connect 测试](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/services_test.go#L2583-L2607)

Qoder 的 pass 对应 [v1 审查对象](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)，见 [v1 审查报告](records/design-review.md)。用户指定的 `gpt-6.2-astra / xhigh` 子代理独立审查 [v2](https://github.com/AiRanthem/agents/blob/9e8029e8fa57b621b97c880cbcb79dd779e913ff/workitems/9-e2b-create-idempotency/spec.md)，结论为 changes-required，见 [v2 审查报告](records/design-review-v2.md)。v3 采用待交付完成记录和 409／422 规则处理两项发现，并调整缓存到期与清理流程；Qoder 于 2026-12-07 独立复审通过，见 [v3 审查报告](records/design-review-v3.md)。

## 子需求

[91-e2b-create-idempotency-proposal（单独提交 proposal 评审）](../91-e2b-create-idempotency-proposal/context.md) 的英文 proposal 已更新到正式设计 v3。用户于 2026-12-16 取消该子项，[文档 PR #1322](https://github.com/openkruise/agents/pull/1322) 已关闭且未合并。
