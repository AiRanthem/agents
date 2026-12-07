# 需求 9 正式设计 v1 独立评审

## 结论与独立性

2026-12-04，Qoder 在本轮独立只读会话中完成评审，结论为 **pass**：在所核查范围内未发现阻塞问题。设计作者为用户与 Codex；本轮评审会话未参与任何版本的实质设计或修改。Explore 子代理仅定位源码，评审判断由主会话完成，不构成另一份独立评审。不声称跨模型评审。

用户已批准正式设计 v1，依据见[v1 设计决定](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/decision.md)。用户随后明确要求将本轮结果写回记录、更新为可实现状态并提交推送。此次登记保持设计正文、版本及作者不变。

## 评审对象

- [原始需求](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/requirement.md)：SHA-256 `27f48e7d33b3c3b5bf37c0a48f746f438f1d41987b43b6fc9d6934ba19def3cb`。
- [正式设计 v1](https://github.com/AiRanthem/agents/blob/9037fa77c8fe1add7bb547fc88f6ecadac081abe/workitems/9-e2b-create-idempotency/spec.md)：SHA-256 `63ad3ff3b1ffc69912dd5945ea14103dbdd45ca16e1e211920c28da069db4318`。
- 批准决定：评审时 `decision.md` 的 SHA-256 为 `703b6f4a58b8eaa34388c3486535a9115d7b8f96e8483a1b5cfac0b623410c52`；本次仅追加评审登记事实，不改变设计决定。
- 原始来源：[Issue #1129](https://github.com/openkruise/agents/issues/1129)，已读取正文；核对 E2B OpenAPI 提交 `ee355b765ac0e884fbeaa69e4b44f4c7c58ed6b1` 的 Header 和错误协议。
- OpenKruise Agents 源码基线：`e607a483c021fbb2ae4249743f13c07065a0a10f`。读取基线工作树 `worktrees/issue-1299-retention-readback`；评审期间出现其他任务的暂停保留期修改，已用 `git diff` 和该提交的 `git show` 核对，未纳入本次判断。

## 核查结果

已对照项目与源码指令，核查原生及 Kruise 创建路由、普通团队与 API key ID 权限、参数匹配、Record 原子占用、Claim/Clone 内部重试、配额与失败清理、Sandbox 身份和可见性、envd 与 Gateway 令牌、未知结果映射、保护期和容量回收。API、Manager、Infra 职责与现有创建流程可以兼容。

以下是实现约束及验证重点，不是新增设计阻塞：

- 设计第 50 行要求同名新轮不能返回旧轮实例。Record 回收后同名重建时，缓存旧 Record 不能作为当前轮的权威证明；实现须验证当前 `recordID` 的一致性。若新增 `APIReader.Get`，须按仓库规则取得用户批准。
- 设计第 34 行只在确认原 Sandbox 已删除时返回 404。缓存未命中、实例不可见、重启或观察失败不能直接认定删除；证据不足时按进行中、结果未知或后端不可用处理。

原始响应不重放、容量淘汰结束保护，以及后处理完成前沿用现有资源可见性，均为已批准的限制，不作为本轮阻塞问题。

## 验证与边界

本轮执行了文档与源码静态核查、Git 基线和差异核对、设计指纹核验，以及原始 Issue、协议和 Kubernetes informer 一致性资料查证。未运行实现测试、集群测试或人工验收；本项尚无源码实现。

本轮 pass 仅支持上述设计及源码基线下的可实现状态。它不授权源码实施或发布，也不替代独立实现评审、人工验收和交付。后续源码基线变化时，须核对设计适用性并复核受影响范围。
