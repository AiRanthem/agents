# 修复 ACS 快照创建拒绝和 Checkpoint 终态重复报错

用户发起 filesystem 快照时源 Pod 存在。ACS 两次返回 HTTP 403，说明资源当前状态不允许该操作。控制器仍将请求留在 Pending。下一次调谐时 Pod 已因自动休眠删除，Checkpoint 的最终原因只剩 `Pod Not Found`。同期其他已结束的 Checkpoint 还在反复报告 `not implemented`。[现场时序](context.md#用户核验的现场时序)

## 本次热修的验收

1. ACS 在创建阶段明确返回可核实的 4xx（429 除外）时，Checkpoint 在该轮调谐进入 Failed。失败状态、Warning Event 和已观察到该终态的快照调用方能读到创建操作、HTTP 状态和可安全呈现的已知原因。现场 403 应保留「资源当前状态不允许」这一事实。随后删除源 Pod 不会覆盖该结果。
2. 已经 Succeeded 或 Failed 的 Checkpoint 进入 common control 时，保留原结果并结束本轮调谐。重复通知不能引发错误重试。已有 ACS 终态对象仍按原完成时间处理 TTL，删除仍走既有清理流程。

本次范围按[用户决定](decision.md)收敛。设计和适用边界见[热修设计](spec.md)。
