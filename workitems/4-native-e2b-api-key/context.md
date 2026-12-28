# 开发前核对

用户要求等多 Infra 相关 PR 合入后再开发。按[前置依赖](metadata.yaml)核对社区主干，确认 `CheckApiKey` 不再预查 Sandbox 和卷，实际资源访问路径按授权范围检查实例和卷。多 Infra 工作项 11 已将 v1 中的 Group 统一称为 Namespace，OpenKruise 仍以资源所在命名空间划分范围。

旧方案工作树已清理。后续开发按[项目基线规则](../../.project/business-instructions.md)从核验后的最新 `upstream/master` 建立隔离工作树。
