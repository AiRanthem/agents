# 工作项 9 · v4 第四次实现审查与隔离限制

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_5`）以 single-agent 模式只读审查，结论为 **需要修改**。评审者未参与实现、修改或再次委派。在形成三条发现后，协作状态工具意外展示了历史评审结论。此轮仅保留可由源码、回归用例独立验证的证据，不作为独立通过记录。后续评审使用新上下文并排除该工具。

## 对象与覆盖

管理版本 `1c48e00` 及本地 v4。需求和设计 SHA-256 分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5` 和 `9b79abe31243f5c3b2fd50eac1e63a3c2d7637bbccc7a25052bfe1a6bf1a8218`。源码目录 `worktrees/9-e2b-create-idempotency`，基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存空，46 个修改和 13 个新文件，首尾内容指纹 `1773445814d758f3c636c023f37c84ef37300c839cb4e89ec69c0da276582a28`。核对全量变更、四个入口、身份与摘要、Lease 占用和回收、冷热 Claim 和 Clone、网络及存储后处理、可见性、条件写入、JWT、配额、部署前置、升级及[上游接口](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)兼容约定。

## 发现及主代理处理

1. **高 · 原地更新的就绪门槛不一致。** `pkg/cache/tasks.go` 要求 Controller 已观察到新 generation。原地更新开始时旧 Ready 和 Pod IP 仍可见，`sandboxcr/delivery.go` 的简化判断会在 75 秒后错误返回 422。已共用实际等待条件。绑定时只对带 key 且会等待就绪的尝试记录等待要求，随完成写入清除。普通热领取跳过等待，避免仅因版本更新误判。
2. **中 · JWT 重验后使用更早的实例信息。** `pkg/sandbox-manager/delivery.go` 在签发前保存 Sandbox。若签发期间同 UID 的实例暂停，最终校验会通过，返回信息可能仍为 Running。已使用最后通过校验的实例重建响应。新增测试在签发期间暂停并更新元数据。
3. **中 · 重复删除通知延长 UID 删除记录。** `pkg/proxy/routes.go` 对每条 Dead 通知重置 10 分钟期限，与共享路由删除水位的固定保留期不一致。已移除代理侧缓存，在共享 Store 内按对象及 UID 保存首次截止时间，与既有清理周期一致。版本排序和同名替换语义保留。虚拟时钟测试在第 9 分钟重复通知，验证第 10 分钟后旧证据失效。

## 验证与限制

评审者定向运行 cache、claim、sandboxroute 的变更测试（34251，96749d），并执行 `git diff --check` 和变更的 Go 文件 `gofmt -l`，均通过。复用同快照 6 包测试（75955，caf24a）、4 包定向 race（53646，724688）、build、vet 和 lint（23672，6c420f）。lint 仍有 10 条基线告警。排除 config 目录及现场 E2E。主代理随后执行以下命令，修正前 3 项均复现（94516，2daeb9），修正后均通过（78614，680238）。

```sh
go test -p 1 -count=1 -run '^Test(RecoverCreateReadinessAfterUnknownWindow|RecoverCreateUsesFinalTokenObservation|RepeatedPeerDeleteDoesNotExtendRecoveryFence)$' ./pkg/sandbox-manager ./pkg/proxy
```
