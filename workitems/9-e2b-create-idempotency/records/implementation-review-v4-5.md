# 工作项 9 · v4 第五次实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_6`）按 single-agent 模式独立只读评审，结论为 **需要修改**。未参与实现、修复或再次委派，输入限原始合同、指令、源码与验证证据。

## 对象与覆盖

项目基线 `1c48e00`，需求和用户批准的 v4 设计指纹分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`9b79abe31243f5c3b2fd50eac1e63a3c2d7637bbccc7a25052bfe1a6bf1a8218`。源码目录 `worktrees/9-e2b-create-idempotency`，基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存空，46 个修改、13 个新文件，首尾内容指纹均为 `89ca63db6ab4c98fc526cadee3449a64a2a815eb36b2704f7e9e90615d964f8b`。

评审者覆盖完整差异及调用、测试断言、多副本 Lease 占用、身份隔离、标签筛选、Claim 与 Clone 交付顺序、可见性、JWT、回收竞态、热配置、升级与代码质量。对照[上游协议](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)以及 v4 批准的筛选 400、按当前状态重建响应和保留期只查询约定。基线已具备网络策略下沉。排除 config 目录和 E2E 编排。

## 发现和主代理处理

1. **高 · 显式 null 规则和缺省规则摘要相同。** `pkg/inlinepolicy/decode.go` 把字符串 `"null"` 解为 nil 切片，摘要与缺省值相同。常规创建拒绝该值，同 key 重试却可能在校验前返回原交付的 201。已采纳，非空数组检查移到共用解码，保留调用方原始错误语义。主代理新增摘要与双副本 HTTP 用例，修正前均失败（77559，0c936c），修正后均通过（38067，05317d），明确断言 409、`idempotency_request_mismatch` 和 `Should-Retry: false`。
2. **中 · 存储的等待要求无法证明进程仍在执行。** `infra/sandboxcr/delivery.go` 中的等待标记随绑定写入。若 Manager 退出或本次等待已超时，遗留未就绪实例与真实等待的观察可以相同。`pkg/sandbox-manager/delivery.go` 在 75 秒后仍可能返回 409，持续到总交付期限。需区分可证实的执行状态与遗留实例，保留原 Lease。该口径影响不同副本给客户端的重试建议。

## 证据与限制

评审者检查暂存、差异和 Go 格式，均通过。两项发现来自静态调用链分析。主代理执行相关包常规测试（17070，6a7df9）并在最终快照复跑测试期间补齐输入的冷启动用例（34081，46cda8），定向 race（46155，4d0483）、构建、vet 均通过。lint 仍有 10 条基线告警。尚未运行业务集群 E2E 或部署。
