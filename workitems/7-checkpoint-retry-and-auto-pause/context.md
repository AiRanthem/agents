# Checkpoint 失败排查记录

## 当前实现 · 设计 v9

内部工作树 `worktrees/7-internal-checkpoint-retry`，分支 `fix/inner_checkpoint_retry_261130`，基线和 HEAD 为 `94394e289da103b61aeffcd3c947e412f1d2e572`。源码未提交。本版只改 ACS 创建拒绝的识别与报告，以及 common control 处理终态的结果。修改共 5 个已跟踪文件，均位于 `pkg/controller/checkpoint/core` 和 `pkg/utils/provider`。内容指纹见[开发状态](../../.project/state/7-checkpoint-retry-and-auto-pause.yaml)，计算方式为 `git ls-files -m | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256`，本快照没有未跟踪、删除或暂存的文件。

确认线上原始答复为 HTTP 403，消息中包含 `The specified resource is not in the correct state`。v9 将这条信息作为资源状态拒绝报告；仅有状态码时只报告已确认的操作和 HTTP 状态。等待方沿用既有的 `NewCheckpointTask` 和 manager 错误返回。

### 本地验证

- 用项目锁定的 ACS SDK 访问本地 HTTP 服务，覆盖状态拒绝、权限拒绝、缺少原因的 403、400、429、502、SDK 无法解析的 HTML 响应和成功取得 ID。两个拒绝分支检查调用方可见的消息与事件；429、502 和解码错误沿用基线处理。针对现场拒绝的用例换回基线源码会失败，恢复 v9 后通过。
- common control 的回归用例覆盖成功的 pod-info、成功和失败的 filesystem。两个 filesystem 用例在基线上均能检出原结果被改写，v9 通过。
- `go test -timeout=120s ./pkg/controller/checkpoint/... ./pkg/utils/provider -count=1`、上述关键路径及缓存等待方的定向 race 测试、`go vet ./pkg/controller/checkpoint/... ./pkg/utils/provider` 通过。
- 使用临时 Go test overlay 从真实 Reconcile 入口配合模拟 Kubernetes 客户端验证：源 Pod 消失后，两次通知仍保留 ACS 的 403 失败和 common control 下的原成功结果；带 ACS 模式的对象按照原完成时间安排剩余 TTL 或在已到期时发起删除。overlay 未加入源码。

独立设计评审、独立实现评审、人工验收、镜像发布和线上验证分别待进行。

### v8 本地恢复

收敛前对照 Git 实际状态保存了 16 个已跟踪路径的完整差异（含 1 个删除）和 10 个未跟踪文件。当时暂存区为空。归档位于管理项目的 `.project-local/recovery/7-checkpoint-v8/source.tar.gz`，SHA-256 为 `f52744c3ec41cf5c92a5d01eac4c382d34b941d34bf49656d75985b28bad05d4`。已逐项核验归档。需要回看时在同一基线的独立工作树应用包内 `tracked.patch` 并恢复包内源码。归档仅在本机留存。v8 的设计、验证和早期工作树处置见项目提交 `0debb2a`。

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

## 源码核验

- **终态重试。** 在控制器 `v0.6.0-release.1` 发布分支，`pkg/controller/checkpoint/core/common_control.go` 的 `EnsureCheckpointPhaseCompleted` 无条件返回普通错误。控制器在 `checkpoint_controller.go` 的 Succeeded / Failed 分支向上返回该错误，controller-runtime 据此将同一对象限速重排队。缺陷限于选中 common control 的对象。控制模式注解优先；若没有指定模式且 Pod 已消失，控制器会选择 common control。
- **快照失败。** ACS Pending 创建调用失败后返回错误，此时尚未进入 Creating。后续调谐若取不到源 Pod，Pending 分支直接写入 Failed、完成时间及缺失 Pod 的消息。状态写成功后不会再次尝试创建这个快照。休眠控制器在释放后的 DeletePod 阶段可以删除源 Pod。终态重试的对象和受影响的 Pending 快照可以是不同对象。
- **候选修复。** 在应用标签 `agent-sandbox-controller-v0.6.7-release.4` 的最终源码中，终态 pod-info-only 对象走 common control 时直接成功返回。其他内容类型进入该处理分支时写入 Failed、完成时间和不支持的原因，也以成功返回。该版本的单测包含已成功 filesystem 对象转 Failed 的用例。评估升级须复核真实组件到镜像的映射及存量对象所走的控制模式。
- **等待时间。** 核验的发布分支只为 Checkpoint 显式配置 worker 并发数，未指定专用限速器。client-go 默认限速器对单对象指数退避（初值 5 毫秒，上限 1000 秒）和共享令牌桶（10 QPS，突发 100）给出的延迟取最大值。单凭两次创建失败和 26 分 45 秒的调谐间隔，无法反推出该对象已达到指数退避上限，也无法拆分实际等待时间。[client-go 默认限速器](https://github.com/kubernetes/client-go/blob/v0.35.0/util/workqueue/default_rate_limiters.go)

## 版本对应关系

现场报告的组件为 controller `v0.5.25-release.1`（20 个 checkpoint workers）、manager `v0.6.11` 和虚拟节点 `v2.19.1`。旧 controller 的组件模板使用同版本号作为镜像 tag，尚缺该运行镜像的 digest 与源码提交映射。旧版代码与现场重复错误互相印证。manager 组件对应的候选源码也显示，快照请求使用生成名称并将 Sandbox 名称写入 `spec.podName`。

`v0.6.7-release.4` 已核实为控制器应用源码标签。另有组件 `ack-agent-sandbox-controller v0.6.8-release.1` 的构建记录，其控制器镜像对应的源码包含相同的终态处理逻辑，可作为升级评估的候选。目标集群的组件可用性、兼容性及存量快照影响仍待核验。
