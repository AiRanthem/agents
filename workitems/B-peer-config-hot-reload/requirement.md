# peer 密钥加密与 peer mTLS 的共享配置与热加载

sandbox-manager、agent-sandbox-controller 与 sandbox-gateway 通过 memberlist 组网，并通过 peer HTTP 同步沙箱路由。三者的 peer 参数来自三套不同的编排，部署时可能彼此偏移，导致组网失败或路由同步失败。

需求：把 peer 密钥加密与 peer mTLS 两项参数加入共享 config secret，由 peers 系统实现热加载；controller 与 gateway 也接入同一套热加载；gateway 的健康与就绪不再依赖 peer 监听的 TLS 状态；社区 E2E 编排与线上编排同步更新。

范围限定为这两项参数。peer selector、memberlist 端口、种子 namespace 与 `PEER_ALLOWED_CLIENT_CNS` 不进入 config secret。

验收要求：

- 三个组件从同一个 config secret 读取这两项参数的引用，并在运行中生效，不需要重启。
- 未配置 config secret 时，三个组件的 peer 行为与现状完全一致，包括 flag 与环境变量提供的材料加载失败终止启动。
- config secret 提供的 peer 配置缺失或无效不阻止任何组件启动或就绪。
- gateway 的就绪探针不再依赖 peer 监听的 TLS 状态。
- 社区 E2E 编排与线上编排的探针一致，并包含本次新增的参数、环境变量、config secret 键与权限。

完整约定见[批准的设计](spec.md)。

交付义务：源码与社区 E2E 编排在 `agents` 仓库；线上编排在 `ack-components` 仓库，不在本项目配置的源码仓库内，其交付需要单独授权。

本次交付为需求与设计记录。源码实现、独立评审、人工验收和发布按各自实际进展另行记录。
