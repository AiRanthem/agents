# 工作项上下文

2026-11-30 通过 GitHub 回读 [#1299](https://github.com/openkruise/agents/issues/1299)，issue 为 open，当前无评论。协议与 SDK 以 [E2B 4811446](https://github.com/e2b-dev/E2B/commit/4811446c551f7d6f860043a3a079d70adb5a0301) 为取证版本。

源码核对基线为当时刷新并验证的 OpenKruise Agents `upstream/master` 提交 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。用户要求先设计时，源码工作树 `worktrees/issue-1299-paused-retention` 已从该基线创建，分支为 `feat/e2b-paused-retention-261130`。回读确认工作树干净，源码未修改。实际开始开发前重新核验上游基线。

## 设计取证

- 运行了 E2B `4811446` 的 Python 生成模型 `SandboxDetail.from_dict` 与 `ListedSandbox.from_dict`。任一保留字段缺失都会触发 `KeyError`。两个字段都显式返回 `null` 时可以解析，显式 100 年秒数与 RFC 3339 到期时间也能解析。使用的是代表当前响应形状的本地数据，未运行集群或端到端测试。
- Python 和 JS 的 `get_info()` / `getInfo()` 只有拿到响应中的 `lifecycle` 对象才向调用方公开保留期。源码基线的 `models.Sandbox` 省略了该对象。设计因此补齐标准详情中的 `lifecycle`。[Python SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1372) · [JS SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1732)
- Kruise 的共享详情转换将暂停中和恢复中也折叠成 `paused`。实际暂停完成以 Sandbox 的 `Paused=True` 条件及相应阶段为证，暂停完成条件已有转换时间。自动回收当前按 `ShutdownTime` 发起删除，删除未带读取版本的前置条件。旧的手动暂停则在进入写入重试前计算保留期限。设计已覆盖这两个并发边界。[沙箱状态映射](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/utils/utils.go#L269-L306) · [暂停完成条件](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/util.go#L90-L116) · [期限删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1251-L1298) · [手动暂停](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L43-L75)
- 在源码基线中，手动暂停可通过旧请求头或创建时保存的策略将 `ShutdownTime` 改为暂停请求时间加有限保留期。当沙箱已开启流量唤醒且 `PauseTime` 为空，网关唤醒仍沿用该 `ShutdownTime`，控制器到期可删除已恢复运行的沙箱。`PauseTime` 非空时，网关会重置 `ShutdownTime`。这一行为在引入标准 PUT 前就已存在。结论来自源码核对。[旧暂停计时](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L128-L155) · [流量唤醒](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L200)
