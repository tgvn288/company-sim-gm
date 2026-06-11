# company-sim-gm

`company-sim-gm` 是一个 Codex skill，用于主持长期公司经营文字模拟游戏。它可以运行创业、公司经营、融资股权、项目研发、团队产能、市场竞争、时代更迭、危机收购和 IPO 等商业模拟。

这个 skill 的核心目标是让文字模拟既有叙事沉浸感，也能保持财务、股权、行动点和产能的长期可追踪。

## Features

- 公司创业与经营模拟
- 回合制财务结算
- 融资、估值、股权和控制权追踪
- 团队能力、忠诚度、薪资和产能管理
- 外部订单、自主产品和核心技术研发
- 时代、市场、监管和竞争对手事件
- 危机、收购、资产折价和整合规则
- Markdown 存档模板，适合长期游玩
- `state.json` / `turn.json` 机器状态模板
- Python 脚本校验现金流、股权、行动点、产能和融资稀释

## Trigger Phrases

Codex 重启并加载 skill 后，可以用这些方式触发：

```text
/company-sim
/公司模拟
/商业模拟
/创业模拟
/公司崛起
开始公司经营游戏
继续公司模拟
结算本回合
我要开一家公司
模拟创业
模拟融资
```

## Installation

将本仓库克隆或复制到 Codex skills 目录。

macOS / Linux:

```bash
git clone https://github.com/<your-username>/company-sim-gm.git ~/.codex/skills/company-sim-gm
```

Windows PowerShell:

```powershell
git clone https://github.com/<your-username>/company-sim-gm.git "$env:USERPROFILE\.codex\skills\company-sim-gm"
```

安装后重启 Codex，让新 skill 生效。

## Skill Structure

```text
company-sim-gm/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── core-rules.md
│   ├── startup-flow.md
│   ├── startup-profiles.md
│   ├── turn-flow.md
│   ├── state-files.md
│   ├── state-schema.md
│   ├── finance-and-equity.md
│   ├── team-and-capacity.md
│   ├── projects-products-tech.md
│   ├── era-market-regulation.md
│   ├── event-tables.md
│   ├── events-and-crisis.md
│   ├── gm-output-template.md
│   ├── review-checklist.md
│   └── examples/
├── templates/
│   ├── 游戏配置.md
│   ├── 公司状态.md
│   ├── 财务台账.md
│   ├── 股权结构.md
│   ├── 团队名册.md
│   ├── 项目产品.md
│   ├── 技术资产.md
│   ├── 市场环境.md
│   ├── 竞争对手.md
│   ├── 风险清单.md
│   ├── 回合日志.md
│   ├── state.json
│   └── turn.json
├── scripts/
│   ├── calc_equity.py
│   ├── validate_turn.py
│   └── summarize_state.py
└── tests/
    └── fixtures/
```

## Usage

新开局时，告诉 Codex：

```text
/公司模拟
1. 公司名称：星火云
2. 主营行业：互联网/SaaS
3. CEO特长：技术领袖
4. 起始时代：AI觉醒时代
```

继续已有游戏时：

```text
继续公司模拟
```

或：

```text
结算本回合
```

## Validation Scripts

脚本只使用 Python 标准库，不需要安装第三方依赖。

计算融资稀释：

```bash
python scripts/calc_equity.py --pre 100000000 --investment 25000000
```

预期输出包含：

```text
post_money_valuation=125000000
new_investor_share=0.2
new_investor_share_percent=20%
```

校验有效回合：

```bash
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/valid-turn.json
```

测试错误样例：

```bash
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/invalid-cash-turn.json
python scripts/validate_turn.py --state tests/fixtures/invalid-equity-state.json --turn tests/fixtures/valid-turn.json
python scripts/validate_turn.py --state tests/fixtures/valid-state.json --turn tests/fixtures/invalid-capacity-turn.json
```

输出核心数值面板：

```bash
python scripts/summarize_state.py --state tests/fixtures/valid-state.json
```

## Save Files

游戏运行时建议在工作区创建：

```text
公司模拟/{公司名称}/
```

每局游戏会维护 Markdown 存档，并可同步维护 `state.json` 作为机器可校验快照。

不要把真实游玩存档提交到公开仓库。`.gitignore` 默认忽略 `公司模拟/`。

## Design Notes

`SKILL.md` 只保存触发、流程和加载策略。详细规则放在 `references/` 中，按当前任务需要加载，避免每次触发都占用过多上下文。

财务、股权和产能是本 skill 的高风险部分。回合结算前应优先使用 `scripts/validate_turn.py` 校验 `state.json` 和 `turn.json`；脚本不可用时，按 `references/review-checklist.md` 人工自检。

## License

MIT License. See [LICENSE](LICENSE).
