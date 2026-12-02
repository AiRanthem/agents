# OpenCode 配置安装与更新

本目录只维护 OpenCode 的用户级全局指令安装契约，全局指令源文件复用 `qoder/AGENTS.md`。公共技能按[共享技能安装契约](../skills/INSTALL.md)安装到 `~/.agents/skills`，OpenCode 直接从该目录发现，无需宿主专属链接。`~/.config/opencode/` 中的其他配置不由本契约管理，保持原样。

## 安装与更新

1. 读取仓库 `AGENTS.md`，并核对官方[指令](https://opencode.ai/docs/rules)文档中全局 `AGENTS.md` 的位置与加载行为。仅请求验证时只读检查。
2. 解析仓库的物理路径，将 `qoder/AGENTS.md` 安装为 `~/.config/opencode/AGENTS.md` 的绝对软链接，作为跨项目生效的用户级全局指令。普通文件逐字匹配本仓库当前或已知安装版本时可替换成链接；目标包含本地改动或归属不明时先展示差异并取得用户决定。
3. 仓库更新后链接直接使用新版本。源文件移除或本契约退役时，只清理可确认指向本仓库 `qoder/AGENTS.md` 的链接；归属不明或有本地改动的目标由用户决定。

## 验证

* `~/.config/opencode/AGENTS.md` 是指向本仓库 `qoder/AGENTS.md` 的绝对软链接，正文可通过该路径完整读取。
* OpenCode 每个会话都加载该全局文件，运行中的会话也会在下一次模型请求前检测其变化，无需重启。安装后在新会话确认指令来源包含该路径。