# 热修范围

用户要求只解决线上两处报错。第一次 ACS 403 比自动休眠早 4 分 54 秒，当次保留拒绝原因即可。额外重试、发送限流和自动休眠协调均不在本次范围内。

这次内部热修沿用用户选定的 `origin/develop` 基线，按隔离要求走内部合并请求。[用户决定原文](https://github.com/AiRanthem/agents/blob/da28bc8c1774daa198488a3f736926f425ce670c/workitems/7-checkpoint-retry-and-auto-pause/decision.md)
