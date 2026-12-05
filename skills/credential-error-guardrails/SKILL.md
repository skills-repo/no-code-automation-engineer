---
name: credential-error-guardrails
description: >-
  无代码工作流的凭据与错误护栏：密钥只走平台凭据系统（禁止明文进节点字段/导出 JSON），
  先列凭据再按 ID 绑定；API 型流程双路径收敛到结构化响应，无人值守流程设 error workflow；
  用确定性扫描阻止密钥泄漏与静默失败。
  触发词："凭据"、"API key"、"token"、"OAuth"、"secret"、"onError"、"错误分支"、"error workflow"、"重试"。
source:
  type: derived
  repo: n8n-io/skills
  path: skills/n8n-credentials-and-security-official/SKILL.md
  version: 1.0.0
  updated: 2026-12-06
  upstream: https://github.com/n8n-io/skills/blob/main/skills/n8n-credentials-and-security-official/SKILL.md
  derives_from: "改编自 n8n 官方 n8n-credentials-and-security-official + n8n-error-handling-official（均 Apache-2.0，skills.sh 2816 / 2882 installs）：保留凭据系统不可协商项、认证决策树、API 型与无人值守型错误拓扑；本地化重写并补确定性明文密钥扫描。"
metadata:
  author: skills-repo
  category: 无代码自动化
  difficulty: 进阶
  version: 1.0.0
---

# 凭据与错误护栏

> 工作流最贵的两类事故：密钥进了流程 JSON，和失败没人知道。两者都要在设计阶段堵住。

## 何时使用

- 节点需要调用第三方服务、配置 API key / token / OAuth / Basic Auth
- 导出或分享工作流 JSON、做版本管理与代码评审
- Webhook API、定时任务、队列消费者等无人值守流程
- 需要为失败设计结构化响应、重试与告警

## 凭据三条不可协商

1. **密钥只走凭据系统**。API key、bearer token、OAuth secret、密码不进文本字段、不进 SDK 代码。
   Set 节点硬编码 token 再用 `{{$json.token}}` 读，仍然是明文字段。
2. **先列凭据再按 ID 绑定**。配置认证节点前先 `list_credentials({type})`：
   唯一匹配用 `newCredential('Label', 'credId')`；多个匹配必须问用户。
   单参数 `newCredential('Label')` 是占位符，平台会静默选最近编辑的凭据，可能选错。
3. **凭据创建是用户的事**。MCP 不暴露凭据创建接口；告知用户需创建的凭据**类型**，
   在节点里按 label 引用；不在聊天里接收明文密钥。

优先使用原生节点凭据类型（Slack / Gmail / Postgres / OpenAI 等）；
多 header 或 header+query 形态用自定义认证凭据类型。认证决策树见
[references/credentials-errors-and-side-effects.md](../../references/credentials-errors-and-side-effects.md)。

## 错误拓扑

### API 型流程（Webhook + Respond to Webhook）

- 每个可能失败的节点的错误输出都要接线，**两条路径都收敛到 Respond to Webhook**；
  悬挂错误分支会让调用方超时。
- 状态码映射原因：调用方错 → 4xx；己方错 → 5xx。
  错误路径返回默认 200 是最危险的静默失败：调用方以为成功并处理空数据。
- 错误响应体结构化：`{ "error": "<短标识>", "message": "<可读说明>" }`。

### 无人值守流程（定时 / 队列 / Agent 工具）

- 设置工作流级 error workflow，兜住逃逸错误、节点间崩溃、未接线节点报错。
- 目标必须是已发布且含活动 Error Trigger 的工作流，否则设置会被拒绝。
- 网络调用节点配置 `retryOnFail` 吸收瞬时 429 与上游抖动。

可放宽的场景：仅自己使用、盯着运行、失败代价是"我发现了重跑"的一次性内部流程。
界线是：只要输出会被别人或其他系统看到，就适用上述不可协商项。

## 确定性明文扫描

```bash
python3 scripts/credential_leak_scan.py --help
python3 scripts/credential_leak_scan.py --path . --strict --json
python3 scripts/credential_leak_scan.py --selfcheck --json
```

脚本只做候选字面量发现（Bearer / x-api-key / sk- 等），不证明"没有密钥"，
也不替代专业密钥审计；命中必须人工确认并按平台凭据系统迁移。

## 边界

不代为创建凭据、不存储明文、不声称合规；通用安全审计与密钥扫描交由
`skills-repo/security-guardian`。平台差异见
[references/saas-platform-boundaries.md](../../references/saas-platform-boundaries.md)。
