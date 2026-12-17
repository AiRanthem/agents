# 热修交接

Codex 将 v9 收敛到 ACS 创建拒绝与 common control 终态处理。2026-12-01 用户确认“需求7审查通过，创建PR”。已签署提交并推送至内部远端，合并目标为 `develop`。当时 CI 待完成，工作树保留。独立实现评审人、范围与报告待核实，人工验收、合并、镜像发布与线上验证均待确认。[原始审查和提交记录](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/7-checkpoint-retry-and-auto-pause/decision.md)

原送审内容按提交日期、基线和 5 个变更文件定位到 `4aa73f6dabfab9a53cb9bde17694d1207801073f`。提交前 `go test -timeout=120s ./pkg/controller/checkpoint/... ./pkg/utils/provider -count=1` 通过。[验证记录](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/7-checkpoint-retry-and-auto-pause/context.md#本地验证)包含模拟 ACS 拒绝、终态重复通知、TTL 和删除回归。v8 本地归档已按用户要求删除，旧版[设计评审](records/design-review.md)不覆盖本次热修。

2026-12-17 本地工作树已增加两笔提交，HEAD 为 `1115d264ebccb8f4346ec70f98058fe148e854f6`。12 月 1 日的用户审查和测试仅覆盖原送审内容。后续差异的验证和内部合并请求现状待核实。

## 用户核验的现场时序

以下以快照请求到达为零点，时间取整到秒。现场依据为用户核对的 Pod 审计与控制器日志。

| 相对时间 | 事件 |
| --- | --- |
| −22 秒 / −6 秒 | Sandbox 唤醒并重建 Pod，随后转为 Running。 |
| 0 秒 | sandbox-manager 创建 filesystem Checkpoint，使用生成名称并以 `spec.podName` 指向源 Pod。请求设置 `keepRunning=true`、TTL 2160 小时。控制器在同一秒内两次调用 Pending 处理，后端均返回 403 并指出实例状态不允许该操作。 |
| +4 分 54 秒 | 到达自动休眠时间。 |
| +22 分 03 秒 / +22 分 04 秒 | 释放实例并删除 Pod，随后虚拟节点以零宽限期删除 Pod 对象。 |
| +26 分 45 秒 | 这是两次 403 后该对象首次再次进入调谐。此时 Pod 已删除，控制器写入 Failed、完成时间和 `Pod Not Found`。只查询完成时间附近会错过早先的创建和删除审计。 |

同期 4.6 秒的日志样本有 100 次调谐，横跨至少三个命名空间，多数报告终态处理返回 `not implemented`。另一个终态对象两次同样报错也相隔 26 分 45 秒。这些数据支持队列受到持续重试的影响。缺少入队、延迟到期、实际出队及 worker 占用的逐项证据，无法量化它对这次等待的贡献。后端在首次请求时报告状态不符，现场材料也未确定其内部状态。

## 版本对应关系

现场报告的组件为 controller `v0.5.25-release.1`（20 个 checkpoint workers）、manager `v0.6.11` 和虚拟节点 `v2.19.1`。旧 controller 的组件模板使用同版本号作为镜像 tag，尚缺该运行镜像的 digest 与源码提交映射。旧版代码与现场重复错误互相印证。manager 组件对应的候选源码也显示，快照请求使用生成名称并将 Sandbox 名称写入 `spec.podName`。

`v0.6.7-release.4` 已核实为控制器应用源码标签。另有组件 `ack-agent-sandbox-controller v0.6.8-release.1` 的构建记录，其控制器镜像对应的源码包含相同的终态处理逻辑，可作为升级评估的候选。目标集群的组件可用性、兼容性及存量快照影响仍待核验。
