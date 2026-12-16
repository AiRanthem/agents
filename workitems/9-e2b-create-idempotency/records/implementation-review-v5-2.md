# 工作项 9 · v5 最后一轮独立实现评审

2026-12-16，用户指定的最后一轮由 GPT-6.2 Sol / xhigh（`/root/sol_review_8`）以 single-agent 模式独立只读完成，结论为 **需要修改**，1 高、3 中、1 低。审查者使用新上下文，未参与实现、修复或再委派。下列处置由主代理在评审后执行。按用户要求，修正后停止，未再评审。

## 对象与范围

项目合同为 `7d7b783` 上的本地 v5。需求和设计指纹分别为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`5785a8e53d524df2ba342e2f3d2410b4290ad5b1fa0cf5a3fed469672f45e9f2`。源码目录 `worktrees/9-e2b-create-idempotency`，比较基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存空。首尾核对 45 个已修改、13 个新文件，内容指纹 `83fc0d9e21d55e0ff7a96add060d7d19dcedb19bd74487b53142b31573d1336d`。

评审者核对全部变更、调用和测试断言，覆盖四个入口、权限与摘要、Lease 竞争与到期、冷热 Claim 和 Clone、运行时与存储挂载、网络策略、条件写入与回收、List／Describe／Connect／Delete、热加载、日志脱敏及升级。依据[上游接口](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)、v5 指定的兼容性差异及筛选 400 决定。按仓库约定排除 config 和部署编排，未运行 E2E。

## 发现和处理

1. **高 · 已知缓存滞后被当作后端故障。** `pkg/sandbox-manager/delivery.go` 之前阻止重放旧状态但返回 503。v5 对正常查询却暂无可返回结果统一按 75 秒分流。已把版本检查放在 sandboxcr 缓存观察路径，滞后时跳过旧结果，未满 75 秒返回 409，已满返回 422。缓存追上后可恢复成功。真实 watch 故障仍报告不可用。
2. **中 · JWT 重验可触发 Sandbox 直读。** `infra/sandboxcr/traffic_token.go` 调用普通刷新逻辑，遇到本地版本期望或更新路由时会走 APIReader。分离缓存新鲜度判断与直读回退，创建重试在签发前后只使用缓存，过时则回到统一时间分流。原显式刷新 API 保持原行为。新增计数用例在修正前分别检出 2 次和 1 次直读，修正后均为 0。
3. **中 · 空网络对象和缺省对象摘要不同。** `pkg/servers/e2b/create_digest.go` 原样编码网络对象，虽不影响创建仍可能拒绝重试。已按实际目的地址列表和已解析的请求头规则生成摘要。缺省、空对象、空对象含 egressProxy null 均等价，有效策略改变仍有差异。
4. **中 · 调试日志含完整 Lease 名称。** `cmd/sandbox-manager/main.go` 已屏蔽对象体，client-go 还会在 URL、curl 命令或错误中输出确定性名称。已在编码后遮蔽完整名称，保留请求方法、状态、耗时和其他诊断。测试覆盖字符串 URL、URL 对象及 curl 日志。
5. **低 · 仅测试调用单次 Clone 包装。** 已有 Infra 实例的两个测试改为直接调用生产单次方法。保留导出入口，依据为 [v0.6.0 已发布的同名三参数 Go 函数](https://github.com/openkruise/agents/blob/v0.6.0/pkg/sandbox-manager/infra/sandboxcr/clone.go)和[当前基线](https://github.com/openkruise/agents/blob/ee698860865b8ffb9cf0b439d5efe9fd78886c47/pkg/sandbox-manager/infra/sandboxcr/clone.go)。移除会使原有直接调用方无法编译。未确认具体仓库外使用者。启用筛选的生产流程走实例方法。

## 验证和限制

评审者检查指纹、`git diff --check`、变更文件格式及 Controller 依赖闭包。复用同快照 3 包测试（68708，d4261c）、2 包定向竞态检测（62065，cb1b6b）、build、vet 和 lint（69081，0949d4）。未改动的依赖包复用会话 84701 输出 376b42。lint 有 10 条基线告警。

主代理对前四项逐一补测。以下定向测试修正前全部失败（90484，a9bf36），修正后通过（12789，91f3ec）。另用真实 Sandbox informer 的健康检查模拟 watch 错误，验证与正常同步延迟的区别。修正后的源码指纹、完整验证及尚未验证的环境条件见[工作项上下文](../context.md)。

```sh
go test -p 1 -count=1 -run '^Test(ManagerClientLogBodies|CreateRequestDigest|RecoverCreateWaitsForCurrentObservation|InfraIssueTrafficAccessTokenDeliveryCacheOnly)$' ./cmd/sandbox-manager ./pkg/sandbox-manager ./pkg/sandbox-manager/infra/sandboxcr ./pkg/servers/e2b
```
