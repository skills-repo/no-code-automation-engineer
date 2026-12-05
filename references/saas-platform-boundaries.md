# SaaS 平台自动化边界 playbook

> 通用 iPaaS 与平台内置自动化不是同一对象。先定位"哪个平台的哪一种 flow"，再选操作路径。

适用技能：`saas-workflow-automation`。

## 1. 什么时候用哪条路

| 需求 | 首选 | 理由 |
|------|------|------|
| 跨多个 SaaS、复杂转换、自定义编排 | 通用 iPaaS（n8n 等） | 连接与转换自由度最高 |
| 数据与触发都在同一 SaaS 内 | 平台原生 flow | 无需额外基础设施，权限模型一致 |
| 只查/改平台内已有 flow 状态 | 平台 agent CLI | 直接操作对象，走审计轨迹 |
| 平台开发项目（主题/模块/私有 App） | developer CLI | 与工作流记录是两套对象 |

## 2. HubSpot 两套 CLI 的区分

- `hubspot`（agent CLI）：CRM 数据 + 自动化；`workflows list|get|create|update|delete` 管理 v4 flows。
- `hs`（developer CLI, `@hubspot/cli`）：主题、模块、serverless、UI 扩展、私有 App；
  **不**创建或管理工作流记录。

混淆后果：用错 CLI 时命令不存在或改错对象。执行前用 `hubspot workflows --help` /
`hs --help` 确认当前版本的真实子命令；参数漂移以 help 为权威。

v4 flows 不接受 classic v3 contact-based workflow 的操作；遇到 v3 要先确认迁移路径。

## 3. 按名称查找（无 search 子命令）

`hubspot workflows` 只有 list/get/create/update/delete，**没有 search**。
按名称定位必须 list 后过滤：

```bash
hubspot workflows list | jq '.results[] | select(.name == "目标名称") | {id, name}'
```

返回多条时问用户，不按"第一个匹配"猜。

## 4. 认证与最小权限

两种认证都可用于 `hubspot workflows`：

- `hubspot auth login`：用户 OAuth，授予 `automation` scope；
- `HUBSPOT_ACCESS_TOKEN`：服务密钥，适合无人值守脚本。

原则：只读查询用最小 scope；批量/删除操作需显式确认；服务密钥不进版本库。
密钥规范见 [credentials-errors-and-side-effects.md](credentials-errors-and-side-effects.md)。

## 5. 创建/更新/删除护栏

1. **先 get 后改**：create/update 是 full-PUT 整体替换，缺失字段等于删除。
2. **enrollment 与分支**：确认 enrollment 触发条件；分支汇聚时多个
   `connection.nextActionId` 指向同一后续动作，避免重复执行。
3. **dry-run → digest → confirm**：破坏性操作先输出将被改动的对象摘要，人确认后执行。
4. **删除留痕**：记录对象 ID、名称、操作者与理由；不做未经确认的批量删除。
5. **改后回读**：update 后重新 get，确认字段与意图一致。

Zapier 侧 `workflows` CLI（create/list/doctor/history/install/modify 等）定位思路一致：
先 list 定位、再 doctor 检查、最后修改；不要在未知 ID 上直接改。

## 6. 与通用 iPaaS 的交接

- 平台 flow 做不到的转换（多源合并、复杂条件、自定义错误拓扑）→ 迁到通用 iPaaS；
- 通用 iPaaS 已有等价节点时优先平台原生，减少连接与凭据数量；
- 同一业务逻辑不要两边各实现一份，避免状态不一致。

## 7. 边界

本文不替用户授权、不批量删除未经确认的对象、不覆盖 classic v3 或 developer CLI 项目。
具体命令与参数以各 CLI 当前 `--help` 为准。
