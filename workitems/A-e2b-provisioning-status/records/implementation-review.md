# 工作项 A 实现独立评审

2026-12-08，独立只读评审者 `item_a_impl_review` 完成评审。该评审者未参与本次实现与自测；用户于同日授权安排本次评审。评审模式为 `single-agent`，工作流为 `review-implementation`，全程只读，未修改、创建或删除任何文件，未提交或推送。项目操作者仅登记评审者返回的结果，不把评审结论写成用户决定。

**结论为 pass。** 未发现阻塞、高或中级别问题。发现 2 条低级别、非阻塞的测试精度建议，均已在评审后采纳（见「评审后修正」）。本结论只覆盖下述稳定目标，不构成人工验收、源码发布或合入授权。

## 评审目标

| 项目 | 值 |
| --- | --- |
| 源码 worktree | `worktrees/A-e2b-provisioning-status` |
| 分支 | `fix/e2b-provisioning-status-261208` |
| 比较基线 | `3008a6bf83a25f255930c85fe49e0641a8ee5295`（= 上游 `master`，也是 `HEAD`） |
| 变更状态 | 未提交，全部改动在工作树中，无未跟踪文件 |
| 评审时 diff 指纹（`git diff \| shasum -a 256`） | `3c844e4dc97d4ed3057741a73b6802890015b520eec3923f415cc0eb2b9352ca` |
| 评审时 diff 规模 | 8 个文件，+137 / −9 |
| 契约 | `requirement.md`、`spec.md`（design_version 2）、`decision.md` |

评审者按要求未读取历史设计评审报告与项目状态文件，只依据原始证据与实际代码形成结论。

## 评审者实际执行的检查

| 命令 | 退出码 | 结果 |
| --- | --- | --- |
| `go vet ./pkg/sandbox-manager/... ./pkg/servers/e2b/...` | 0 | 无输出 |
| `go build ./...` | 0 | 全仓编译通过 |
| `go test ./pkg/sandbox-manager/... -count=1` | 0 | 全部通过 |
| `go test ./pkg/servers/e2b/... -count=1 -p 1` | 0 | 全部通过 |
| `go test ./pkg/sandbox-manager/... ./pkg/servers/e2b/... -count=1 -race -p 1` | 0 | 全部通过 |
| 定向 `-run` 复跑受影响用例（`-v`） | 0 | 全部子用例通过 |
| `gofmt -l`（8 个改动文件） | 0 | 空列表 |

评审者另外抓取上游 `e2b-dev/E2B` 的 `spec/openapi.yml`（2026-12-08），确认 connect、v2 connect、resume、snapshots、network 声明 409，`/timeout` 不声明 409，与设计 v2 的表格一致。

## 发现

### 低｜`pkg/servers/e2b/timeout_test.go` 新增 `provisioning` 用例只断言状态码

该端点把非 404 一律转 500，查找冲突（409→500）与后端故障（500）都产生 500，用例单独无法区分两者。契约当时由 `TestConnectSandboxProvisioningClaimedSandbox`（断言 409）与 `pkg/sandbox-manager/api_test.go`（断言 `ErrorConflict`）共同锁定，因此不是缺陷。建议为该用例补消息断言。

### 低｜`TestReservedFailedProvisioningSandboxKeepsNotFound` 只断言状态码

评审者逐路径静态推导确认 connect、timeout、Describe 的消息与基线逐字相同，Delete 仍把 404 当成功返回 204 且不删除，结论正确，但测试没有锁定消息。建议为 connect／timeout 断言含 `is not healthy`，为 Describe 断言含 `sandbox not found`。

### 未发现

阻塞、高、中级别问题：未发现。

## 契约覆盖结论

- 六个接口在目标状态下返回 409，timeout 返回 500，原生路径与 `/kruise/api` 别名行为一致。
- 「保持不变的结果」逐条未被破坏：真实不存在、他人拥有、`dead`／`expired`／`creating`／`available`、保留失败、鉴权中间件未命中仍为 404；读取不明与 ID 冲突仍为 500；Pause／Describe／Delete／List 不变；Delete 的 404→204 转换不变；响应体字段不变；错误消息格式不变。
- 归属校验仍先于状态分类，无归属或保留标记泄漏。
- 非目标全部遵守：不在服务端等待就绪、不改 `creating` 可见性、不新增端点或响应字段、不改 Manager 缓存读取与生命周期编排、不新增指标。
- 分层：Manager 不读后端标签，失败保留判定留在 `sandboxcr`，通过只返回 bool 的中性能力向上暴露；API 层只做状态映射；`pkg/sandbox-manager` 未新增对 `pkg/servers` 或 `pkg/features` 的依赖。
- 兼容：全仓只有 `sandboxcr.Sandbox` 实现 `infra.Sandbox`；`GetSandbox` 带非空期望集合的生产调用方只有 `pkg/servers/e2b/sandbox.go`，`traffic_token.go` 传 `nil` 不进入拒绝分支；`getSandboxErrorCode` 其余映射未变。

## 观察（不作为发现）

- v2 connect、snapshots、network、browser `json/version` 没有直接的 provisioning 测试；评审者核实六个调用点都使用 `getSandboxOfUser(ctx, id, liveSandboxStates)` 并原样返回错误，行为由构造保证一致。
- `managererrors.Error.Error()` 在消息前加错误码前缀，409 响应的 `message` 由 `BadRequest:` 变为 `Conflict:`；设计要求保留的 `sandbox <id> is not healthy (state <state>, reason <reason>)` 子串完整保留。
- `pkg/servers/e2b/sandbox.go` 中 API 层既有的失败保留标签读取属基线行为，非本次引入。
- `pkg/sandbox-manager/api_test.go` 中 `Get failed pod should return error` 用例名早于本次改动，实际描述的是未带保留失败标签的 provisioning 沙箱。

## 评审者未验证项

- 未运行全仓 `pkg/...` 测试、`make test` 或 `make lint`。
- 未通过实际改源码复现变异验证，结论基于静态路径推导；与实现者报告的变异验证结论一致。
- 未对真实 E2B Python SDK 验证异常映射。
- 未运行 E2E 测试。
- 未找到「已过期沙箱调用 connect 返回 404」的直接测试，结论来自共享路径推导加 dead／creating 的既有回归测试。
- 上游 `openapi.yml` 状态码核验基于 2026-12-08 的抓取结果。

## 评审后修正

实现者在评审后采纳两条低级别建议，并顺带把 Manager 用例名改为与新预期一致：

- `pkg/servers/e2b/timeout_test.go`：`TestSetTimeout` 表新增 `expectMessage` 字段，`provisioning` 用例断言消息含 `is not healthy`。
- `pkg/servers/e2b/services_test.go`：`TestReservedFailedProvisioningSandboxKeepsNotFound` 表新增 `expectMessage`，connect／timeout 断言 `is not healthy`，Describe 断言 `sandbox not found`。
- `pkg/sandbox-manager/api_test.go`：`Get failed pod should return error` 更名为 `Get failed pod should return conflict`。

修正只增加测试断言与用例命名，不改生产代码，不改变已评审的契约行为。修正后实现者重新执行 `gofmt`、`go vet`、两个包的完整测试与 `-race -p 1` 运行；最终状态指纹为 `453377cca62a086623dc144c5f2eae2220e5dab2464b186cfeb7cfaf3586edb7`（8 个文件，+148 / −10）。该修正未经独立复审。

## 登记说明（项目操作者，2026-12-08）

本报告的 `pass` 结论只覆盖评审时的 8 文件改动（`+137 / −9`，指纹 `3c844e4dc97d4ed3057741a73b6802890015b520eec3923f415cc0eb2b9352ca`）和评审后修正的 8 文件状态（`+148 / −10`，指纹 `453377cca62a086623dc144c5f2eae2220e5dab2464b186cfeb7cfaf3586edb7`）。

用户随后敲定的最终实现为 10 个文件、`+204 / −26`，指纹 `07f0ecef340f64a832f609381bb494c6b7380c3703aafd846dd1288b42f33a72`。最终实现包含本报告未评审的改动：

- `pkg/sandbox-manager/infra/sandboxcr/infra.go`：失败保留沙箱在查找层返回确定性未命中。
- `pkg/sandbox-manager/infra/sandboxcr/route_source.go`：失败保留沙箱产生权威路由删除事件。
- `pkg/servers/e2b/sandbox.go`：删除 API 层的失败保留标签检查。

因此本报告「分层」一节中"通过只返回 bool 的中性能力向上暴露"的描述对应已被取代的实现。最终实现未经独立评审；2026-12-09 由 Qoder 完成一次非独立代码评审，当前设计见 [spec.md](../spec.md) v4。
