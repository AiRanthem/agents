# E2B SDK 暂停保留期响应兼容

尽快恢复新版 E2B SDK 读取沙箱详情和列表的能力。[E2E CI](https://github.com/openkruise/agents/actions/runs/47733857992) 中，Python SDK 2.67.1 解析详情响应时因缺少 `pausedRetentionSeconds` 抛出 `KeyError`。上游详情和列表协议都要求响应包含 `pausedRetentionSeconds` 和 `expiresAt`，两个字段均允许为 `null`。[E2B OpenAPI](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L1111-L1203) · [列表协议](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L1241-L1304)

- 原生和 `/kruise/api` 的沙箱详情及列表成功响应固定返回 `"pausedRetentionSeconds": null` 和 `"expiresAt": null`。验收时用 CI 的同版本 SDK 解析响应，核对两个键均存在。
- 本次范围是响应兼容。真实保留期读回、写入和沙箱生命周期行为由[需求 8](../8-e2b-paused-retention/requirement.md)承接。

按用户指定编号登记为需求 92。现有[需求 9](../9-e2b-create-idempotency/requirement.md)的主题为创建幂等。
