# 修复 E2B 创建时模板和快照的缓存等待

E2B 创建使用同一个 `templateID` 接收 SandboxSet 模板名称和快照 ID。现有入口会等待模板缓存未命中最多 5 秒，才检查快照。模板和快照都可能晚于请求同步到本地 informer。 [Issue #1386](https://github.com/openkruise/agents/issues/1386)

创建入口使用同一个最多 5 秒的缓存传播窗口。立即查询两类来源，之后每 100 毫秒重查，任一命中即进入对应的认领或克隆路径。两类来源都可见时按用户确认的规则优先选择快照。窗口结束时保留最后一次读取。两类来源均未命中返回 400，有读取错误且没有可用来源时返回 500，取消立即结束等待。

模板详情、删除判定和认领继续使用各自现有的模板查询。交付证据为隔离工作树、基线和定向验证结果。用户在会话中确认同名规则，并通过 `Implement the plan.` 授权实施修订方案。

本缺陷源自 [PR #1207](https://github.com/openkruise/agents/pull/1207) 引入的模板缓存等待。原工作项为 [2-sandboxset-create-consistency](https://github.com/AiRanthem/agents/tree/058eb7c4243d4696734b22b2c36d31fbeb2b7aab/workitems/2-sandboxset-create-consistency)，其结项记录保存在 Git 历史中。
