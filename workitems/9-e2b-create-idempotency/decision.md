# 创建幂等的关键取舍

用户在 [2026-12-16 至 17 日的讨论](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/9-e2b-create-idempotency/decision.md#当前决定)中确定以下取舍。

- 首版采用单条 Lease，避免额外存储和分片。仅在短 ID 不复用时启用。
- 同 key 在保留期内只执行一轮，首次安全失败也不重新建箱。未观察到成功时按 75 秒分流。
- 接受与上游的差异。成功后按当前状态返回，允许传播期间暂时查不到实例，不保存和重放历史响应。
- 以当前存储记录为准。24 小时从 Lease 创建时间起算，首版排除记录丢失、存储回滚和节点间时钟差。

<a id="当前决定"></a>[早期评审所引的 v3 决定](https://github.com/AiRanthem/agents/blob/d68069f2c27be6a2add295bbd0af76b8fe4c693d/workitems/9-e2b-create-idempotency/decision.md#当前决定)
