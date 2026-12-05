# no-code-automation-engineer · 无代码自动化工程技能库

面向 n8n / Zapier / HubSpot 等平台的 superpower 技能库（L1 路由 + L2 playbook + L3 子技能 + L4 脚本 + L5 模板）。
覆盖工作流六阶段生命周期、六类架构模式选型、凭据与错误护栏、SaaS 平台内置工作流操作，
用确定性门禁把"能连节点"升级为"结构、连线、输出三重验证且边界清楚"的自动化交付。

聚焦**无代码 / iPaaS 自动化工程**，不替代平台官方文档、不代为配置凭据、不执行真实外部调用。
与 `skills-repo/ai-fullstack-engineer`（代码型集成）、`skills-repo/devops-engineer`（CI/CD）、
`skills-repo/productivity-master`（通用工作流方法论）协作而非重叠。

## 安装

```bash
# 整库安装（推荐）—— 路由层 + 全部 references/scripts/assets + 子技能
npx skills add skills-repo/no-code-automation-engineer

# 单技能安装 —— 只要某一个细粒度能力
npx skills add skills-repo/no-code-automation-engineer@workflow-lifecycle-authoring
npx skills add skills-repo/no-code-automation-engineer@workflow-patterns-routing
npx skills add skills-repo/no-code-automation-engineer@credential-error-guardrails
npx skills add skills-repo/no-code-automation-engineer@saas-workflow-automation
```

> 若 `@` 语法在个别环境失效（根技能遮蔽），可用子路径 URL，例如：
> `npx skills add https://github.com/skills-repo/no-code-automation-engineer/tree/main/skills/workflow-lifecycle-authoring`

## 技能清单

| 子技能 | 说明 | 来源 |
|--------|------|------|
| `workflow-lifecycle-authoring` | 六阶段生命周期、三级验证闸门、副作用与交付五件套 | derived ← n8n-io/skills 官方（3.4K installs，Apache-2.0） |
| `workflow-patterns-routing` | 六类架构模式、批处理、子工作流拆分、汇聚完整性 | derived ← czlonkowski/n8n-skills（12.7K installs，MIT） |
| `credential-error-guardrails` | 凭据系统、认证决策树、错误拓扑、明文反模式 | derived ← n8n-io/skills 官方（2.8K installs，Apache-2.0） |
| `saas-workflow-automation` | HubSpot v4 flows CLI、按名查找、破坏性操作护栏 | derived ← HubSpot/agent-cli-skills（2.0K installs，Apache-2.0） |

4 个子技能全部为 `derived`（100% ≥ 75%）。上游仓库均经 `gh api` 核实 90 天内活跃，
技能路径经 `git/trees/HEAD?recursive=1` 实测；详见决策记录。

## 目录结构

```
no-code-automation-engineer/
├── SKILL.md                                   # L1 路由层
├── references/                                # L2 深层 playbook
│   ├── workflow-lifecycle-and-validation.md   # 六阶段与三级闸门
│   ├── pattern-selection-and-architecture.md  # 六类模式与批处理
│   ├── credentials-errors-and-side-effects.md # 凭据、错误拓扑、副作用
│   └── saas-platform-boundaries.md            # 平台 CLI 与操作护栏
├── skills/                                    # L3 细粒度子技能（4 个）
├── scripts/                                   # L4 确定性门禁
│   ├── workflow_delivery_gate.py              # 交付清单字段与状态校验
│   └── credential_leak_scan.py                # 明文密钥候选扫描
├── assets/                                    # L5 模板
│   ├── delivery-manifest.example.json
│   └── credential-reference-map.md
├── AGENTS.md
├── LICENSE
└── .gitignore
```

## 确定性门禁

```bash
python3 scripts/workflow_delivery_gate.py --selfcheck --json
python3 scripts/workflow_delivery_gate.py --input assets/delivery-manifest.example.json --strict --json
python3 scripts/credential_leak_scan.py --selfcheck --json
python3 scripts/credential_leak_scan.py --path . --strict --json
```

两个脚本均支持 `--help` / `--json` / `--strict` / `--selfcheck`；`--selfcheck` 用内置好/坏样本自证门禁有效。
脚本只做字段校验与候选发现，不代替线上运行验证，也不构成合规结论。

## 边界与安全

- 密钥只走平台凭据系统，按 ID 绑定；导出物先扫描再分享；聊天中不接收明文密钥。
- 错误路径必须接全且状态码语义正确；无人值守流程必须设 error workflow。
- TEST 阶段：Code / Execute Command / 文件操作 / 子工作流 / Data Tables 默认真实执行，先确认副作用。
- 破坏性操作（删除 / 批量修改）先 dry-run，输出 digest 经人确认再执行。
- 不声称满足任何合规认证；这类结论由平台所有方 / 法务合规负责人出具。

## License

MIT
