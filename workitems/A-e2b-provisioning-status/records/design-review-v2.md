# 工作项 A 正式设计 v2 独立复审

2026-12-08，新独立只读评审者 `item_a_v2_review` 完成复审。该评审者未参与 v1 设计、v1 评审或 v2 修订；用户明确授权安排本次复审。项目操作者仅登记评审者返回的结果，不声明其模型身份，也不把评审结果写成用户决定。

**结论为 Independent review passed。** 未发现阻塞问题，也未发现新的低优先级问题。v1 的一个阻塞发现和两个文档发现均已解决。本结论只覆盖下列固定候选，不构成实施授权、源码实现审查或人工验收。

## v1 发现复核

### 失败保留的 provisioning 沙箱保持既有结果

v2 在归属校验后的状态拒绝分支中优先识别失败保留标签：带 `agents.kruise.io/reserved-failed-sandbox=true` 的对象继续返回 `ErrorBadRequest`，只有未标记失败保留的 `provisioning` 才返回 `ErrorConflict`。[v2 状态分类](https://github.com/AiRanthem/agents/blob/465de5c4e52ebb86d2f03f1501bab14cd17794c4/workitems/A-e2b-provisioning-status/spec.md#状态判定的归属)

对已认领、属于调用方、带失败保留标签且处于 `Running + Ready=False` 的对象，按 v2 和基线源码逐路径推导：

- connect 继续得到 404，timeout 保留该 404，不再出现 v1 的 409／500 回归。
- Describe 和 Delete 的状态集合放行 `provisioning`，因此仍进入 API 既有标签检查；Describe 返回 404，Delete 把该 404 转为 204。Pause 同样保持原路径，List 不经过该 Manager 查询。[lookup 与标签检查](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/sandbox.go#L57-L104) · [Describe 与 Delete](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/services.go#L35-L110)
- 未标记失败保留的 `provisioning` 仍按设计在 v1/v2 connect、resume、snapshot、network、browser 上返回 409，timeout 按既有规则转为 500。[timeout 映射](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/servers/e2b/timeout.go#L35-L47)
- 归属检查仍早于失败保留和状态分类。真实不存在、其他所有者、`dead`、`expired`、`creating`、`available`、读取不明及 ID 冲突的分类不变，不新增状态、原因或保留标记泄漏。[Manager 校验顺序](https://github.com/openkruise/agents/blob/3008a6bf83a25f255930c85fe49e0641a8ee5295/pkg/sandbox-manager/api.go#L226-L263)

Manager 只作协议无关的领域错误分类，HTTP 状态映射仍由 API 层负责。现有 `infra.Sandbox.GetLabels()` 已提供判断所需数据，不需要新增后端读取或 API 依赖。v2 验收直接覆盖失败保留组合下的 connect、timeout、Describe 和 Delete，能够捕获 v1 反例。

### 两项文档表述与上游证据一致

- v2 改用固定 OpenAPI 中实际存在的通用 `Conflict` 响应，不再引用无法核验的 pausing／killing 示例。[通用 409 响应](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/spec/openapi.yml#L388-L418)
- v2 将默认不重试限定为“不带 `Should-Retry` 的 409”。固定 SDK 的默认集合为 429、502、503、504，而 `Should-Retry: true` 可授权其他状态码重试，修订后的表述与实现一致。[重试实现](https://github.com/e2b-dev/E2B/blob/9577e02ec2bd0ef5f438a151f812a7d04bbc36e3/packages/python-sdk/e2b/retry.py#L63-L83)

## 覆盖与验证

评审者阅读了原始 Issue #296、需求、决定、v1 评审、v1 至 v2 实际 diff 和完整 v2 设计。未变更路径保留 v1 的有效覆盖，本轮重新检查失败保留优先级及受影响交互，包括：

- `Manager.GetSandbox` 和 `getSandboxOfUser` 的全部生产调用方。
- v1/v2 connect、resume、timeout、snapshot、network、browser、Pause、Describe、Delete、List，以及原生和 `/kruise/api` 别名。
- 状态推导、失败保留标签写入、恢复窗口和首发恢复请求的 Ready 等待。
- 固定 E2B OpenAPI 的 409／500 声明，以及同步、异步 Python SDK 的 404 特判、通用 409 映射、503 异常层级、默认重试和 `Should-Retry` 行为。

实际检查包括文档 SHA-256 核验、指定提交间 diff、静态调用链和固定规范／SDK 核查。评审者报告 19 个相关 Agents 快照文件均与固定源码提交逐字节一致；项目操作者在登记前再次确认候选提交和两个文档指纹未变。

未运行 Go 测试、SDK 运行时回放或真实集群恢复实验，未重新核验历史 SDK 2.25.0 及更早版本。这些未验证项不影响本次静态设计结论。评审者未修改或创建任何文件。

| 审查对象 | 核验标识 |
| --- | --- |
| 项目候选提交 | `465de5c4e52ebb86d2f03f1501bab14cd17794c4` |
| `spec.md` v2 SHA-256 | `501fd0c97baef0c37a5a42f44ddb31cc7109f5d4374253da2e2713cdfc7ef53e` |
| `requirement.md` SHA-256 | `67bca1ebf00186b51410239125b762bce272f3f917f77fd74045d500028e94a3` |
| Agents 源码基线 | `3008a6bf83a25f255930c85fe49e0641a8ee5295` |
| E2B OpenAPI 与 Python SDK 基线 | `9577e02ec2bd0ef5f438a151f812a7d04bbc36e3` |

本次用户授权覆盖独立复审及其结果登记，不包含登记 `implementable`、源码实施、发布或人工验收。可实现状态另待用户授权。
