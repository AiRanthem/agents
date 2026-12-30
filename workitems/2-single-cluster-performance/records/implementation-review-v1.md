# 单集群 200 万对象性能优化实现评审

## 人工定稿与 PR 审查

2026-12-30，用户完成人工审查和修改，指定提交 PR。主会话将暂存的 17 个文件原样签署提交为 [96e116fa8](https://github.com/openkruise/agents/commit/96e116fa8f6b209505aa59137a7cf19a7f96aa8a)。用户选择恢复原有五处写入侧版本登记，移除下文初稿中的写后缓存回读及专属测试。若事件先于登记到达，预期由后续事件或业务检查清理，缺少后续观察时可能继续保留。

`/root/pr_check` 在独立会话中使用源码仓库的 `code-review` 技能，审查目标分支 `4824d7be5` 与最终提交的完整三点差异，未发现未解决的 Critical Issues 或 Warnings。复核了选主前的业务字段索引、Claim 查询及快照恢复、辅助事件过滤、版本观察与删除确认、路由和配额订阅、就绪门控及日志。核实 Checkpoint 的两个业务索引在启动前创建 informer，无需另加预热。

主会话在最终提交上运行缓存、SandboxClaim 和 Controller 入口包测试、E2B 启动定向测试、5 轮等待及事件过滤竞态检查和增量 lint，均通过。已核对 [PR #1550](https://github.com/openkruise/agents/pull/1550) 的目标为 `openkruise/agents:master`，源分支为 `AiRanthem:perf/single-cluster-261230`，提交与审查目标一致。未做目标规模现场验收。

## 初稿独立评审

2026-12-30，`/root/review_v1` 以 single-agent 模式独立只读审查[需求](../requirement.md)、[用户决定](../decision.md)和[设计 v1](../spec.md)对应的完整实现，**评审通过**，未发现本次引入的阻塞问题。Codex 主会话登记结果。

源码位置和分支见[工作项](../metadata.yaml)。创建工作树时核验过本次刷新后的 `upstream/master`、`FETCH_HEAD` 和新分支 HEAD，均为 [8ab1bd5d7](https://github.com/openkruise/agents/commit/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18)。与设计评审基线相同。审查目标为该基线上的 21 个未暂存文件，无新增文件。`git diff --binary HEAD | shasum -a 256` 为 `153193fd97b7eb0058072dc4956ffb4144e21e9f772846be98d0b80e5298fddc`。源码仅保存在本地工作树。

### 评审依据

- Controller 只对 Sandbox 和 Checkpoint 剥离缓存中的 managedFields，保留默认深拷贝和 Pod 过滤。业务索引仍会在选主前建立两类 informer。Claim 使用池、用户和模板三个索引，保留 Sandbox 等待，按命名空间和名称读取 Checkpoint。
- 核对 client-go 更新缓存、controller-runtime 过滤事件和入队的先后顺序。无人等待时仍按 UID 和版本确认写入，删除和同名替换清理原 UID。写入方登记预期后再查本地缓存，覆盖事件先于写入响应到达的情况。核对等待首读、独立完成条件、超时取消和 Gateway 绑定写入保护。
- 路由和配额直接订阅 informer。默认启动和提前监听沿用原有业务门控。核对部署日志级别和 WatchList 日志中的对象类型，以及缓存、订阅和业务就绪的阶段日志。

### 验证和局限

主会话使用 Go 1.26.7（darwin/arm64）。审查者复用测试结果，独立核对测试断言、Controller 依赖闭包、格式和差异。

- 缓存全部子包、Controller 入口、SandboxClaim、共享申领逻辑、SessionService Kubernetes 实现和 Gateway 唤醒测试通过。E2B 启动与提前监听、Sandbox CR 申领、暂停恢复、路由和配额定向测试通过。等待、版本预期和事件过滤相关测试运行 `-race -count=5` 通过。
- 变更包 `go vet`、golangci-lint v2.13.2 增量检查、gofmt 和 `git diff --check` 通过。
- 主会话在临时 Go overlay 中用一个 Sandbox 和一个 Checkpoint 重复 100 万轮初始事件，每轮检查两种等待过滤器和 Sandbox 自定义过滤器，无消费者时放行 0 次。用 WatchList 恢复测试确认完成和关闭日志包含 Sandbox 类型。过滤测试直接调用谓词，实际注册和入队顺序由源码核查。

未操作集群。样本检查不能代表 200 万对象实际负载。仍需同规格、同对象构成和持续写入下对照验证 Controller 稳态、接任与续约，Manager 冷启动和滚动重启的内存峰值、可服务时间、OOM 与探针表现，以及存量实例和快照可用性。资源和参数调整的收益另计。
