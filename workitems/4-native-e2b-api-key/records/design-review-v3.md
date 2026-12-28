# Native E2B API Key 独立设计复审 v3

2026-12-28，原独立主审 `/root/design_v1` 复审**通过**。对象为本报告同一提交的[需求](../requirement.md)、[设计 v3](../spec.md)和[设计决定](../decision.md)。相对 [v2](https://github.com/AiRanthem/agents/tree/1041877dbb2b0399e583723f7733a88953a915f8/workitems/4-native-e2b-api-key)，本轮复核多 Infra 工作项 11 在 v41 内修订的查询过滤和卷创建路径。依赖版本见[前置记录](../metadata.yaml)，下列源码位置均相对第 6 片参考树 `72cff361f35c29b78f28986865e4edef7f3debb2` 的 `pkg/sandbox-manager/`。

- **查询与路由。** Native 下 B 可以查询同 Team 的 A 交付的实例。单查和列表使用同一选择器。符合范围的普通路由可提示等待，Infra 按最终观测判定可见性，保留冲突检查和无效范围拒绝。见 `infra/sandboxcr/infra.go:507–540,575–652,704–737`。
- **令牌与配额。** 首查复用授权查询。签发前后复核原实例和原选择器，合并在途请求时仍区分真实调用者。B 删除 A 的实例获准后，释放依据取自原实例的 owner 和占用 ID。实现时不能继续用 B 的配额配置或 B 与 A 是否相同来决定释放。见 `traffic_token.go:56–126`、`infra/sandboxcr/traffic_token.go:38–90` 和 `api.go:86–102,443–469`。
- **卷创建。** 复用 `CreateVolume`、`ByteSize` 和后端 StorageClass 处理。参考树等待绑定后仍按名读取 PVC。实现时应核对实际合入的路径，确保幂等返回的是原 PVC，且符合 Native 的同 Namespace、已绑定、有 owner 条件。见 `infra/sandboxcr/volume.go:43–126,250–315`。

沿用 [v2 复审](design-review-v2.md)对默认和回退兼容、管理员目标 Namespace、Team 与 Key 管理、快照归属及 CSI 继承的覆盖。主会话核对了上述关键路径和既有用例。本次未运行测试或验证集群。独立设计复审与用户批准、第 6 片实际合入分别记录。
