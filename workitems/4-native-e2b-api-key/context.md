# 开发前核对

用户要求等多 Infra 相关 PR 合入后再开发。依赖项目 `sandbox-manager-multi-infra` 的 `11-infra-contract`。按该项的切片计划，[PR #1452](https://github.com/openkruise/agents/pull/1452) 覆盖 SandboxView 和生命周期，第 6 片另含 Group 统一、移除认证阶段的资源预查和卷管理收口。恢复时对照实际合入的接口核实所需能力，不能仅凭 #1452 的状态推断完整契约已交付。

本地 `worktrees/native-e2b-api-key` 的旧方案位于 `feat/native-e2b-api-key-261222`，核对时 HEAD 为 `ff6360735a356e2cbd17e8ef096e077e2cc0e10f`。其中有暂存和未暂存改动，包括旧提案 `docs/proposals/20261222-native-e2b-project-access.md`。保留这些本地资产，项目记录分支不包含该差异。后续开发以[批准的设计](spec.md)为准，按[项目基线规则](../../.project/business-instructions.md)核验开发基线。
