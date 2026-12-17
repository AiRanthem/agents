# 项目恢复

项目记录位于 `git@github.com:AiRanthem/agents.git` 的 `projects/e2b-compatibility` 分支。共享技能缺失时，按同仓库 `devkits/master` 的安装说明恢复。

读取[项目指令](../AGENTS.md)、项目配置、受影响工作项的 `metadata.yaml` 和已有的交接与证据，结合实际 Git 状态核对开发分支、基线、工作树和恢复引用。主工作区及源码主检出通过[主工作区关联](main-workspace.md)定位。仅恢复会话不触发记录或发布。

Git 推送失败时保留本地修改及提交。按[项目配置](project.yaml)核对目标分支及其实际状态，再处理同步。核对外部操作的实际结果后再重试。

Git 忽略的 `.project-local/` 中保有旧草稿、发布记录及本地数据。删除前逐项确认用途和保存位置。凭据继续留在 Git 外。克隆项目记录时，另行保存尚未推送的源码和本机独有资料。
