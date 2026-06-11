# 机器状态层

本文件定义 `state.json` 和 `turn.json` 的职责。Markdown 存档继续作为人类可读明细，JSON 用于机器校验和脚本检查。

## 文件职责

| 文件 | 职责 | 更新时机 |
|---|---|---|
| templates/state.json | 当前状态快照模板，用于每局复制到 `公司模拟/{公司名称}/state.json` | 新开局创建；每回合期末同步 |
| templates/turn.json | 单回合输入/输出模板，用于记录本回合结算 | 每回合结算时生成或更新 |
| 财务台账.md | 财务流水明细来源 | 每回合追加 |
| 股权结构.md | 股权、投票权、分红权明细来源 | 融资、期权、控制权变化时更新 |

## `state.json` 顶层结构

`state.json` 至少包含：

| 字段 | 类型 | 说明 |
|---|---|---|
| schema_version | string | 状态结构版本 |
| company | object | 公司名称、行业、CEO 特长、回合单位、胜利目标 |
| current_time | object | 当前回合、年月、时代 |
| financials | object | 现金、收入、成本、负债、估值、PE、市场份额 |
| equity | object | 持有人、实股、投票权、分红权、特殊权利说明 |
| resources | object | CEO 行动点、研发/设计/营销产能 |
| team | array | 员工、岗位、能力、忠诚、薪资、特长、产能 |
| projects | array | 订单、产品、技术研发的进度和风险 |
| market | object | 行业周期、资本环境、监管、消费者、全球化 |
| competitors | array | 主要竞争对手、策略、威胁等级 |
| risks | array | 现金流、负债、控制权、人才、监管、竞争、时代淘汰 |
| notes | array | 需要人工解释的裁定或未结构化信息 |

## `turn.json` 顶层结构

`turn.json` 表示单回合结算输入/输出，至少包含：

| 字段 | 类型 | 说明 |
|---|---|---|
| schema_version | string | 回合结构版本 |
| turn | object | 回合编号、年月、回合单位 |
| beginning_state | object | 期初关键状态，至少包含现金、估值、行动点、产能 |
| player_actions | array | 玩家行动和行动点消耗 |
| random_event | object | 随机事件、触发条件、影响、需要更新的文件 |
| capacity_allocation | object | 可用产能、已用产能、分配明细 |
| financial_changes | object | 收入、支出、融资/贷款流入、还款、资本支出 |
| equity_changes | object | 融资轮、期权池、投票权或分红权变化 |
| project_changes | array | 项目进度变化 |
| valuation_change_basis | array | 估值变化依据 |
| ending_state | object | 期末关键状态，至少包含现金、估值、行动点、产能 |
| files_updated | array | 本回合实际写入或更新的文件 |

## 比例字段规范

机器状态中股权比例建议使用小数：

| 表示 | 含义 |
|---:|---|
| 1.0 | 100% |
| 0.8 | 80% |
| 0.2 | 20% |

校验脚本同时兼容 1.0 合计和 100 合计，但同一文件中应保持一种表示方式。

## 同步规则

- `state.json` 是当前快照，不替代 Markdown 明细。
- `财务台账.md` 和 `股权结构.md` 是财务、股权细节的追溯来源。
- 每回合结算后，Markdown 与 `state.json` 必须同步更新。
- 对用户说“已更新文件”前，必须实际写入文件。
- 如果 JSON 与 Markdown 冲突，先用明细文件和回合日志修复，再更新 `state.json`。
