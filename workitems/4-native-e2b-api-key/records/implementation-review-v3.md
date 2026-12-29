# Native E2B API Key 实现审查

2026-12-29，依据[需求](../requirement.md)、[设计 v3](../spec.md)和[已确认的取舍](../decision.md)审查。源码位置与上游基线见[工作项](../metadata.yaml)。两轮均由独立审查者以 single-agent 模式只读核对，主会话登记结果。

## 首轮全量审查

`/root/review` 审查基线至本地快照 `aa4a68e0b757f86e8183421bacf1280c3705074298b6dbdb6cd037f5b66498e1` 的完整变更，结论为需修改。两项中等问题均来自管理员指定 Team 的 `GET /api-keys`。

- Secret 对没有 Key 的 Team 返回 nil 切片，编码为 `null`。MySQL 和列表协议要求空数组。主会话改为初始化空切片，增加删除最后一把 Key 后的 HTTP 断言。
- `hack/mysql-schema.sql` 采用不区分大小写的排序规则，MySQL 查询可能把 `TEAM-B` 匹配到 `team-b`。主会话改为按二进制值比较目标名称，更新 SQL 断言并补充大小写不匹配的 HTTP 用例。

其余范围未发现阻塞。覆盖两套路由、管理员身份与目标 Namespace、Sandbox 单查和分页、生命周期、令牌签发前后复核及并发隔离、模板和快照、卷与挂载、原 owner 配额释放及关闭开关后的兼容行为。核对过关键测试的输入和断言。

## 增量复审与验证

`/root/team_review` 独立比对首轮快照和 `600cb066bc4358d17890225467a96a32b9dfa61ac5287eaa450a251d886c8ae1`，复审通过。增量仅涉及 `pkg/servers/e2b/` 下的 `api_key_test.go`、`keys/secret.go`、`keys/mysql.go` 和 `keys/mysql_test.go`。复核两种模式、两套路由、两种管理员凭据及普通 Key 的 Team 权限，确认空数组、大小写精确匹配、参数绑定和软删除过滤。主会话核验两项问题均已解决，其余路径沿用首轮覆盖。

主会话在工作树运行以下检查，审查者复用了原始输出。源码快照含 53 个修改和 1 个新增提案，均未暂存。复核命令为 `git ls-files -m -o --exclude-standard | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256`。

- `go test` 和 `go vet` 覆盖 `./cmd/sandbox-manager`、`./pkg/sandbox-manager`、`./pkg/sandbox-manager/infra`、`./pkg/sandbox-manager/infra/sandboxcr`、`./pkg/servers/e2b/...`。8 包通过。修正后重新测试 E2B 和 keys，复用未受影响的包结果。
- 令牌并发合并、Key 撤销及回退、PVC 绑定身份等定向用例重复 5 次通过。增量 lint（golangci-lint v2.13.2）、Manager 构建、gofmt 和差异检查通过。
- MySQL 用 sqlmock 核对 SQL，未实测数据库。管理员和 SandboxClaim 交付场景使用已有资源夹具。未部署或执行集群 E2E。
