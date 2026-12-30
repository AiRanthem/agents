# 单集群 200 万对象性能设计 v1 独立评审

**独立设计评审通过。** 本次全量评审未发现必须修改的设计约定。Controller 接任与 Manager 稳定重启、启动峰值和业务就绪时间仍需在目标规模下验收。

独立评审人 `/root/design_v1` 于 2026-12-30 评审了工作项 `2-single-cluster-performance` 已获用户批准的设计 v1。核对了[需求](https://github.com/AiRanthem/agents/blob/073fb851343c6846ef92638cced95e481a3315e8/workitems/2-single-cluster-performance/requirement.md)、[用户决定](https://github.com/AiRanthem/agents/blob/073fb851343c6846ef92638cced95e481a3315e8/workitems/2-single-cluster-performance/decision.md)、[设计 v1](https://github.com/AiRanthem/agents/blob/073fb851343c6846ef92638cced95e481a3315e8/workitems/2-single-cluster-performance/spec.md)、原始问题证据和 [openkruise/agents 集成基线](https://github.com/openkruise/agents/commit/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18)。本轮为只读评审，未执行集群操作或候选版本压测。

## 已核实的设计行为

### Controller 保留热缓存，并缩小 Claim 的依赖

Controller 自己注册的业务索引仍会在选主前建立 Sandbox 和 Checkpoint informer。Claim 的池内选取、按 Claim UID 统计和恢复、冷创建查找实例池，分别依赖 `sandboxPool`、`user`、`templateID`。快照恢复按命名空间和名称读取 Checkpoint，冷创建和原地更新通过 Sandbox 就绪任务等待。设计保留了这些调用，以及暂停实例到期和删除的业务调谐。按类型裁掉 `managedFields` 可以降低两个副本的对象成本，保留默认深拷贝符合 Controller 的写入方式。

[Controller 注册入口](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/cmd/agent-sandbox-controller/main.go#L466-L489) · [业务字段索引](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/utils/fieldindex/register.go#L99-L129) · [快照恢复](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/controller/sandboxclaim/core/checkpoint.go) · [申领及等待](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/lifecycle/claim/engine.go)

### 辅助事件可以在入队前过滤

自定义控制器没有处理函数时会提前返回，收益来自减少队列与日志工作。等待控制器当前先读对象，再推进版本预期和通知等待者，收益还包括避免无效回读及 Controller 的深拷贝。等待任务在注册后立即首读，之后按各自的 UID、资源版本和完成条件处理通知。版本预期在无人等待时仍须推进。Manager 的路由和配额直接订阅 informer，Gateway 的路由订阅也独立于辅助队列，其唤醒继续依赖 Sandbox 等待能力。

[辅助控制器](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/cache/controllers/cache_controllers.go#L48-L143) · [等待状态校验](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/cache/utils/wait.go#L150-L203) · [路由订阅](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/sandbox-manager/infra/sandboxcr/route_source.go#L43-L68) · [配额订阅](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/sandbox-manager/infra/sandboxcr/quota_source.go#L54-L75) · [Gateway 初始化](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/sandbox-gateway/controller/gateway_controller.go#L146-L175)

### Manager 可以减少启动窗口内的辅助工作，业务门控仍成立

默认路径在缓存、订阅及业务初始化完成后才监听。辅助控制器可在业务监听开放前开始调谐，因此过滤可减少这一阶段的争用。首次 WatchList 的接收、解码和普通 LIST 回退的载荷仍构成峰值与耗时下限。默认模式下，共用 `/health` 的启动探针预算若先耗尽，Kubernetes 仍会终止进程。已有提前监听模式允许健康检查先成功，Control API 通过独立门控等待业务初始化。保留两种模式的现有承诺，与在可调度资源和探针预算内实测稳定重启相容。

[缓存与订阅同步](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/cache/cache.go#L315-L359) · [缓存内存边界](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/cache/informer_memory.go#L76-L89) · [默认与提前监听路径](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/servers/e2b/core.go#L351-L405) · [业务门控及健康接口](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/servers/e2b/routes.go#L106-L130) · [部署探针](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/config/sandbox-manager/deployment.yaml#L62-L84)

## 实施与验收

- **等待和版本预期。** 验证事件先于等待注册时首读能够发现变化。另行覆盖 API 写入对应的事件先于版本预期登记且之后没有新事件的顺序。过滤提前后，队列延迟无法充当补偿。在删除与同名重建中，确认清理的是原 UID 的预期，等待者依旧按自己的目标版本判断。现有等待调谐处理缺失时传给删除预期的是尚未填充 UID 的对象，不能直接依赖这条旧路径实现清理。[写入后登记版本](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/lifecycle/claim/engine.go#L309-L323) · [等待调谐](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/cache/controllers/cache_controllers.go#L96-L118) · [版本预期按 UID 存储](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/utils/expectations/resource_version_expectation.go#L49-L105)
- **Manager 重启。** 基线与候选采用相同对象构成、持续写入、可调度副本资源和探针配置。记录进程启动到实际可服务的时间与容器内存峰值，分开观察两类大对象的初始同步与业务初始化。冷启动和滚动重启要验证副本稳定进入服务、没有 OOM 或探针误杀，并确认缓存和业务门控仍正确。资源或探针调整的收益单独归因。提前监听模式下，探针成功与 Control API 可服务是两个观测点。
- **Controller 接任。** 使用相同资源、持续写入、选主参数和既有抓取条件，比较稳态与接任时的内存、分配开销和业务推进，验证接任后持续续约。逐实例指标及抓取开销仍是既有负载，设计通过不代表抓取超时或独立调谐报错已解决。[业务调谐中的指标更新](https://github.com/openkruise/agents/blob/8ab1bd5d7fcd64408698c5cbcfbc8d9cb0b38a18/pkg/controller/sandbox/sandbox_controller.go#L249-L279)
