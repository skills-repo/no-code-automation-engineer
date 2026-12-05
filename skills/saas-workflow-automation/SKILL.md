---
name: saas-workflow-automation
description: >-
  SaaS 平台内置工作流自动化操作：HubSpot v4 flows 的 list/get/create/update/delete、
  Zapier workflows 的查看与修复、按名称查找（list | jq）、dry-run/digest/confirm 的破坏性操作护栏；
  区分 agent CLI 与 developer CLI，避免改错对象。
  触发词："HubSpot workflow"、"Zapier workflow"、"flows API"、"workflows list"、"workflow create"、"自动化流程"、"CRM 自动化"。
source:
  type: derived
  repo: HubSpot/agent-cli-skills
  path: workflow-automation/SKILL.md
  version: 1.0.0
  updated: 2026-12-06
  upstream: https://github.com/HubSpot/agent-cli-skills/blob/main/workflow-automation/SKILL.md
  derives_from: "改编自 HubSpot 官方 workflow-automation（skills.sh 2017 installs，Apache-2.0，仓库 pushed 2026-10-28）：保留 v4 flows CLI 子命令、无 search 的按名查找、dry-run/digest/confirm 护栏与分支汇聚坑；本地化重写并补 Zapier 侧对照与能力边界。"
metadata:
  author: skills-repo
  category: 无代码自动化
  difficulty: 进阶
  version: 1.0.0
---

# SaaS 平台工作流操作

> 平台自带自动化和通用 iPaaS 是两套对象：先确认"改哪个平台的哪一种 flow"，再动 CLI。

## 何时使用

- 在 HubSpot / Zapier 中列、查、建、改、删工作流或自动化流程
- 用户说"帮我建个自动化 / 找到那个 flow / 停用这条流程"
- 需要按名称定位工作流、批量修改、做删除前的 dry-run
- 需要判断某需求该用平台原生 flow 还是通用 iPaaS 编排

## 分清 CLI（HubSpot）

- **`hubspot`** = HubSpot agent CLI，管理 CRM 数据与自动化，有
  `hubspot workflows list|get|create|update|delete`。
- **`hs`** = HubSpot developer CLI（`@hubspot/cli`），做主题、模块、serverless、私有 App，
  **不能**创建或管理工作流记录。

混淆两者是最高频错误。以下命令以各 CLI 的 `--help` 为权威来源，参数漂移时以 help 为准。

## 按名称查找（无 search）

`hubspot workflows` 只有五个子命令，**没有 `search`**。按名称查找用 list 过滤：

```bash
hubspot auth login                       # 用户 OAuth，需授予 automation scope
# 或 export HUBSPOT_ACCESS_TOKEN=<service-key>   # 服务密钥方式
hubspot workflows list | jq '.results[] | select(.name == "目标名称")'
```

认证：v4 flows API 接受用户 token 与服务密钥；`automation` scope 现已是 CLI 可申请 scope。

## 创建与修改的安全顺序

1. 先 `get` 现有 flow，确认分支与 enrollment 条件，不要盲目覆盖。
2. 用 JSON 文件描述 action graph；分支汇聚时多个 `connection.nextActionId` 指向同一后续动作。
3. **full-PUT 陷阱**：create/update 是整体替换，缺失字段等于删除；改前先 get 完整对象。
4. 删除与批量修改先 dry-run，输出 digest 供人确认，再执行。

Zapier 侧的 `workflows` CLI 同样提供 create/list/doctor/history/install/modify 等子命令，
定位思路一致；两者差异见
[references/saas-platform-boundaries.md](../../references/saas-platform-boundaries.md)。

## 与通用 iPaaS 的边界

- 平台原生 flow 适合"数据都在同一平台内、触发条件由平台提供"的场景；
- 跨多 SaaS、需要复杂转换与自定义编排的场景交给 [skills/workflow-patterns-routing/SKILL.md](../workflow-patterns-routing/SKILL.md)；
- 不要把密钥写进任一平台的 flow JSON；凭据规范见
  [skills/credential-error-guardrails/SKILL.md](../credential-error-guardrails/SKILL.md)。

## 边界

本能力只操作平台工作流对象本身：不替用户授权、不批量删除未经确认的对象、
不声称覆盖 classic v3 工作流或 developer CLI 项目。
