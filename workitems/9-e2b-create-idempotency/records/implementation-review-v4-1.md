# 工作项 9 · v4 第一次独立实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_2b`）以 single-agent 模式独立审查，结论为 **需要修改**。主代理依据原始评审结果核实并登记。原定的 `sol_review_2` 接触了已有结论，已停止，其判断未采用。替换评审者使用干净上下文，未参与编写或修复，也未派生评审者。

## 审查对象与范围

[需求](../requirement.md) SHA-256 为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`，[v4 设计](https://github.com/AiRanthem/agents/blob/7d7b783d26a3d7e8fbdeb90660c58021a9f913c9/workitems/9-e2b-create-idempotency/spec.md) 为 `9b79abe31243f5c3b2fd50eac1e63a3c2d7637bbccc7a25052bfe1a6bf1a8218`。源码目录为 `worktrees/9-e2b-create-idempotency`，基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存为空，38 个修改和 12 个新文件，内容指纹为 `a358885826c1fc396b347b98210fc93dc44461a811539c660ec8386b208192d6`。计算命令见[上下文](../context.md)。

审查者检查全量改动、生命周期及异常、日志与权限、配置、分层、升级和测试断言，核对[上游接口](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)中的 Header、error_code、409 和 422。v4 的标签筛选及 400 规则符合[用户决定](../decision.md)。网络策略已由基线 Manager 编排。保留期内只查询该轮、按当前状态重建成功结果属于批准的兼容性差异。以上判断仅用于实现评审，v4 单独设计评审仍待进行。

## 发现与主代理处理

1. **高 · 调试日志可能泄露 key。** `cmd/sandbox-manager/main.go` 的 logger 承接了 client-go 的请求和响应日志。client-go v0.37.2 的 `rest/request.go` 在 V(8) 输出对象体，新 Lease 含原文。业务层脱敏无法覆盖此路径。已在 Manager 日志入口去掉请求和响应体转储，验证带字段子 logger、普通诊断保留和敏感值缺失。
2. **高 · 参数摘要可能与实际策略不符。** `pkg/servers/e2b/create_digest.go` 按通用 JSON 对象排序，但策略结构体解析时 `rules`、`Rules` 可依顺序更新同一字段。交换顺序可能改变策略却命中原摘要。相反，缺省和显式 null 的 egressProxy 本应等价。已让摘要与策略处理共用带类型的解码，补测两类情况。
3. **高 · 删除后的重试分类。** `pkg/sandbox-manager/delivery.go` 可从旧缓存返回本地已接受删除的实例。`infra/sandboxcr/traffic_token.go` 在已观察过的实例消失而路由仍在时可能轮询至 503。已记录本地接受删除的 UID，并查询共享路由的删除及替换证据。签发前后遇到健康缓存中确已消失的实例按 75 秒规则处理。显式令牌刷新保留原等待逻辑。跨副本仍受消息和 informer 传播延迟影响。
4. **中 · 单次存储操作可拖住创建或回收。** `create_lease.go` 的占用早于交付超时，回收循环也缺少逐次删除预算。已为占用和每次删除分别设置 5 秒上限，继承更短的上层期限。虚拟时钟用例验证写入超时不给创建权，单项删除超时后可以处理下一项。
5. **中 · 超长策略先解析后限长。** 摘要计算早于原有 profile 校验，原通用解析会先展开超过 32 KiB 的 JSON。共用解码已把长度检查放在解析前。非法输入保留原有校验路径，不与正常策略等同。
6. **中 · 筛选验证不完整。** 原测试以模拟缓存验证规则，未贯通 HTTP 状态、配额与真实过滤。扩展 E2B 用例，检查带 key 与无 key 的热领取和 Clone 均在出界时返回 400，配额次数及 Sandbox 保持不变。另用 envtest 和生产缓存配置验证真实 Sandbox CR 的轮次索引、待交付回收及范围隔离。补充滚动升级窗口、来源可见性及目标标签说明。基线中自建快照未自动复制普通标签的问题保持原状。
7. **低 · Clone 专用回调暴露到公共契约。** 已把 `infra.CloneSandboxOptions.BeforeBind` 收回 sandboxcr 内部，保留原单次 Clone 函数入口和共享 Claim 引擎所需的钩子。

## 证据与限制

评审者对原快照执行 `git diff --check`、变更文件 `gofmt -l` 和 `go test -p 1 -count=1 -run …` 定向验证（cmd/sandbox-manager、cache、lifecycle/claim、sandbox-manager、sandboxcr、E2B，会话 40172、输出 3db5a3），均通过。复用相同快照的 envtest 定向结果（会话 15078、输出 4ccd12）。发现基于调用链、边界及断言核查。上述修正和新增测试由主代理在评审后完成，后续快照的验证另见上下文。真实部署的双副本 Sandbox informer、初始化和挂载阻塞、RBAC 及升级仍待现场验证。
