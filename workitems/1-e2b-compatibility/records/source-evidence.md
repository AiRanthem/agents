# 审批、核验与交付证据

## 历史设计、评审与人工验收

- v2 的[独立设计评审](96344c83b286eb313d760a9349ea99a4.md)和[基线复用判定](1c9bd0b64f71f2d8cb653fc2e03d9231.md)保留原报告和对应 YAML。原实现作者会话 `ef9ae57d-ce49-4e90-bb9d-dd3b39f9be4e`。v2 原批准绑定和评审读取快照可从项目修订 `dc9a97c10646633ed4b6fe4d35839ac37c1da1a3:.project/state/1-e2b-compatibility.yaml` 查证。
- 2026-10-22，独立实现评审在 v4 发现实现使用 owner 作用域而设计写 team 作用域，汇总会话 `3387366e-d695-4926-9dea-fc31e52a5491`。用户随后以「全部批准」修订为 v5，原批准目标及历史验证可从项目修订 `b575d57`、`599f32f` 和上述固定 Git 快照查证。本记录未取得该轮独立评审原报告。
- 2026-10-22，用户确认「工作项1已经完成开发通过了全部人工验收」并授权提交、推送及创建上游 PR。该轮源码提交 `f448ab3d53573ddef69049011a51497bb8d3b310` 已推送至 `AiRanthem/agents` 并建立 [PR #1103](https://github.com/openkruise/agents/pull/1103)。发布与人工验收证据适用于该轮源码；源记录见项目修订 `599f32f:workitems/1-e2b-compatibility/context.md`。
- 2026-11-10 的 v6 批准原目标见项目修订 `d7f163b`。2026-11-11 批准的 v7 见当前元数据中的项目修订；两版均无独立评审通过结论。

## 2026-11-10 至 11-11 源码修正与核验

会话 `01a1c4bb-498d-7843-8186-cebf503116cf` 处理用户批准的反馈。2026-11-10 未提交工作基于 `0a80aa84992283deddf7bfb93e66fffe1d059e60`，差异 SHA256 为 `c7250b84ade4d9a08071b385b05c2ec6246fcef1228528ac644bc9ce4a73ba22`，组合 PR 树为 `5be6bb8a35694f90afd6847c0d33577cc4684d05`（PR 当时 head `e2dd1348883435758c12315b55e43f89f1b0344f`）。该工作状态和组合目标通过分页、E2B 定向测试和格式检查。只读 overlay 将实现切回旧 PR 目标后产生预期的行为断言失败。原始日志与组合树导出位于 OKAWorkspace 的 `local-storage/e2b-review-261110/`。测试与快照详情见项目修订 `d7f163b`。

用户于 2026-11-11 批准按方案 B 将更正重放在 `e2dd1348883435758c12315b55e43f89f1b0344f` 上，生成 `dbe379eedb99da884e50dbc7a6295c4d2ff4f1cd` 并快进推送原 PR 分支，原本地提交留在清理记录所载备份分支。重放提交通过 `go build ./pkg/servers/... ./pkg/utils/pagination/...`、`go vet`、格式检查及 `go test ./pkg/utils/pagination ./pkg/servers/e2b -count=1`。源记录见项目修订 `0afe647f1d45b4d35552be7309c5aa58d563b3a1`。

## 2026-11-11 CI 夹具修复

- 用户在听取范围后要求「帮我修一下然后推」。同会话主代理移除共享测试夹具为普通 Update 自动刷新 resourceVersion 的拦截器，恢复过期对象更新的原生冲突检测，新增确定性回归。原 [unit-tests 失败](https://github.com/openkruise/agents/actions/runs/42977409919/job/130379604409) 发生在 `dbe379eed`，旧副本以 300 秒覆盖 900 秒的截止时间。
- 修复提交 `b7f572d270532a2b3f3b62894aa4a25c2af463cc` 已正常推送至 `airanthem/fix/e2b-1083-1085-261020`，远端 ref 和 PR head 均回读确认。Go 1.26.3 下回归在旧夹具上按预期失败，修复后通过。受影响的 10 个包通过 race 测试，暂停并发用例通过 `-race -count=30`，格式与 diff 检查通过。日志位于 OKAWorkspace 的 `local-storage/e2b-ci-261111/`，原测试包清单见项目修订 `8ad553871689c94776d671539f65e2fe1115e1be` 的旧状态记录。
- 当时触发的 [CI / run 42988417061](https://github.com/openkruise/agents/actions/runs/42988417061) 仍在运行，后续结论待按实际目标核验。原记录未回复或 resolve PR 线程。

## 2026-11-20 工作树清理

按用户要求移除工作树前，核验工作树干净且没有进行中的 Git 操作或嵌套仓库；移除后核验目录及 Git 登记均消失。清理前后回读远端引用，均与 [metadata.yaml](../metadata.yaml) 的精确恢复提交一致；该日最后一次核验记录显示 PR 仍开放。源记录为项目修订 `dc9a97c10646633ed4b6fe4d35839ac37c1da1a3`。
