# 修复 E2B 创建时模板和快照的缓存等待

## 目标

E2B 创建的 `templateID` 可以表示 SandboxSet 模板名称或快照 ID。串行查询会先等待不存在的模板，延迟已有快照的 clone；快照也可能在创建请求到达后才同步到当前副本。修复 [Issue #1386](https://github.com/openkruise/agents/issues/1386)，同时避免 E2B 控制底层 cache 的读取方式。

## 当前设计与用户决定

用户在 2026-12-14 的会话中确认以下设计，接受未命中保持 400 和独立取消要求，并通过“开始实现”授权本地实施。

- 保留 Manager 和 Infra 的现有接口。E2B 经 Manager 并行、各一次调用 `HasTemplate` 和 `HasCheckpoint`，不引入 cache 轮询工具、`SkipWait` 或新的来源查询接口。
- E2B 使用独立的查找 context 和有限兜底时间。任一查询命中即选择 claim 或 clone，并取消另一条查询；后续创建继续使用原请求 context。一个分支未命中或失败，不得提前阻止另一分支命中。
- `HasTemplate` 保留原底层有限等待。具体 `sandboxcr.Infra.HasCheckpoint` 首次立即查询，只有未命中才在最多 5 秒内每 100 毫秒重查；窗口结束保留最后一次观察。读取错误和父 context 结束立即退出。
- `cache.GetCheckpoint` 保持单次读取，调用者独立计时和取消，不继承其他请求的等待或 context。不得因此给已有 clone、删除路径增加嵌套的缓存等待。
- 没有可用来源且有读取错误时返回 500；正常未命中或查找兜底耗尽且未观察到读取错误时保留 400 和 `Template or Checkpoint not found`。父请求取消或超时不得转换成未找到。返回结果的 goroutine 不得因 E2B 已退出而阻塞。
- 同一查询范围内，模板名和 checkpoint ID 不重名，由具体 Infra 实现保证。E2B 不处理同名冲突或定义优先级。该约束已写入源码仓库的 E2B 和 Infra harness。
- 保留命名空间、informer selector、模板详情、删除判定和认领的原有行为。其他调用方不扩展修改，不增加 APIReader 回源。

## 验收与限制

已有模板或快照立即进入对应分支；来源在等待期间可见时进入对应分支；任一路读取错误不阻止另一路成功。覆盖窗口末次观察、持续未命中、独立请求取消、兜底结束及创建 context 不被查找取消影响。

有限等待只容忍预算内的短暂可见性延迟，不保证任意延迟下成功，也不证明窗口结束时资源在权威存储中不存在。本轮源码保持本地，提交、推送、PR、独立评审和人工验收分别依照后续授权及实际证据登记。

本缺陷源自 [PR #1207](https://github.com/openkruise/agents/pull/1207) 引入的模板缓存等待。原工作项为 [2-sandboxset-create-consistency](https://github.com/AiRanthem/agents/tree/058eb7c4243d4696734b22b2c36d31fbeb2b7aab/workitems/2-sandboxset-create-consistency)，其结项记录保存在 Git 历史中。
