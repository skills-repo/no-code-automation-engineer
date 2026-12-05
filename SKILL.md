---
name: no-code-automation-engineer
description: >-
  无代码 / iPaaS 自动化工程技能库：n8n 等工作流的六阶段生命周期、模式选型与架构、凭据与错误护栏，
  以及 HubSpot/Zapier 等 SaaS 平台内置工作流操作；用确定性交付清单门禁与明文密钥扫描，
  把"能连节点"升级为"结构、连线、输出三重验证且边界清楚"的自动化交付。
  触发词："n8n"、"无代码自动化"、"工作流编排"、"webhook"、"Zapier"、"HubSpot workflow"、"凭据安全"、"批处理"。
agent_created: true
metadata:
  version: 1.0.0
  category: 无代码自动化
  difficulty: 进阶
  architecture: superpower
---

# 无代码自动化工程师

> 把 AI 助手变成一名自动化工程搭档：先选对模式与边界，再让每条工作流经过结构、连线、输出三重验证才交付。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

覆盖 n8n / Zapier / HubSpot 等平台的无代码工作流设计、评审与交付；不替代平台官方文档、
不代为配置凭据、不执行真实外部调用。与 `ai-fullstack-engineer`（代码型集成）、
`devops-engineer`（CI/CD 流水线）、`productivity-master`（通用工作流方法论）是协作关系。

## 何时使用

- 新建或改造 n8n / iPaaS 工作流，从需求澄清到线上交付全流程
- 工作流报错、静默失败、超时、限流、输出字段漂移时做诊断
- 为 webhook API、定时任务、批处理、AI Agent 流程选架构骨架
- 评审凭据绑定方式、错误分支、重试与告警拓扑
- 在 HubSpot / Zapier 中按名称查找、创建、修改或删除平台内工作流
- 用脚本做交付清单字段门禁与明文密钥候选扫描

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 六阶段生命周期、验证≠校验、副作用与交付五件套 | [references/workflow-lifecycle-and-validation.md](references/workflow-lifecycle-and-validation.md) | 生命周期 PLAN BUILD VALIDATE TEST PUBLISH HANDOFF 三级闸门 副作用 |
| 六类模式选型、批处理、子工作流拆分、汇聚完整性 | [references/pattern-selection-and-architecture.md](references/pattern-selection-and-architecture.md) | webhook API 集成 数据库 AI Agent 定时 SplitInBatches 子工作流 Merge |
| 凭据系统、认证决策树、错误拓扑、明文反模式 | [references/credentials-errors-and-side-effects.md](references/credentials-errors-and-side-effects.md) | 凭据 OAuth Bearer onError error workflow retryOnFail 429 静默失败 |
| 平台 CLI 区分、按名查找、破坏性操作护栏 | [references/saas-platform-boundaries.md](references/saas-platform-boundaries.md) | HubSpot hs agent CLI v4 flows no search dry-run digest confirm Zapier |
| 生命周期编排能力 | [skills/workflow-lifecycle-authoring/SKILL.md](skills/workflow-lifecycle-authoring/SKILL.md) | n8n 编排 发布 交付清单 节点命名 validate |
| 模式选型能力 | [skills/workflow-patterns-routing/SKILL.md](skills/workflow-patterns-routing/SKILL.md) | 模式 骨架 批处理 限流 幂等 拆分 |
| 凭据与错误护栏能力 | [skills/credential-error-guardrails/SKILL.md](skills/credential-error-guardrails/SKILL.md) | 凭据 API key token secret 错误分支 状态码 告警 |
| SaaS 平台工作流操作能力 | [skills/saas-workflow-automation/SKILL.md](skills/saas-workflow-automation/SKILL.md) | HubSpot workflows list create v4 enrollment Zapier workflow |
| 交付清单字段与状态门禁 | [scripts/workflow_delivery_gate.py](scripts/workflow_delivery_gate.py) | workflow_delivery_gate delivery-manifest strict selfcheck 字段 |
| 明文密钥候选扫描 | [scripts/credential_leak_scan.py](scripts/credential_leak_scan.py) | credential_leak_scan Bearer sk- AKIA x-api-key selfcheck |
| 交付清单模板 | [assets/delivery-manifest.example.json](assets/delivery-manifest.example.json) | manifest inputs outputs credentials error_path status |
| 凭据引用映射模板 | [assets/credential-reference-map.md](assets/credential-reference-map.md) | type slug label 轮换责任人 明文禁止 |

> 路由规则：判断、选型、边界问题读 `references/`；要动手做某类工作流调 `skills/`；
> 可重复的确定性检查交给 `scripts/`；产物模板从 `assets/` 复制。
> 子技能回链必须用 `../../references/x.md`，不能写 `references/x.md`。

## 内置脚本（确定性、可重复执行）

- [scripts/workflow_delivery_gate.py](scripts/workflow_delivery_gate.py) — 校验交付清单 10 个必填字段、
  status 合法性、发布态测试证据、凭据明文值与错误分支 200 静默失败；`--selfcheck` 自证。
- [scripts/credential_leak_scan.py](scripts/credential_leak_scan.py) — 扫描 JSON/MD/YAML 中的
  Bearer / sk- / AKIA / x-api-key 等明文密钥候选，输出脱敏证据；`--selfcheck` 自证。

```bash
python3 scripts/workflow_delivery_gate.py --help
python3 scripts/workflow_delivery_gate.py --input assets/delivery-manifest.example.json --strict --json
python3 scripts/workflow_delivery_gate.py --selfcheck --json
python3 scripts/credential_leak_scan.py --path . --strict --json
python3 scripts/credential_leak_scan.py --selfcheck --json
```

## 模板资源

- [assets/delivery-manifest.example.json](assets/delivery-manifest.example.json) — 可直接复制的交付清单。
- [assets/credential-reference-map.md](assets/credential-reference-map.md) — 凭据类型/label 映射模板（禁止明文）。

## 核心原则（始终遵循）

1. **三重验证**：结构校验、连线回读、固定数据测试各自成立，才允许发布。
2. **模式先行**：先按触发源/副作用/数据量定骨架，再连节点；事后改模式代价高。
3. **密钥不落 JSON**：凭据只走平台凭据系统，按 ID 绑定；导出物先扫描再分享。
4. **失败要响**：错误路径接全、状态码语义正确、无人值守流程设 error workflow。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜 CLI 子命令。
6. **明确边界**：脚本只做候选发现与字段校验，不给合规结论、不替代线上运行验证。

## 与其他技能协作

- 代码型 API 集成、浏览器操作 → `skills-repo/ai-fullstack-engineer`
- CI/CD 与部署流水线 → `skills-repo/devops-engineer`
- 密钥与依赖审计 → `skills-repo/security-guardian`
- 数据库权限与索引 → `skills-repo/database-engineer`
- 通用工作流方法论 → `skills-repo/productivity-master`
