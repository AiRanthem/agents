# airan-dev-kit

`airan-dev-kit` 集中维护个人 Agent 的全局指令、可复用 skills 和配套配置。仓库中的文件是这些配置的事实来源；安装过程通过软链接或按键合并，让后续仓库更新能够安全地同步到本机。

## 模型适配与限制

这些 skills 专门面向每次维护时的最前沿模型持续迭代和优化，并以仓库原样保存的 prompting 最佳实践（`references/prompting-best-practices.md`）为准（随前沿模型代际刷新）。它们预期运行在具备相近指令遵循、推理、上下文管理和工具调用能力的模型上。

较弱、较旧、上下文或工具能力受限的模型可能无法稳定遵循完整工作流，触发准确性、边界控制、工具使用和产出质量可能不及预期。本项目不保证不同模型之间的等价表现；切换模型或推理配置后，应先用真实任务验证关键工作流。

## 仓库内容

- `skills/<name>/` 保存完整公共技能，包括维护本 dev-kit 的 `install` 和 `absorb-skill`。
- `<host>/skills/<name>/` 保存该宿主有专属行为或调用要求的完整技能目录。宿主配置和安装说明位于各自的顶层目录。
- `AGENTS.md`：维护本仓库时必须遵守的规则。

## 安装与更新

首次克隆后，如果尚未安装技能，在仓库根目录向 Agent 发出安装请求：

```text
请完整读取 skills/install/SKILL.md，按其中的安装契约安装这个 dev-kit。
```

已安装后，可从任意仓库调用 `$install` 安装、更新、修复或验证这个 dev-kit。它从技能所在的实际检出位置读取安装契约：

1. 按照[共享安装契约](skills/INSTALL.md)为每个公共技能创建独立绝对软链接，直接指向仓库中含入口和配套资源的完整目录。
2. 按 [install 的选择规则](skills/install/SKILL.md#source-and-selection)读取目标宿主的安装契约，在请求范围内执行。宿主技能同样逐个链接到各自的完整目录，其安装位置和发现策略由相应宿主维护。
3. 保留无关本机配置。遇到归属不明或内容有本地修改的目标，展示差异并继续同步其他无冲突条目。
4. 完成安装契约要求的验证，并报告仍需重启、信任或人工确认的步骤。更新仓库后再次调用 `$install` 可同步技能增删。

## 使用 skills

本仓库提供下表中的 16 个公共技能。安装完成后，可用 `$skill-name` 显式调用。项目管理技能直接读取和维护项目文件。新项目使用 `.project/project.yaml`，既有项目按实际文件布局处理，结构更新使用 `$manage-project 升级项目`。创建、更新和删除均可显式指定项目路径。

| Skill | 用途 |
| --- | --- |
| `$install` | 从技能自身所在检出安装、更新、修复或验证本 dev-kit。 |
| `$absorb-skill` | 评估第三方技能的独有价值，决定是否吸收、整合到本 dev-kit 的哪个位置。 |
| `$manage-project` | 创建独立或关联的项目工作区，升级已有项目的结构与指令，或删除指定本地项目。删除时保留远端分支和外部历史。 |
| `$manage-workitems` | 登记、查询、拆分或归档工作项，衔接开发、重估、审查、验收与交付。关闭或完成时核验并清理专用本地资源和活动记录。 |
| `$manage-worktree` | 创建 Git 工作树和对应的远端跟踪分支，或将已有工作树变基到指定目标。变基本身不包含推送。 |
| `$maintain-prs` | 接收外部传入的 PR/MR 清单或筛选条件，处理冲突与人工意见，按授权回复或推送，维护完成后核验并清理临时工作树、本地临时分支和已过期的旧工作树。 |
| `$manage-pr-slices` | 从大型 diff 提取独立 PR 切片，以未提交状态交付审阅，并按阶段保存原开发树的本地提交。可单独回收切片，也可发布已确认的切片并在 PR 创建后核验、清理切片工作树。PR 合入后可逐片或批量 rebase 原开发树。 |
| `$explore-design` | 明确要解决的问题与可观察结果，检验需求和方案。只讨论时不写文件。 |
| `$independent-review` | 独立审查设计或实现。按任务选择审查方式，优先遵循用户指定的方式。设计可复用有效覆盖，实现每轮从原始证据完整审查。 |
| `$implement-design` | 从需求或已有设计推进到实现、验证和独立审查。也可单独制定计划，或按要求构建、修复最小原型。 |
| `$simplify-code` | 按要求简化生产代码并验证行为等价，或精简测试并核实缺陷检测能力。 |
| `$explain-design` | 将已确定的设计写成独立、易读且可长期留存的设计介绍，面向不熟悉仓库的技术专家；默认英文，可指定其他语言。 |
| `$systematic-debugging` | 从证据追踪故障原因，按授权修复并验证。 |
| `$receiving-code-review` | 核实审查意见，处理已授权的修复并说明分歧。 |
| `$diff-reading-order` | 为变更生成有依赖依据的阅读导航。 |
| `$adapt-agent-routing` | 用同条件评测和代表性任务复核委派规则，比较结果质量、耗时和成本。 |

调用时用自然语言说明要做的操作。入口保留共同规则，按操作和角色读取所需材料。以下请求各自独立。

```text
$manage-project 升级当前项目
$manage-workitems 继续实现工作项 16
$manage-worktree 将当前分支变基到指定的本地基线
$independent-review 审查设计 docs/proposal.md
$independent-review 单人审查当前实现
$implement-design 按已确认的验收场景实现最小原型
$simplify-code 精简单元测试
```

请求实现或修复时，Agent 自行完成必要的设计、独立审查、修正和验证。技术方案由 Agent 根据证据选择和调整。涉及改变目标、用户指定的约束、不能从现有信息判断的业务取舍或缺少授权时，只暂停受影响的工作。只要求登记、讨论、规划、审查或明确要求等待时，遵守指定边界。详见[讨论与授权](references/discussion-and-authorization.md)。

项目从自己的根目录开展工作。Agent 直接维护项目配置、工作项文档和状态；每次完成授权修改后，提交相关文件并普通推送到配置的项目分支。保留无关修改，推送失败时保留本地文件和提交并处理实际错误。项目元数据发布与源码提交分别遵循各自授权。详见[写入规范](skills/manage-workitems/references/commands.md)。

项目可以独立存在，也可以关联业务主工作区。记录真实路径、仓库、分支和原始指令位置，保留主工作区的文件、环境与权限边界。源码工作树可放在项目的 `worktrees/` 或约定的主工作区目录，由各代码仓库管理。详见[主工作区关联](skills/manage-workitems/references/main-workspace.md)。

新工作项使用“层级编号 + 英文短语”的 ID，例如 `123-quota-lock（统一配额锁）`。每层使用 `1`–`9`、`A`–`Z`；Agent 根据现有项目分配未占用编号。编号表达拆分归属，依赖关系表达交付顺序。稳定 ID、标题、依赖和源码位置直接记入项目文件。详见[记录约定](skills/manage-workitems/references/schema.md)。

创建阶段建立项目背景、元数据和用户提供的需求骨架，未知范围、验收和交付细节保持待确认。一个整体验收的目标可以由一个工作项承载，在同一开发树分阶段实现，再用 `$manage-pr-slices` 按实际依赖交付多个 PR。需要分别排期、分工或验收时，可用 `$manage-workitems` 将已通过独立审查的完整父设计拆成子项，由父项负责整体验收。

项目正文记录当前有效内容：`requirement.md` 记录目标、范围、验收和交付；`spec.md` 记录设计；`decision.md` 记录决定；`context.md` 和 `logs.md` 记录事实、验证和交接。Agent 同步维护必要元数据和当前证据，Git 历史保留旧版本。用户验收阶段保留其最终代码与设计，按真实结论登记验收；未执行的验证如实说明。

启用 Aone 等后端时，通过可用工具同步真实项目内容并记录结果。Git 推送成功不代表外部同步完成；外部创建结果未知时先核实实际状态再重试。详见[持久化](skills/manage-workitems/references/persistence.md)。

交付后发现缺陷，创建独立关联修复项并保留原交付事实。调整执行方式或替换旧成果时，记录当前源码位置、保留方式和后续责任，保护未发布内容。清理和删除只处理授权目标，按实际 Git 和文件状态确认可恢复性；远程引用和外部历史不随本地项目自动删除。见[资源维护](skills/manage-workitems/references/resource-lifecycle.md)。

`$manage-project 升级项目` 同时更新所选项目的指令和已有记录。每个工作项用一份 `metadata.yaml` 维护当前状态，按需汇总进度。升级时先迁移独有的业务事实、评审交付证据和恢复信息，再清理重复状态、过时决定和过程记录。可先请求只读预览。

可从任意仓库调用 `$absorb-skill <第三方 skill 路径或来源>`。它在自身所在的 dev-kit 检出中评估和整合能力。迁移或替换现有第三方安装需要覆盖该动作的授权。

## 维护约束

修改任何 `AGENTS.md`、skill 或其他 Agent 指令前，遵循仓库 `AGENTS.md` 的 `# 提示词维护`：官方 prompting 最佳实践已逐字保存到 `references/prompting-best-practices.md`，日常维护无需联网检索；仅当目标前沿模型代际变化或该文件与实际行为冲突时，才重新查阅下方官方文档并用最新原文整体替换该文件。所有新增或修改的提示词都必须满足这些实践，并完成仓库 `AGENTS.md` 要求的验证。

相关官方文档（代际刷新时以此为准）：

- [Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)
- [Model guidance（最新模型 prompting 最佳实践）](https://developers.openai.com/api/docs/guides/latest-model)
