# 工作项 9 · v5 第一次独立实现评审

2026-12-16，GPT-6.2 Sol / xhigh（`/root/sol_review_7`）以 single-agent 模式独立只读审查，结论为 **需要修改**。审查者未参与实现、修复或再委派。主代理核实并登记。

## 对象与覆盖

项目基线 `7d7b783` 及本地 v5，需求、设计指纹为 `fb16c9a811132d84cf54d9a50b73a156bd9f4e6cf536ae5ae80641b562ae4ef5`、`5785a8e53d524df2ba342e2f3d2410b4290ad5b1fa0cf5a3fed469672f45e9f2`。源码目录 `worktrees/9-e2b-create-idempotency`，比较基线和 HEAD 均为 `ee698860865b8ffb9cf0b439d5efe9fd78886c47`，暂存空，45 个修改和 13 个新文件，首尾内容指纹为 `de2d0441069d10a77669c3db1c7a768c4112f7341a7fb5734f826b86b2c62bd8`。

评审者核对全量差异、四个入口、Lease 并发与到期、持久化和回收、Claim 与 Clone、挂载和网络策略顺序、可见性、JWT、升级、日志脱敏以及[上游接口](https://github.com/e2b-dev/E2B/blob/main/spec/openapi.yml)的重试语义。网络策略编排已在基线中，排除 config 目录。

## 发现与主代理处理

1. **高 · 启动中的待交付实例无法删除。** `pkg/servers/e2b/services.go` 在 Delete 查询时排除了 Creating，已绑定但尚在启动的实例返回 204 后仍可能完成交付。主代理保留所有者校验和存量对象的状态限制，使新标记的待交付实例在 Creating 时也能实际删除，并检查对象消失。
2. **高 · 调低新建上限会阻止重试恢复。** `pkg/servers/e2b/create.go` 在查询 Lease 前检查 `--e2b-max-timeout`。原请求的超时为 600 秒时，切到上限 300 秒的副本会误报 400。主代理将带 key 的动态上限判定移到已有轮次恢复之后，新轮次超过上限仍返回 400，并按既有占用规则保留 Lease。无 key 请求保留原校验顺序。
3. **中 · 关闭 JWT 时忽略已知的新版本。** `pkg/sandbox-manager/delivery.go` 可能已收到同 UID 的最新暂停路由，但仍按缓存中更早的 Running 对象返回 201。主代理在确认删除和替换后检查可见版本差。已知缓存落后时返回 503，待缓存追上再重建响应，未增加 Sandbox 直读。
4. 审查者提及单次 Clone 导出包装。基线存在这一入口，保留原函数兼容性，筛选部署走实际 Infra 实例。

## 验证与限制

审查者运行 `git diff --check` 并复用原快照 12 包常规测试（84701，376b42）、8 包定向竞态检测（56864，75b901）、构建和 vet。lint 报 10 条基线告警（44666，6d76e2）。未运行 E2E。三项静态发现均由主代理补测复现（55145，609cd8）。以下用例在修正后通过（3943，0edf74）。

```sh
go test -p 1 -count=1 -run '^Test(RecoverCreateWaitsForCurrentObservation|DeleteSandboxCreatingDelivery|CreateIdempotencyAcrossReplicas)$' ./pkg/sandbox-manager ./pkg/servers/e2b
```
