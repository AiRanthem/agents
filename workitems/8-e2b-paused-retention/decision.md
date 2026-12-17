# 用户决定

<a id="v27-设计批准"></a>
## 运行期限从何时起算

用户要求流量续期与暂停保留期一起设计。为简化认领、克隆和自动唤醒，接受从准备写入时开始计时，包含限流、等待与同版本重发。版本冲突后重新取时，提前定时唤醒仍从任务时刻起算。[原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v27-设计批准)

<a id="v26-设计批准"></a>
## 升级唤醒与普通恢复

用户确认升级临时唤醒仍按休眠计算，接受原暂停截止在升级期间到达时回收沙箱。普通恢复进入 `Running` 后才执行已到期的 `PauseTime`。并发保留期 PUT 以最后成功提交的策略和截止为准。[原始批准记录](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v26-设计批准)

## 兼容与流量续期

- 2026-12-03，用户要求存量交付完整保留既有能力，因线上存量几乎无法迁移而取消迁移交付。存活且稳定的老格式对象调用新增标准 PUT 返回 409，详情和列表按已知值或 `null` 逐字段读回，详情在缺少完整策略时省略 `lifecycle`。[原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v22-读回兼容与交付范围)
- 2026-12-04，用户选择复用本次交付的 `RunFor`，仅为启用流量唤醒的计时沙箱续期。用户要求创建时可设阈值、默认 50%、仅支持百分比；考虑本项较紧急，要求提高流量续期的合入优先级。[原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#提高流量续期的合入优先级) · [续期阈值](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v25-创建时设置续期阈值)
- 用户决定项目以 100 年视作不自动回收，接受旧扩展的非整秒有限保留期向上取整读回，实际计时沿用原时长。用户确认保留 `never-timeout` 的文档语义。E2B API 承担协议，Controller 遵循通用 Sandbox CR，E2B 设计面向 API 管理的交付。[项目约定](../../AGENTS.md) · [原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#此前决定及其适用版本)
- 用户选择沿用 Manager 的缓存一致性，接受 informer 尚未跟上其他 Manager 写入时短暂返回 404 或 409。写入仍使用资源版本条件，冲突后读取当前状态并重新判断资格。[原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#此前决定及其适用版本)

<a id="v16-终态清理决定"></a>
## 终态清理

用户接受终态仅按显式 `spec.shutdownTime` 清理的方案。因此 `Succeeded` 或 `Failed` 时无此硬期限的沙箱可长期保留，含可能残留的终止 Pod，直到显式删除。Controller 独立执行此规则。[原始决定](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v16-终态清理决定)

- <a id="v25-完整设计批准"></a>[v25 完整设计批准原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v25-完整设计批准)
- <a id="v13-修订"></a>[v13 修订原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#v13-修订)
- <a id="完整设计批准"></a>[完整设计批准原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/8-e2b-paused-retention/decision.md#完整设计批准)
