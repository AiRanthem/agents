# 设计决定

用户把热加载范围定为 peer 密钥加密与 peer mTLS，纳入 sandbox-gateway。共享 config secret 只存引用，变更由该 Secret 触发。gateway 通过环境变量指定并按名称观察该 Secret。用户在确认现有实现没有密钥轮换机制后选择立即切换 gossip 密钥。用户允许在线重建 mTLS 监听，并要求 gateway 探针与 peer 监听解耦，同步更新社区 E2E 编排。

用户坚持移除线上三个组件的 peer 启动参数，接受 Pod 在读到 config secret 之前以明文启动。用户也接受并要求披露 controller 的线上保护由 Manager chart 的两个 peer 开关决定。route sync 已开启时，两个开关都为假或 Manager chart 缺失都会使 controller 的 memberlist 与出站 peer HTTP 持续明文。交付前需核实 KDM 当前是否渲染 controller 的 peer 参数，以便判断并披露这次变更是否引入降级。

用户将 KDM meta-cluster 模板只列为外部依赖。移除 controller 的 peer 参数、新增 `--secret-config` 和新增按名称的 Secret 授权均归该模板。chart、镜像和 KDM 模板须同批发布，KDM 模板交付由外部负责。

[用户决定原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/B-peer-config-hot-reload/decision.md)
