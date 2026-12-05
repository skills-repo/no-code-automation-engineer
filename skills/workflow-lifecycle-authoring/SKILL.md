---
name: workflow-lifecycle-authoring
description: >-
  无代码工作流的六阶段生命周期：PLAN 需求与复用盘点、BUILD 节点与连线编排、
  VALIDATE 结构校验与连线回读、TEST 固定数据与副作用确认、PUBLISH 发布、
  HANDOFF 交付说明；用「校验不等于验证」的三级闸门阻止看起来完成但线上失效的工作流。
  触发词："n8n"、"工作流生命周期"、"编排"、"validate workflow"、"publish workflow"、"交付"。
source:
  type: derived
  repo: n8n-io/skills
  path: skills/n8n-workflow-lifecycle-official/SKILL.md
  version: 1.0.0
  updated: 2026-12-06
  upstream: https://github.com/n8n-io/skills/blob/main/skills/n8n-workflow-lifecycle-official/SKILL.md
  derives_from: "改编自 n8n 官方 n8n-workflow-lifecycle-official（skills.sh 3373 installs，Apache-2.0）：保留六阶段与「validate + details + test 三级闸门」；本地化重写并补中文交付清单与确定性门禁。"
metadata:
  author: skills-repo
  category: 无代码自动化
  difficulty: 进阶
  version: 1.0.0
---

# 工作流生命周期编排

> 无代码工作流不是"把节点连起来"就结束；发布前必须让结构、连线与真实输出都被独立验证过一次。

## 何时使用

- 新建或改造 n8n / 同类 iPaaS 工作流，从需求到线上交付
- 工作流"看起来完成"但线上报错、卡住、静默丢数据
- 需要判断能否发布、是否需要补测试、交付要给下游什么说明
- 复用已有工作流或子工作流，规划文件夹/项目归属

## 六阶段（不可跳步）

1. **PLAN** — 澄清需求、盘点已有工作流与子工作流、确认归属目录。
2. **BUILD** — 编写节点与连线；单节点调试用局部校验，不替代全图校验。
3. **VALIDATE** — 全图结构校验 + 连线对象回读；确认每个节点的凭据由用户配置。
4. **TEST** — 用固定样例数据跑通；有副作用的节点先询问用户再执行。
5. **PUBLISH** — 仅在 VALIDATE 与 TEST 都干净后发布。
6. **HANDOFF** — 交付触发方式、返回值、告警项与维护须知。

最常见的三个跳步：先写代码再问需求；用户侧凭据未配置就测试；校验通过就发布。

## 三级闸门（校验 ≠ 验证 ≠ 测试）

结构校验只检查缺参、类型错、引用不存在的节点。它**不**检查：

- 连线对象中的静默丢线（`.to()` 嵌在 `.add()` 内）
- 扇出被折叠成单连接、Merge 索引错位
- 错误输出接了线但未设置 `onError: 'continueErrorOutput'`
- 参数语法合法但语义错误（错误的表格 ID / 列名）

真实闸门是三条同时成立：

1. 结构校验通过；
2. 回读连线对象与设计意图一致；
3. 代表性固定数据运行输出符合预期。

只有三者都成立才允许发布。完整判据见
[references/workflow-lifecycle-and-validation.md](../../references/workflow-lifecycle-and-validation.md)。

## 副作用边界

触发器、凭据节点、HTTP 请求节点可被固定数据自动 pin；Code、Edit Fields、If、Wait、
Execute Command、文件操作、子工作流调用、Data Tables **会真实执行**。运行前逐项确认
是否会产生用户可见副作用，不确定就问。

## 交付清单（HANDOFF 必答）

- 触发方式：webhook 路径 / 定时表达式 / 手动
- 输入与输出字段：最少一个成功样例与一个失败样例
- 凭据类型清单：用户需在界面创建的类型（不接收聊天里的明文密钥）
- 告警与错误工作流：谁接收、什么条件触发
- 已知限制：未覆盖节点、未配置目录、未实现的分支

## 确定性门禁

```bash
python3 scripts/workflow_delivery_gate.py --help
python3 scripts/workflow_delivery_gate.py --input assets/delivery-manifest.example.json --strict --json
python3 scripts/workflow_delivery_gate.py --selfcheck --json
```

脚本只校验交付清单字段完整性与状态一致性，不代替线上运行验证。

## 边界

本能力编排工作流生命周期，不做凭据明文托管、不执行真实外部调用、不声称线上正确性。
安全与错误分支见 [skills/credential-error-guardrails/SKILL.md](../credential-error-guardrails/SKILL.md)。
