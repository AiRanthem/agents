# Checkpoint 失败排查记录

## 2026-12-01 当前实现状态（设计 v8 简化）

内部工作树 `worktrees/7-internal-checkpoint-retry`，分支 `fix/inner_checkpoint_retry_261130`，基线和 HEAD 为 `94394e289da103b61aeffcd3c947e412f1d2e572`。按用户批准的 v8 简化重写创建重试后，共 26 个变更路径（tracked 18：17 改 1 删；untracked 8），工作树指纹为 `a24b583dda6ce51acd7c100bdbfd0552658d710aaf9b8a83d32e00dbccae5faf`。

指纹算法：`git status --porcelain --untracked-files=all` 取路径排序，逐文件 `shasum -a 256`（已删除文件记 `deleted <路径>`），整份清单再取 SHA-256。

当前快照已通过定向验证（见下节）。独立实现复审与设计 v8 独立审查待进行。人工验收、源码交付、集群 CRD 与实际唤醒验证仍待完成。内部工作树及其未提交实现保留。

## 2026-12-01 · 设计 v8 简化实现

按[用户决定](decision.md)重写 ACS 创建重试：429/5xx/传输错误有限重试，其余 4xx 一次即 Failed；重试进度改存元数据注解 `agents.kruise.io/acs-create-retry`（发送后记账），移除 claim-then-send、in-flight 台账、跨进程恢复、内存响应缓冲、删除三态钩子、退避 predicate 与 provider 发送守卫。删除回到基线语义。保留 provider 单次发送/状态码截获/correlationId 日志、终态修复、自动休眠旁路与失败透传、共享发送限流。

规模：core/inner_create.go 768→339 行，其测试 832→420 行，编排钩子 71→42 行，删除测试 218→105 行，provider 实现 181→156 行、测试 268→168 行；untracked 合计 2392→1409 行。

验证（工作树根目录）：
- `go build ./pkg/controller/... ./pkg/utils/provider/...` 通过。
- `go vet ./pkg/controller/checkpoint/... ./pkg/utils/provider/...` 通过。
- `go test -race -timeout=180s ./pkg/controller/checkpoint/... ./pkg/utils/provider -count=1` 全绿；随后 `-count=5` 复跑全绿；nil-Pod 守卫与格式修正后 `-count=3` 复跑全绿。
- `go test -race -timeout=180s ./pkg/controller/sandbox/core ./pkg/controller/sandbox ./pkg/cache ./pkg/sandbox-manager/infra/sandboxcr -count=1` 全绿。
- `gofmt -l` 无输出。

新增覆盖：分类表（400/403/404/409/429/500/502/503/504/传输/本地拒绝/空 ID）、单一预算 6 次发送、窗口两种结束、Pod 五种失效、成功清注解、重启续预算、参数快照重放、未知事实保留、跨命名空间共享限流、损坏注解+Pod 缺失、删除不挂起。

组件镜像发布、线上 ACS 实际去重、集群升级与存量对象真实唤醒仍未验证。人工验收待用户确认。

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

## 后续取证

优先核对受影响组件与候选组件所用镜像、终态对象的控制模式和内容类型，再按[验收场景](requirement.md)评估升级与竞态处理。若需解释精确等待时间，应对齐该对象的重试次数和入队、出队时间，并结合当时的队列深度、队列等待时长及 worker 使用情况。

## 2026-11-30 · 设计 v6 实现

已核验并刷新 OpenKruise Agents 的 `upstream/master`。社区源码工作树 `worktrees/7-checkpoint-retry-and-auto-pause`，分支 `fix/checkpoint-retry-and-auto-pause-261130`，基线和 HEAD 均为 `02fe6e264c941e9138a74d1262dc7c3d1398cfb1`。本地改动让休眠 condition 和 Warning Event 标明休眠所需的快照名称并保留完整失败原因。社区 manager 和 E2B API 已透传所观察到的 Checkpoint 失败原因。

源码核查发现，Sandbox 控制器的字段索引会将以 `spec.podName` 指定源的用户快照纳入暂停前等待。两条开发线均已修正这一入口。定时或空闲探针触发暂停时，在同一次带版本校验的更新中标记来源；有此标记的暂停直接进入自己的钩子及快照流程。唤醒后清除标记。手动暂停和升级前缺少来源证据的在途暂停保留既有等待行为。两棵树均通过 `go test -timeout=120s ./pkg/controller/sandbox/core ./pkg/controller/sandbox -count=1`。恢复原等待判断后，定时和空闲探针回归用例均因用户快照阻塞而失败。

按本项[内部基线决定](decision.md)，另从刷新后的内部 `origin/develop` 创建 `worktrees/7-internal-checkpoint-retry`，分支 `fix/inner_checkpoint_retry_261130`，基线和 HEAD 均为 `79f47a66adec3dbed856063f69c885281fba46e8`。该树含社区端休眠修正和内部控制器、provider 的实现，可作为完整组件进行本地验证。旧对象落入 common control 时保留终态和恢复数据；ACS 按原完成时间处理 TTL。内部控制器用 Checkpoint UID 重试原请求，并在创建前记录源身份及发送进度。重启接续同一预算，HTTP 发送入口检查重试时限及跨对象的额度。同步创建结果不明时保留诊断和清理 finalizer，取得可核实 ID 后按 ID 清理。

在内部工作树运行 `go test -race -timeout=120s ./pkg/controller/checkpoint/... ./pkg/utils/provider -count=1` 通过。测试使用本地 HTTP 服务及模拟的 Kubernetes API，覆盖 429、HTML 504、截止时间、跨命名空间共享限流、状态写入超时、控制器重启、同名 Pod 替换及删除时接续可信 ID。两棵源码树的内容指纹见[开发状态](../../.project/state/7-checkpoint-retry-and-auto-pause.yaml)。指纹按 Git 报告的变更和未跟踪路径排序，逐文件计算 SHA-256，已删除的文件记为 `deleted <路径>`，最后计算整份清单的 SHA-256。

**发送前的 Pod 检查。** 已按[用户决定](decision.md)核对内部发送入口 `checkCreateSend`。它通过控制器的 informer 缓存校验原 Pod，发送前额外直读 API Server 的次数为 0。缓存尚未收到删除或替换事件时，请求仍绑定已记录的原实例 ID；一旦观察到变化，就停止创建。

以上为本地源码改动，尚未提交。组件镜像发布、线上 ACS 实际去重、集群升级与存量对象的真实唤醒结果尚未验证。人工验收待用户确认。

## 2026-11-30 · 清理社区工作树

按用户要求移除社区工作树及其本地分支。删除前逐项核对了全部 5 个变更文件：4 个文件与内部树内容相同，`pkg/controller/sandbox/sandbox_controller.go` 的基线不同，本次增删内容相同。社区分支的 HEAD 与当时远端 `upstream/master` 的提交一致。后续开发从 `worktrees/7-internal-checkpoint-retry` 继续，完整实现保存在该工作树的未提交改动中。

## 2026-11-30 · 实现审查反馈与修正

用户转交的单 agent 只读审查覆盖设计 v6、基线 `79f47a66a` 上的全部 23 个变更文件，结论为需要修改。审查和本轮修正属于两个不同的源码版本。

- **删除与停机交错。** 可信 ID 的正常状态写入遇到版本冲突时，在原有 5 秒停机窗口内立即按原 UID 和服务端返回的尝试状态做条件写入。如果只变更了删除等元数据，控制器无需等待 informer 即可保全 ID。如果状态已更新，条件写入保留新状态。测试验证了进程重启后仍能按已写入的 ID 清理。
- **发送前的删除观察。** 用户确认 Checkpoint 只用 informer。[设计 v7](spec.md#acs-拒绝创建时如何重试)和[决定记录](decision.md)明确了尝试写入后、informer 看到删除前可能发送一次的窗口。回归用例分别验证了已看到删除与缓存仍旧的结果。
- **源 Pod 已结束。** 发送前观察到原 Pod 的 phase 为 Failed 或 Succeeded 时停止发送，失败消息保留最初的 ACS 错误和实际 Pod phase。
- **同步休眠。** 已确定的 Checkpoint 失败通过 Sandbox 的 Paused condition 返回给正在等待的休眠调用。测试覆盖 Snapshot 路径仍在 Paused phase 和 CloudDisk 路径已进入 Failed phase。正在创建或等待快照以及暂时的 Kubernetes 读写错误沿用原等待逻辑。

Checkpoint、Sandbox 和 ACS provider 的五个受影响包通过 `go test -race`。停机、删除、Pod 终态和旧 CRD 定向用例在竞态检测下重复 10 次通过。cache、Sandbox Infra 的同步休眠定向测试和 E2B 暂停入口测试通过。该次测试的基线和指纹见[开发状态](../../.project/state/7-checkpoint-retry-and-auto-pause.yaml)中的 `previous_verification`。

本地核对旧控制器源码 `v0.6.0-release.1` 的 Checkpoint CRD 没有 `status.conditions`，当前 CRD 有该字段。实施顺序及目标集群核对要求见[设计](spec.md#已有快照的处理)。目标集群实际 CRD、组件与镜像映射、存量对象的唤醒效果、修正后源码的独立复审及人工验收仍待核对。
