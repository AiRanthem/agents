# 工作项 9 · v3 第二次独立实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_1`）以 single-agent 模式给出 **需要修改**。审查者使用独立上下文，未参与实现或修复，没有派生评审者。主代理核对证据并登记。结论针对 v3，用户随后批准的标签筛选决定见[当前决定](../decision.md)。

## 发现和处理

1. **高 · 筛选部署增加了未经 v3 明确批准的 400。** `infra/sandboxcr/delivery.go` 的 `prepareDelivery` 要求待交付和已交付标签都匹配。热领取改写普通标签、Clone 从空标签初始化时，原本可写入的请求（包括无 key）会被拒绝。基线的等待和刷新可能在缓存未命中后按名读取。新增限制保护可见性，但改变了旧调用。主代理接受此项，用户已明确接受在 Sandbox 写入前返回 400，保留隔离，并要求说明升级影响。已写入 v4 及源码 proposal。
2. **高 · 重试签发 JWT 时原实例消失，可能返回错误的 409 或 503。** `pkg/sandbox-manager/delivery.go` 把签发冲突统一视为创建中。`infra/sandboxcr/traffic_token.go` 将 UID 变化归为服务不可用。若索引查询后观察到删除或替换，已到 75 秒仍应返回 422。原有 UID 校验保护了凭据，没有满足新增的结果分类。主代理接受，新增签发前删除和替换用例，修正前四个子例中三个失败。修正后使用本轮的时间窗口，保留显式刷新令牌的错误分类和实际签发故障的服务错误。
3. **中 · 完成写入因缓存延迟重复使用冲突版本。** `infra/sandboxcr/delivery.go` 的固定次数退避可能在 informer 观察到普通状态更新前耗尽，留下待交付实例。原删除竞态测试没有模拟延迟。主代理接受，以虚拟时钟模拟一秒延迟复现。修正后在本次创建预算内等待更新版本，收到新版本才重试，仍检查 UID、轮次、待交付和删除状态。
4. **中 · 两个时长配置被当作一个原子更新。** `pkg/servers/e2b/core.go` 将两个独立键注册为同一组件，任一非法值都会阻止另一有效更新，违反 `pkg/configreload/controller.go` 的组件约定。主代理接受并拆分注册，改用实际 dispatcher 验证两个方向的独立生效和恢复默认。

## 目标和覆盖

管理基线 `b425d57`，需求及设计 v3 指纹分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`37035f2c7b0350060bda552ddffe3d9ab4820220236da3b3cf9b6e258cf97ff1`。源码 `worktrees/9-e2b-create-idempotency` 的比较基线与 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`。暂存区为空，37 个已修改、12 个新文件，首尾内容指纹均为 `91eab3e6a810725f8e564d3a6b5edbfbd23d2340215eb51521caa9f4293029d4`。评审者检查了完整变更、入口与身份隔离、摘要、Lease、Claim 和 Clone、网络策略、可见性、条件写入和回收、主副本、配额、热配置、分层与测试断言，并核对[上游接口](https://github.com/e2b-dev/E2B/blob/4811446c551f7d6f860043a3a079d70adb5a0301/spec/openapi.yml#L5079-L5207)。上述发现基于静态调用链，补测与处置是主代理在评审之后的工作。

## 评审验证

审查者在源码目录运行 `git diff --check` 和以下命令，通过。

```sh
go test -p 1 -count=1 -run '^(TestCreateIdempotencyKey|TestCreateIdempotencyRequiresTeam|TestCreateRequestDigest|TestCreateReservationErrors|TestConnectCannotAdoptPendingReplacement|TestCreateLease.*|TestRecoverCreateAfterLostDeliveryResponse|TestReapPendingDelivery|TestSandboxDelivery.*|TestDeliveryWriteErrorOmitsObjectData|TestReloadCreateTiming|TestBuildCacheConfig|TestAddIndexesToCache|TestParseSecretConfig)$' ./cmd/sandbox-manager ./pkg/cache ./pkg/servers/e2b ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr
```

跨副本 envtest 首次受本机端口锁权限阻塞，采用主代理在相同快照上的授权执行结果（会话 74470，退出码 0）。真实 Lease API 和独立 Lease 缓存可用，Sandbox 和网络策略使用测试后端。未部署或开展业务集群 E2E。
