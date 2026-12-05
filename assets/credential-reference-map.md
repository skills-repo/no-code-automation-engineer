# 凭据引用映射表模板

> 只记录凭据的**类型**与**label**，不记录任何密钥值。本表可随交付清单一并归档。

| 节点 | 凭据类型（type slug） | Label（用户在界面创建） | 归属项目 | 轮换责任人 | 备注 |
|------|----------------------|------------------------|---------|-----------|------|
| 示例：HTTP Request | httpHeaderAuth | 上游 API - 生产 | automation-prod | 平台管理员 | 由用户在 UI 创建并绑定 ID |

填写规则：

1. `type slug` 以平台当前可选类型为准，优先原生节点凭据。
2. `label` 用于定位；实际绑定必须按凭据 ID，禁止占位式单参数绑定。
3. 不填写 token、secret、password、api_key 等明文列；出现即视为缺陷。
4. 轮换责任人必须是具体角色，不写"团队"这类无人称。
5. 交付前用 `python3 scripts/credential_leak_scan.py --path . --strict --json` 初筛。
