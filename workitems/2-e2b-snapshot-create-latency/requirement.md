# 修复 E2B 创建时模板和快照的缓存等待

## 目标

E2B 创建的 `templateID` 可以表示 SandboxSet 模板名称或快照 ID。串行查询会先等待不存在的模板，延迟已有快照的 clone；快照也可能在创建请求到达后才同步到当前副本。修复 [Issue #1386](https://github.com/openkruise/agents/issues/1386)，同时避免 E2B 控制底层 cache 的读取方式。

## 当前设计与用户决定

用户在 2026-12-14 的会话中确认未命中保持 400 和独立取消要求，并授权实施；在核对 `SkipWaitCheckpoint` 只有测试赋值后，明确要求“进行彻底重构”，接受将 clone 和删除的 checkpoint 查询等待统一为最多 5 秒、读取错误立即返回。

- 不新增 Manager 或 Infra 方法。E2B 经 Manager 并行、各一次调用 `HasTemplate` 和 `HasCheckpoint`，不接触 cache 轮询工具或缓存读取开关。
- E2B 使用独立的查找 context 和有限兜底时间。任一查询命中即选择 claim 或 clone，并取消另一条查询；后续创建继续使用原请求 context。一个分支未命中或失败，不得提前阻止另一分支命中。
- 有限等待完全位于 cache。`GetCheckpoint` 和 `PickSandboxSet` 复用同一私有等待函数，首次立即读取，只有未命中才在最多 5 秒内每 100 毫秒重查；窗口结束保留最后一次观察。读取错误和父 context 结束立即退出，各调用者独立计时和取消，不共享等待或 context。
- Infra 的两个 `Has` 方法只委托 cache 并转换未命中。移除 `SkipWaitCheckpoint`、clone 和删除的 checkpoint 外层查询重试及失去用途的 backoff，不新增替代开关。保留实例创建、就绪、配额和清理的业务重试。
- 没有可用来源且已观察到读取错误时返回 500。正常未命中返回 400 和 `Template or Checkpoint not found`。2026-12-15 用户确认，六秒查找预算耗尽且未观察到读取错误时也返回同一个 400，作为 E2B 接口层的未找到兜底。E2B 按自己的预算返回，Infra 查询此时可能仍在运行。父请求取消或超时不得转换成未找到。返回结果的 goroutine 不得因 E2B 已退出而阻塞。删除仍将正常缺失映射为 204。
- 2026-12-14 用户确认，首次查找已命中快照，clone 再查时快照缺失也返回 400。快照可能在两次查询之间被删除，删除时机不应改变错误类别。Infra 将 checkpoint 未命中归为 `ErrorNotFound`，E2B 将此情形从原来的 500 改为 400。缓存读取故障仍返回 500。
- 并行选择以同一查询范围内模板名和 checkpoint ID 不重名为前提。当前查找没有跨类型重名校验。两路都命中时，创建使用最先收到的匹配结果。
- 保留命名空间、informer selector、模板详情、认领、SandboxTemplate 读取及资源授权和清理行为，不增加 APIReader 回源。

## 验收与限制

已有模板或快照立即进入对应分支；来源在等待期间可见时进入对应分支；任一路读取错误不阻止另一路成功。覆盖窗口末次观察、持续未命中、独立请求取消、兜底结束及创建 context 不被查找取消影响。clone 和删除只发起一次 cache 查询，不嵌套重试；较短的 clone context 必须能结束等待，删除不因缺少关联 SandboxTemplate 而失败。

有限等待只容忍预算内的短暂可见性延迟，不保证任意延迟下成功，也不证明窗口结束时资源在权威存储中不存在。clone 原较长指数查询等待和删除原较短查询等待统一为最多 5 秒，这是已接受的行为变化，不属于无行为变化整理。源码提交、推送、PR、独立评审和人工验收的实际进展见[当前记录](context.md)。

本缺陷源自 [PR #1207](https://github.com/openkruise/agents/pull/1207) 引入的模板缓存等待。原工作项为 [2-sandboxset-create-consistency](https://github.com/AiRanthem/agents/tree/058eb7c4243d4696734b22b2c36d31fbeb2b7aab/workitems/2-sandboxset-create-consistency)，其结项记录保存在 Git 历史中。
