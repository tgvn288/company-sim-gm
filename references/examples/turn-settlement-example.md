# 回合结算示例

## 输入摘要

- 期初现金：100万元。
- 玩家行动：承接企业数据看板项目 1 点；启动产品化 CRM 插件 2 点。
- 可用产能：研发 6，设计 4，营销 3。
- 本回合投入：研发 4，设计 2，营销 2。
- 收入到账：10万元。
- 固定成本：8万元。
- 融资到账：25万元。
- 资本支出：5万元。

## 结算

```text
期末现金 = 100万 + 10万 - 8万 + 25万 - 5万 = 122万
```

融资裁定：

```text
出让股份比例 = 25万 /（500万 + 25万）= 4.7619047619%
```

估值从 500 万变为 725 万，依据是：融资定价、产品化路线启动、SaaS 时代资本环境仍接受增长叙事。

## 校验

结算前生成或更新 turn.json，然后运行：

```text
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/valid-turn.json
```

通过后再输出 gm-output-template.md 中的核心数值面板，并写入 Markdown 存档、state.json 和回合日志。
