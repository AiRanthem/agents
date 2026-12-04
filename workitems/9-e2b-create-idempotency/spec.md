# E2B Sandbox 创建幂等 · v4 讨论稿

## 调用方看到的行为

业务方为一次逻辑创建选一个 key。例如，Python 调用 `Sandbox.create(template="base", idempotency_key="order-42")` 后连接断开，再次调用时传入相同参数和 key。请求可落到另一台 manager，保护期内同团队只有一次创建获得执行权。普通 `Sandbox.create(template="base")` 继续走现有创建流程。[SDK 调用](https://github.com/e2b-dev/E2B/blob/ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1/packages/python-sdk/e2b/sandbox_sync/main.py#L167-L204)

`POST /sandboxes`、`POST /v2/sandboxes` 及两者的 `/kruise/api` 别名共享此约定。API 层执行原有的就绪检查和鉴权，从 HTTP Header 读取唯一的 `Idempotency-Key` 值。非法值（包括空串、多值、超出 1～255 字符、含小写 ASCII 字母、数字和连字符以外的字符）返回 400。

**已确定的权限。** 按规范团队名和 key 去重。能重放结果的是首次创建使用的 API key ID。同一团队内其他有效凭据命中记录一律返回 403，不暴露参数差异、Sandbox 信息或令牌。不同团队可以独立使用相同字符串。团队名取自当前鉴权结果，包括系统既有的匿名和旧凭据归属规则。

## 从 API 到 SandboxClaim

1. **API 层**对带 Header 的请求先通过 Manager 查询幂等创建信息。查到记录时先核对归属，再检查创建参数，最后按状态构造 E2B 响应。查询在依赖模板、检查点当前存在性的分支之前，以便模板变更后仍能识别旧请求。仅在查无记录时尝试幂等创建。发起者等待本次创建的业务结果；创建了 Claim 对象本身不足以返回 201。
2. **Manager 层**在 `ClaimSandboxOptions` 引入可选、中立的 `IdempotencyPolicy`，包含 `Key`、`Team`、保护期限。调用方身份沿用现有的 owner 输入，保护期限由服务端策略提供。Manager 负责创建用例、配额和 Sandbox ID，向下调用 Infra 的两项标准能力：获取幂等创建信息、幂等创建。查询结果表达中立状态，成功时提供对应的 `infra.Sandbox`；非成功情况提供足以区分未找到、非所有者、参数冲突、进行中、已知失败和结果未知的信息。HTTP Header、状态码和 E2B 响应模型留在 API 层。
3. **sandboxcr Infra** 用团队与 key 稳定定位同一份、单副本的 SandboxClaim。定位与模板和凭据 ID 无关，否则换模板或凭据会绕过去重；还须覆盖 admin 能看到多个模板命名空间的情形。将创建参数的确定性摘要写到 Claim 自身的 metadata annotation，连同受信的首次 owner 标识，在创建对象时一并确立。摘要覆盖会改变创建行为的调用参数及扩展，排除追踪 ID、路径别名、每次生成的 token、ID、时间和 Manager 注入的回调。等价的 JSON 对象键排列得到同一摘要。原始凭据不用于命名。
4. **并发裁决**由 Kubernetes 的同名 Create 完成。两台 manager 即使同时查无记录，也仅一台能创建该 Claim。另一台收到分类错误，可重新查询胜出的记录，再按 owner、摘要、状态返回结果。创建返回超时或重复名后缓存暂不可见时，不得改名、直接 Claim、盲报成功或据此判为参数冲突。每轮结果须绑定同一 Claim UID，过期后的同名新对象属于新一轮。
5. **保护期限**交给 Claim TTL，重试不刷新它。现有 `spec.ttlAfterCompleted` 从 `status.completionTime` 起算，清理只删除 Claim，已交付的 Sandbox 可继续运行。按现有机制，执行期间一直占用 key，终态至少再保护指定时长，旧 Claim 实际清理后才可重新创建。建议采用这一语义；具体时长待定。它与从首次占用起精确到期的窗口有可观察差异，控制器延迟清理也会延后 key 可复用的时间。

## 状态与 HTTP 响应

| 在归属允许后观察到的事实 | API 行为 |
| --- | --- |
| 原参数与本次不同 | 409，`idempotency_request_mismatch`，`Should-Retry: false` |
| 请求匹配，创建仍在预期响应期内且没有最终结果 | 409，`idempotency_in_progress`，`Should-Retry: true` |
| 请求匹配，没有最终结果且预期响应期限已过或无法确定 | 422，`idempotency_outcome_unknown`，`Should-Retry: false`，保留占用 |
| 已记录首次成功响应，对应 Sandbox 仍存在 | 返回首次的 201 和完整响应体。暂停的 Sandbox 仍然存在。 |
| 已确认首次交付成功且该实例已删除 | 同一 owner、相同参数的重试返回 404 和明确的删除说明，设置 `Should-Retry: false`。保留原 Claim 和保护期限。 |
| 已记录首次业务错误 | 返回首次的错误状态码和响应体，保护期内不再分配 Sandbox。 |
| 暂时读不到可靠状态 | 区分后端不可用和业务结果未知；不能以读失败判定 key 可用。 |

Claim 的初始空状态和 Claiming 表示控制器尚在处理。Completed 还包含模板不存在、校验失败和领取超时。必须联合 Conditions、领取数量和本次绑定判断，领取成功还须区分 API 后续操作是否完成。已知领取失败与“服务端是否已产生副作用无法确定”需要不同结果。预期响应期限、Claim 执行期限、幂等保护期限和 Sandbox 自身的生命周期分别控制不同事件。

## 定稿前要解决的差异

**删除后的重试。** 本版采用用户提出的本地兼容差异作为候选：首次交付成功且原实例已确认删除时，在保护期内向原 owner 的匹配重试返回 404。沿用现有错误体，`message` 说明原 Sandbox 已删除、幂等 key 仍受保护，立即新建请用新 key。重试不触发创建或延长保护期。须能将本轮 Claim 与首次交付的具体实例关联；缓存暂未同步、读取失败或状态未知均不足以宣告删除。首次业务失败后的清理仍按原失败处理。上游在此场景重放已保存的 201。[上游重放逻辑](https://github.com/e2b-dev/infra/blob/6820fbe2cb7a22bc1f44b0cc1743d71828431191/packages/api/internal/middleware/idempotency/executor.go#L98-L124)

API 的最终结果须在各副本间可取回，与该次 Claim 身份绑定，按首次 owner 和保护期限控制访问，令牌按凭据保护。现有 Claim status 只有领取信息，重读 Sandbox 也无法恢复首次流量令牌。领取完成后若网络策略创建失败并触发清理，API 应重放已记录的首次 500。待设计的是如何保存和取回这些结果，以及如何可靠识别原实例已删除。

**模板领取与检查点克隆。** 同一个 E2B 路由既接受模板，也接受检查点。当前 SandboxClaim 的来源是同命名空间的 SandboxSet，无法表达 Clone。用户已指定模板领取路径。检查点带 key 的合同仍待确定：若要求完整覆盖，需另定针对 Clone 的幂等能力；若首版仅覆盖模板，建议对带 key 的检查点请求显式返回 4xx，无 Header 的 Clone 保持现状。

**成功交付与身份。** Controller 当前按 Claim UID 登记 Sandbox owner 并用该 UID 统计已领取实例。Manager/E2B 则按 API key ID 鉴权、记配额与释放配额。要让 A 成功能访问、B 不能取回且重试不重复扣费，必须能独立关联本次 Claim 与交付 owner。现有 Manager 负责短 ID 分配、配额以及路由同步，Controller 独立于 Manager；现行直接领取的调用期回调不能原样放入 CR。普通 Kubernetes SandboxClaim 的归属和行为须保留。具体承接范围需连同首次流量令牌、网络策略和创建选项一起验证。

## 验收场景

- 同 key 两个并发请求经不同入口或副本，最多创建一份 Claim；输掉竞争的请求按胜出记录返回。不同模板得到参数冲突，非首次 owner 得到 403。
- 首次 201 已记录，随后删除 Sandbox。同一 owner 在保护期内用原 key 和原参数重试，收到 404，错误明确说明该 key 仍受保护，原 Sandbox 已删除；集群中没有新增实例。模板变更或客户端断连也不触发第二次领取。
- 一份 Claim 以失败原因 Completed，或已领取但网络策略失败，均不能因 Completed 返回 201。成功时 A 能按原 Sandbox ID 访问，原有配额和授权仍有效。
- Claim TTL 清理后，原 Sandbox 的生命周期独立，同一 key 可用于新创建。
