# 开发前核对

用户要求等多 Infra 相关 PR 合入后再开发。按[第 6 片的设计基线](metadata.yaml)核对社区主干，确认 `CheckApiKey` 不再预查 Sandbox 和卷，Infra 在单查和列表中过滤实例归属，实际卷操作检查权限，并可查询 Namespace 是否存在。

旧方案工作树已清理。后续开发按[项目基线规则](../../.project/business-instructions.md)从核验后的最新 `upstream/master` 建立隔离工作树。
