# 模式选型与架构 playbook

> 六种模式不是"模板库"，而是六种错误边界与观测形态。先定模式，再定节点。

适用技能：`workflow-patterns-routing`。

## 1. 模式速查与选型键

| 模式 | 选型键（命中任一） | 骨架 | 主要失败模式 |
|------|-------------------|------|-------------|
| Webhook 处理 | 外部系统推数据进来 | Webhook → 校验 → 转换 → 响应/通知 | 超时、4xx/5xx 语义错 |
| HTTP API 集成 | 主动拉 REST 数据 | 触发 → HTTP → 转换 → 动作 → 错误分支 | 429 限流、字段漂移 |
| 数据库操作 | 读写库、同步 | 定时 → 查询 → 转换 → 写入 → 复核 | 全表扫、幂等缺失 |
| AI Agent | 需要模型+工具+记忆 | 触发 → Agent(Model+Tools+Memory) → 输出 | 工具副作用、成本失控 |
| 定时任务 | cron / 周期拉取 | 定时 → 拉取 → 处理 → 投递 → 日志 | 重入、时区、漏跑 |
| 批处理 | 数据量大、有 API 配额 | 准备 → SplitInBatches → 逐批处理 → 累积 → 聚合 | 断点、内存、限流 |

选型三问：谁触发？有没有副作用？数据量级？三问答完模式基本唯一。

## 2. 每种模式的最小骨架

### Webhook 处理

```
Webhook ──> Validate(字段/签名) ──> Transform ──> Respond to Webhook(200)
                  └── error ──> Respond to Webhook(4xx 结构化错误)
```

双路径必须都收敛到 Respond，否则调用方超时。调用方错用 4xx，己方错用 5xx。

### HTTP API 集成

```
Schedule/Manual ──> HTTP Request(retryOnFail) ──> Transform ──> Store/Notify
                            └── error ──> 记录 + 告警
```

上游字段漂移是最常见的静默错误：对关键字段加断言，缺失就走错误分支而非输出 null。

### 数据库操作

```
Schedule ──> Query(限定增量窗口) ──> Transform ──> Upsert(幂等键) ──> Verify
```

增量同步必须记录水位（时间戳/游标），Upsert 用业务幂等键，避免重跑产生重复数据。

### AI Agent

```
Trigger ──> AI Agent
              ├── Model（成本/上下文上限）
              ├── Tools（只读优先；写工具需审批）
              └── Memory（范围与过期）
         ──> Output(结构化) ──> 人工/下游
```

工具调用会造成真实副作用；写工具默认关闭或要求人工确认。成本与 token 上限必须显式设置。

### 定时任务

```
Schedule(时区+重叠策略) ──> Fetch ──> Process ──> Deliver ──> Log
```

重叠策略必须明确（跳过 / 排队 / 加锁）。时区用显式 IANA 名，不用服务器默认。

### 批处理

```
Prepare ──> SplitInBatches(batchSize) ──> Process per batch ──> Accumulate ──> Aggregate
```

batchSize 按上游配额与单批耗时定；跨批失败要能定位到批次，避免整批重跑产生副作用。

## 3. 拆子工作流的判据

- 同一逻辑被 ≥2 个流程使用 → 拆。
- 子工作流入参/出参 schema 必须显式；父流程要能观测子流程失败。
- 需要独立版本、独立权限或独立错误策略的逻辑 → 拆。
- 拆完仍要保持模式边界：不要把一个 Webhook 模式和定时任务模式塞进同一巨型流程。

## 4. 分支汇聚与连接完整性

- 多分支汇聚时，多个 `connection.nextActionId` 指向同一后续动作，保证只执行一次。
- 每次 update 后回读 connections：结构校验不会发现静默丢线。
- Merge 节点索引与分支顺序绑定，调整分支顺序必须同步调整索引。

## 5. 性能与成本门禁

| 症状 | 优先排查 | 处理 |
|------|---------|------|
| 运行慢、429 多 | 逐项 API 调用 | `SplitInBatches` + batchSize + retryOnFail |
| 内存涨、卡死 | all-items 模式放大 | 分批转换或逐项流式处理 |
| AI 成本高 | 无上限 Agent 循环 | 设 max iterations / token 上限、只读工具优先 |
| 定时重复执行 | 重叠策略缺失 | 加锁或跳过重叠运行 |

## 6. 边界

本文提供模式骨架与选型判据，不含具体节点参数值、不做容量规划承诺、
不替用户连接真实账户。配置落地前以平台当前文档与 CLI `--help` 为准。
