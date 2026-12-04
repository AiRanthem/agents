# 为什么 E2B 创建幂等不使用 SandboxClaim

工作项 9 要解决的是客户端发出创建请求、却没收到响应时如何安全重试。曾考虑按团队和 key 创建同名的单副本 SandboxClaim，让 Kubernetes 裁决并发，控制器负责领取，完成后用 TTL 回收 Claim。同名创建和自动回收都适用，但把领取也交给控制器，会改变请求结果不明时系统采取的动作。[工作项需求](../requirement.md) · [SandboxClaim 的副本数](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/api/v1alpha1/sandboxclaim_types.go#L24-L37) · [完成后的 TTL](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/api/v1alpha1/sandboxclaim_types.go#L73-L87)

## 一个 Claim 也可能领取第二个 Sandbox

假设只申请一个 Sandbox。控制器已成功领取 A，在写回 Claim 状态前崩溃。用户随后删除 A。控制器重启时，状态中的已领取数和现场查到的实例数都是 0，于是可能再领取 B。源码明确记录了这个恢复场景。即使同一个 key 从头到尾只有一个 Claim，也可能先后对应两个实例。[控制器如何恢复领取数量](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandboxclaim/core/common_control.go#L91-L129)

原生 SandboxClaim 按申请数量决定是否继续领取。工作项 9 要求重试只查询首次请求的结果。只要 key 仍受保护，确认 A 已删除就应返回 404。即使无法判断 A 的去向，也不能为这次重试再领取 B。[正式设计的重试契约](../spec.md#匹配重试的响应)

## 复用 SandboxClaim 需要付出的代价

- **创建来源。** SandboxClaim 要求指定 SandboxSet。E2B 的同一创建入口还接受检查点，由 Manager 走 Clone。只改模板领取会漏掉检查点请求。让两条路径都通过 SandboxClaim，则要扩展公开 CRD，让控制器也能从检查点创建实例。[SandboxClaim 来源](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/api/v1alpha1/sandboxclaim_types.go#L24-L37) · [E2B 创建分流](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L103-L132)
- **归属与配额。** 原生控制器用 Claim UID 标记和统计领取的 Sandbox。E2B 用调用方的 API key ID 标记归属，Manager 注入配额检查，领取引擎在绑定前按选中实例的实际资源申请配额。改走独立控制器，需要同时保留这两种身份，并解决谁扣配额、何时释放。若在提交 Claim 前预留，还要处理预留成功而 Claim 提交失败或结果不明的情况。[控制器领取身份](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandboxclaim/core/common_control.go#L353-L359) · [按 Claim UID 计数](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandboxclaim/core/common_control.go#L572-L577) · [E2B 归属](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L153-L159) · [Manager 配额准入](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/sandbox-manager/api.go#L134-L140) · [绑定与释放](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/lifecycle/claim/engine.go#L379-L398)
- **完成状态与写入。** Claim 会写回领取进度，超时也可进入 `Completed`。E2B 领取成功后还可能因创建 TrafficPolicy 失败而返回 500 并尝试清理 Sandbox。给 Claim 增加 `trafficPolicy` 可以表达要创建的策略，但仍要定义策略失败时由谁清理、何时算完成。这会把现有后处理带入控制器，也会让每个 key 承担领取进度的状态写入。[Claim 状态定义](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/api/v1alpha1/sandboxclaim_types.go#L194-L213) · [控制器写回状态](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/controller/sandboxclaim/sandboxclaim_controller.go#L249-L253) · [网络策略失败路径](https://github.com/openkruise/agents/blob/e607a483c021fbb2ae4249743f13c07065a0a10f/pkg/servers/e2b/create.go#L556-L575)

## 独立 Record 的取舍

Manager 用独立 Record 的同名创建裁决执行权，每轮只写入一次。获准的请求继续走现有同步 Claim 或 Clone。Infra 在原有绑定或创建时关联 `recordID`，重试时据此查找 Sandbox，由 E2B 根据当前实例重建响应。后台控制器只回收 Record。其他 Sandbox 后端可以自行实现关联和查找。[正式设计的职责边界](../spec.md#占用与关联)

如果 Manager 写入 Record 后、实际领取前崩溃，这轮请求可能没有创建任何 Sandbox。结果未知时，Record 创建后不足 75 秒的重试返回 409，此后仍未知则返回 422，后台不会补建。将来若产品要求请求一经受理，即使 Manager 退出也必须由后台接手并交付，就值得重新评估 SandboxClaim。届时首先要解决的是控制器重启后如何辨认已经交付、随后又被删除的实例。[正式设计的失败语义](../spec.md#匹配重试的响应)
