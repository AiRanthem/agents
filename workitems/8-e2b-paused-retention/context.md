# 工作项上下文

## 2026-12-01 设计 v12

用户选择从 Infra 接到请求时计时，并要求 Controller 按 Sandbox spec 执行。v12 补齐两类自动暂停的期限写入，保留存量自动唤醒规则。当前 [设计](spec.md) 与[用户决定](decision.md)记录此次收缩。源码工作树中的 `docs/proposals/20261201-e2b-paused-retention.md` 同步该行为，`pkg/sandbox-manager/infra/sandboxcr/AGENTS.md` 保存适用于该包的通用计时约束。

原工作树保留 v11 实现和测试。v12 的 CRD、生命周期路径和测试尚未实现，后续独立设计评审应覆盖请求起点、暂停与续期仲裁、spec 持久化和存量边界。v11 的独立结论及验证数据仅覆盖对应版本。

## 2026-12-01 实现审查修订

Codex 主审与四位专项审查者对指纹 `2ee7f766eb67dd032eaffe3f148f2ba325d4bac91a49de3aad82cb6cbba58683` 的实现给出 `Changes required`。用户随后授权修复。Codex 在原分支处理了升级后暂停周期、恢复与手动暂停竞争、按名字刷新后的交付身份校验、存量显式恢复的延迟续期、终态 PUT、Gateway 分层、静态写入分支和回滚说明，并补了区分新旧交付和各竞态的回归断言。

修订后仍以 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358` 为 HEAD 和比较基线，39 个源码变更文件的内容指纹为 `605e34493893448f5f6151c97b8ea503b65c448da552fe14d928049f2378fd37`。该版本待独立复审。

同日状态核对确认 `worktrees/issue-1299-paused-retention` 的 HEAD 和指纹仍匹配上述修订版，未提交源码继续保留。人工验收和源码交付待完成。上游需求仍开放。[GitHub Issue #1299](https://github.com/openkruise/agents/issues/1299)

Controller 与 core 包测试通过。Controller、E2B、Sandbox CR Infra 和 Gateway 的定向并发与回归用例以 `go test -race -count=3` 通过。Python 和 JavaScript SDK 2.66.0 的本地 HTTP 验证通过，Kubernetes 后端使用 fake client。实际集群和混合版本回滚仍待验证。

## 2026-12-01 本地实现与验证

根据已批准并独立复审通过的 v11，Codex 在原源码工作树 `worktrees/issue-1299-paused-retention`、分支 `feat/e2b-paused-retention-261130` 完成实现。工作树原先干净，核验上游地址并重新获取 `upstream/master` 后，将源码快进至 `f6bd5748ba47b5cad4d6a519e57bf1ceb88d3358`。该提交是本次实现基线与 HEAD。39 个已修改或新增的源码和测试、提案文件均在此工作树。内容指纹为 `2ee7f766eb67dd032eaffe3f148f2ba325d4bac91a49de3aad82cb6cbba58683`，可在该树运行 `git ls-files -m -o --exclude-standard -z | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256` 复核。

- 标准 v2 创建、保留期 PUT、详情和列表均支持新协议。v1 创建继续忽略这个新增字段，旧 metadata 与暂停请求头继续生效。新增的 Manager 开关 `--e2b-enable-paused-retention` 默认关闭，待同一批沙箱的 Manager、Controller 和 Gateway 全部升级后启用。关闭期间仍可查询，标准保留期写请求返回 503。
- Controller 在公布暂停完成前保存本轮起算时刻和回收期限；版本条件保护回收、续期及恢复。新交付在流量或定时唤醒时切换到运行期限，旧交付沿用原唤醒行为。显式恢复的胜者在就绪后可以补足运行时间，后到者保留胜者写入的期限。PUT 的跨 Manager 缓存一致性边界见[用户决定](decision.md)。
- 运行受影响包的 `go test -count=1`，覆盖 Manager 命令与业务层、Infra 与 Sandbox CR、E2B 及模型、Claim、Gateway 的 wake/filter、Controller 及 core、运行策略、暂停保留和期限工具，共 15 个包。Controller 暂停完成与过期回收、PUT 写入途中跨期与冲突重试、Gateway 唤醒、显式恢复的并发用例另以 `-race` 重复运行。改动文件通过 gofmt 及 `git diff --check`，Controller 的 Go 依赖闭包不含 Manager 或 API 层。
- E2B `4811446c` 对应的 Python 和 JavaScript SDK 均为 2.66.0。两端实际调用本机 Go HTTP 服务，分别走原生和 `/kruise/api` 路由。验证了新旧沙箱详情和列表、运行中 PUT 保留当前运行期限、已暂停 PUT 重新起算、显式移除、显式 100 年、范围校验及旧 never-timeout。SDK 上游专项分别通过 55 和 37 项。本地服务走实际鉴权、Manager 和 Infra，使用 fake Kubernetes 客户端并预置暂停完成状态。Controller 单独运行调谐用例。集群 E2E、独立实现审查、人工验收和源码发布均待进行。

2026-11-30 通过 GitHub 回读 [#1299](https://github.com/openkruise/agents/issues/1299)，issue 为 open，当前无评论。协议与 SDK 以 [E2B 4811446](https://github.com/e2b-dev/E2B/commit/4811446c551f7d6f860043a3a079d70adb5a0301) 为取证版本。

源码核对基线为当时刷新并验证的 OpenKruise Agents `upstream/master` 提交 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。用户要求先设计时，源码工作树 `worktrees/issue-1299-paused-retention` 已从该基线创建，分支为 `feat/e2b-paused-retention-261130`。回读确认工作树干净，源码未修改。实际开始开发前重新核验上游基线。

## 设计取证

- 运行了 E2B `4811446` 的 Python 生成模型 `SandboxDetail.from_dict` 与 `ListedSandbox.from_dict`。任一保留字段缺失都会触发 `KeyError`。两个字段都显式返回 `null` 时可以解析，显式 100 年秒数与 RFC 3339 到期时间也能解析。使用的是代表当前响应形状的本地数据，未运行集群或端到端测试。
- Python 和 JS 的 `get_info()` / `getInfo()` 只有拿到响应中的 `lifecycle` 对象才向调用方公开保留期。源码基线的 `models.Sandbox` 省略了该对象。设计因此补齐标准详情中的 `lifecycle`。[Python SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/python-sdk/e2b/sandbox/sandbox_api.py#L1359-L1372) · [JS SDK](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/packages/js-sdk/src/sandbox/sandboxApi.ts#L1723-L1732)
- Kruise 的共享详情转换将暂停中和恢复中也折叠成 `paused`。实际暂停完成以 Sandbox 的 `Paused=True` 条件及相应阶段为证，暂停完成条件已有转换时间。自动回收当前按 `ShutdownTime` 发起删除，删除未带读取版本的前置条件。旧的手动暂停则在进入写入重试前计算保留期限。设计已覆盖这两个并发边界。[沙箱状态映射](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/utils/utils.go#L269-L306) · [暂停完成条件](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/core/util.go#L90-L116) · [期限删除](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1251-L1298) · [手动暂停](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L43-L75)
- 在源码基线中，手动暂停可通过旧请求头或创建时保存的策略将 `ShutdownTime` 改为暂停请求时间加有限保留期。当沙箱已开启流量唤醒且 `PauseTime` 为空，网关唤醒仍沿用该 `ShutdownTime`，控制器到期可删除已恢复运行的沙箱。`PauseTime` 非空时，网关会重置 `ShutdownTime`。这一行为在引入标准 PUT 前就已存在。结论来自源码核对。[旧暂停计时](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L128-L155) · [流量唤醒](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L200)
- 创建时只有运行到期暂停的沙箱会保存 `OnIngressTraffic.PauseTimeout`。运行到期删除的沙箱只保存绝对截止时间，随后该时间会被暂停回收期限覆盖。E2B v2 connect 省略 timeout 时使用 300 秒，已有的计时沙箱恢复下限也是 300 秒。[创建行为](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/create.go#L415-L460) · [connect 默认值](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/servers/e2b/pause_resume.go#L396-L416)
- 探针定时恢复走 Sandbox Controller 的独立路径。探针配置提供任务时间和提前量，当前定时恢复只解除暂停。流量唤醒规则中的时长不能作为探针运行时长的依据。[探针配置](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/api/v1alpha1/sandbox_types.go#L382-L410) · [探针定时恢复](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L590-L626)
- `NextResumeTime` 由任务时刻减有效 `leadTime` 得到。定时规则由池、认领或克隆在交付时落到 Sandbox 上，创建入口开关流量唤醒时只改变流量规则。认领时移除 SandboxSet 的所有者引用，滚动更新只处理未认领对象。受支持的升级操作只更新 Pod 模板。自定时唤醒引入起，提前量默认值为五分钟。结合用户确认的管理边界，现有唤醒时间与 Sandbox 自身的提前量足以还原任务时刻。[提前量计算](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L438-L505) · [认领](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/lifecycle/claim/engine.go#L1063-L1092) · [流量规则写入](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/lifecycle/claim/sandbox.go#L384-L417) · [温池滚动更新](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandboxset/rolling_update.go#L111-L127) · [升级操作](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandboxupdateops/patch.go#L142-L163)
- 2026-12-01 核对了存量交付的到期顺序。旧空闲探针暂停可将两个期限同时写成暂停保留的截止时间。旧定时恢复只解除暂停，带旧保留注解的沙箱在运行中两个期限同时到达时可先进入暂停并延长期限；一直处于暂停状态时按删除期限回收。旧网关对只有 `ShutdownTime` 的沙箱保留原值。v10 依据用户决定保留这些可观察结果，标准保留期 PUT 只更新保留策略及相关期限。[空闲暂停与定时恢复](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/auto_pause.go#L590-L655) · [到期调谐](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/controller/sandbox/sandbox_controller.go#L1195-L1275) · [流量唤醒](https://github.com/openkruise/agents/blob/02fe6e264c941e9138a74d1262dc7c3d1398cfb1/pkg/sandbox-gateway/wake/wake.go#L154-L200)
