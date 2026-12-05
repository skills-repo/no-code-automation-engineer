---
name: workflow-patterns-routing
description: >-
  无代码工作流的六种架构模式选型：Webhook 处理 / HTTP API 集成 / 数据库操作 /
  AI Agent / 定时任务 / 批处理；按触发源、副作用与数据量选择骨架，
  并用子工作流复用、分批与聚合避免"能跑但慢且不可维护"的流程。
  触发词："webhook"、"API 集成"、"批处理"、"定时任务"、"SplitInBatches"、"子工作流"、"模式选型"。
source:
  type: derived
  repo: czlonkowski/n8n-skills
  path: skills/n8n-workflow-patterns/SKILL.md
  version: 1.0.0
  updated: 2026-12-06
  upstream: https://github.com/czlonkowski/n8n-skills/blob/main/skills/n8n-workflow-patterns/SKILL.md
  derives_from: "改编自 czlonkowski/n8n-skills 的 n8n-workflow-patterns（skills.sh 12748 installs，MIT，仓库 pushed 2026-11-18）：保留六类真实工作流模式与批处理结构；本地化重写并补模式选型决策表。"
metadata:
  author: skills-repo
  category: 无代码自动化
  difficulty: 进阶
  version: 1.0.0
---

# 工作流模式选型

> 先选骨架再连节点：模式决定了错误边界、重试策略和观测点，事后补比一开始就选对贵得多。

## 何时使用

- 用户要求"做一个自动化 / 接个 API / 定时跑个数"，但未指定结构
- 工作流节点越来越多、运行变慢、需要分批或并发
- 需要判断该做成单流程还是拆子工作流
- Webhook、队列、定时任务等无人值守场景需要固定骨架

## 六种核心模式

| 模式 | 触发 → 骨架 → 收尾 | 关键风险 |
|------|-------------------|---------|
| Webhook 处理 | Webhook → 校验 → 转换 → 响应/通知 | 响应超时、4xx/5xx 语义错 |
| HTTP API 集成 | 触发 → HTTP → 转换 → 动作 → 错误分支 | 限流 429、上游字段漂移 |
| 数据库操作 | 定时 → 查询 → 转换 → 写入 → 复核 | 全表扫、幂等缺失 |
| AI Agent | 触发 → Agent(模型+工具+记忆) → 输出 | 工具副作用、成本失控 |
| 定时任务 | 定时 → 拉取 → 处理 → 投递 → 日志 | 重入、时区、漏跑 |
| 批处理 | 准备 → SplitInBatches → 逐批处理 → 累积 → 聚合 | 断点续跑、内存膨胀 |

完整模式说明与分支收敛写法见
[references/pattern-selection-and-architecture.md](../../references/pattern-selection-and-architecture.md)。

## 选型决策（先问三句）

1. **谁触发**：外部请求（Webhook/API）、时间（定时）、还是数据变更（DB/队列）？
2. **有没有副作用**：写库、发消息、调用第三方写接口？有则必须先设计错误与幂等边界。
3. **数据量级**：单条、数百、还是上万？超过单批处理阈值就用 `SplitInBatches` + 聚合。

## 复用与拆分

- 同一段逻辑被 ≥2 个工作流使用 → 拆子工作流，统一版本与错误处理。
- 拆分时明确入参与出参 schema；子工作流的失败必须能被父流程观测。
- 不要把"所有分支"塞进一个巨型流程：模式不同则拆开，用事件或子工作流串联。

## 性能陷阱

- 逐项调用 API 且未分批 → 触发限流；先 `SplitInBatches` 并配置 `batchSize`。
- 全量 items 模式与 per-item 模式混用 → 字段错位；转换前明确当前模式。
- 分支汇聚处 `connection.nextActionId` 指向同一后续动作，避免重复执行。

## 边界

本能力给出模式骨架与选型判断，不提供具体节点参数值、不连接真实账户、不做容量规划承诺。
生命周期闸门见 [skills/workflow-lifecycle-authoring/SKILL.md](../workflow-lifecycle-authoring/SKILL.md)，
错误与凭据见 [skills/credential-error-guardrails/SKILL.md](../credential-error-guardrails/SKILL.md)。
