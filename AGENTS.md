# AGENTS.md — Agent 使用指引

## 定位

`no-code-automation-engineer` 覆盖 n8n / Zapier / HubSpot 等平台的无代码自动化工程：
工作流生命周期、模式选型、凭据与错误护栏、SaaS 平台内置工作流操作。
superpower 架构：根 `SKILL.md` 是唯一入口，只做路由；方法论在 `references/`，
可独立安装的能力在 `skills/`，确定性任务在 `scripts/`，模板在 `assets/`。

## 加载顺序

1. 先读根 `SKILL.md` 的「何时使用」与能力索引表，判断任务属于哪一类。
2. 判断/选型/边界问题 → 读对应 `references/*.md`（按需一篇，不全文加载）。
3. 具体动手做某类工作流 → 调 `skills/<name>/SKILL.md`。
4. 重复、确定性检查 → 跑 `scripts/*.py`，先看 `--help`，再用 `--strict --json`。
5. 产物模板 → 从 `assets/` 复制后填写，不凭记忆重写字段。

## 关键约定

- 子技能回链 references 必须用 `../../references/x.md`（从 `skills/<name>/` 出发），
  写成 `references/x.md` 会解析到不存在的路径。
- 每次 update/create 工作流后回读连线对象；结构校验通过不代表连线正确。
- 凭据只写 type 与 label，不写明文值；`credential_leak_scan.py` 命中必须人工确认。
- 错误路径状态码语义：调用方错 4xx，己方/上游错 5xx；返回 200 属静默失败。
- 测试阶段对 Code / Execute Command / 文件操作 / 子工作流 / Data Tables 默认视为真实执行，
  有用户可见副作用前必须先询问。
- HubSpot 的 `hubspot`（agent CLI）与 `hs`（developer CLI）是两套对象，不可混用；
  命令参数以各 CLI 当前 `--help` 为准。

## 门禁

改动后必须全部 RC=0 才可提交：

```bash
S=/Users/hope/skills-repo/skills-repo-admin/skills/transform-superpower/scripts
python3 $S/audit_architecture.py --repo no-code-automation-engineer --strict
python3 $S/audit_readme_gates.py --repo no-code-automation-engineer --strict
python3 $S/audit_link_integrity.py --repo no-code-automation-engineer --strict
python3 scripts/workflow_delivery_gate.py --selfcheck --json
python3 scripts/credential_leak_scan.py --selfcheck --json
```

## 边界

不代为配置凭据、不执行真实外部调用、不给合规结论、不批量删除未经确认的对象。
跨仓协作：代码型集成 → `ai-fullstack-engineer`；CI/CD → `devops-engineer`；
密钥与依赖审计 → `security-guardian`；通用工作流方法论 → `productivity-master`。
