# OKA 日常开源开发

本项目用于持续记录和管理 OpenKruise Agents 的日常开源开发需求，关联 OKAWorkspace，共享主工作区的业务背景、仓库约定和 Python 环境。

原工作项 `1-gateway-wakeup-lifecycle` 于 2026-11-03 迁入“IM 自动唤醒”项目。用户于 2026-12-04 确认由本项目工作项 8 承接其需求，原项结项，旧工作树及未提交改动已清理。本项目继续保留原编号 1。[原工作项结项记录](https://github.com/AiRanthem/agents/commit/18bd407ad35c28b3a4fe703d19151540874a093d)

## 待跟进的评审问题

原工作项 4 的完整请求头日志问题仍开放。原评审发现 `pkg/proxy/ext_proc.go` 在相应日志级别记录完整请求头，现场日志尚未核验。[原审查报告](https://github.com/AiRanthem/agents/blob/cfbf66f1be1200d37395e4a00daf07e2ed6644ea/workitems/4-sandbox-api-config-secret-wait/records/code-review.md)
