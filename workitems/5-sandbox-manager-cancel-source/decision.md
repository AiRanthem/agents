# 设计决定

2026-11-25，用户选择对已确认发生的取消显式记录 `unknown`，让排障人员可将来源不明的取消和普通失败分开检索。

用户授权实现，并要求在取消导致 API 返回错误时，响应也体现原因。[设计 v2](spec.md) 因此在取消导致的 JSON 错误响应中使用与日志一致的可选字段 `cancelSource`，沿用原有状态码和消息。用户明确指出“这是来自用户的直接需求修改，设计不需要再次审查”。[用户决定原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/5-sandbox-manager-cancel-source/decision.md)
