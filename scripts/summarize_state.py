#!/usr/bin/env python3
"""Render state.json as the core value panel used by GM output."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_json(path: str) -> Any:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def fmt_money(value: Any) -> str:
    if isinstance(value, (int, float)):
        if abs(value) >= 10000:
            return f"{value:,.0f}"
        return str(value)
    return str(value or "")


def avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Summarize company-sim-gm state.json.")
    parser.add_argument("--state", required=True, help="Path to state.json")
    args = parser.parse_args()

    state = load_json(args.state)
    company = state.get("company", {})
    time = state.get("current_time", {})
    financials = state.get("financials", {})
    resources = state.get("resources", {})
    capacity = resources.get("capacity", {})
    equity = state.get("equity", {})
    holders = equity.get("holders", [])
    team = state.get("team", [])
    projects = state.get("projects", [])
    market = state.get("market", {})
    competitors = state.get("competitors", [])
    risks = state.get("risks", [])

    avg_ability = avg([float(m.get("ability", 0) or 0) for m in team])
    avg_loyalty = avg([float(m.get("loyalty", 0) or 0) for m in team])
    founder = next((h for h in holders if h.get("name") == "创始人"), holders[0] if holders else {})
    high_risks = [r.get("category", "") for r in risks if str(r.get("level", "")).lower() in {"high", "高"}]
    project_summary = "；".join(
        f"{p.get('name', '未命名')} {p.get('progress_percent', p.get('after_progress_percent', 0))}%"
        for p in projects[:3]
    )
    competitor_summary = "；".join(
        f"{c.get('name', '未命名')}({c.get('threat_level', c.get('威胁等级', ''))})"
        for c in competitors[:3]
    )

    rows = [
        (
            "公司基本盘",
            f"{company.get('name', '')}｜{company.get('industry', '')}｜第{time.get('turn_number', '')}回合｜"
            f"{time.get('year', '')}年{time.get('month', '')}月｜{time.get('era', '')}｜"
            f"声誉 {financials.get('reputation', '')}｜估值 {fmt_money(financials.get('valuation', ''))}｜PE {financials.get('pe_multiple', '')}",
        ),
        (
            "团队总览",
            f"{len(team)}人｜平均能力 {avg_ability:.1f}｜平均忠诚 {avg_loyalty:.1f}｜"
            f"研发 {capacity.get('research_available', 0)} / 设计 {capacity.get('design_available', 0)} / 营销 {capacity.get('marketing_available', 0)}｜"
            f"CEO行动点 {resources.get('action_points', {}).get('ceo_available', '')}",
        ),
        (
            "财务仪表盘",
            f"现金 {fmt_money(financials.get('cash', ''))}｜月收入 {fmt_money(financials.get('monthly_revenue', ''))}｜"
            f"月固定消耗 {fmt_money(financials.get('monthly_fixed_cost', ''))}｜月净利润 {fmt_money(financials.get('monthly_net_profit', ''))}｜"
            f"负债 {fmt_money(financials.get('liabilities', ''))}",
        ),
        (
            "股权结构",
            f"创始人实股 {float(founder.get('share', 0) or 0) * 100:.2f}%｜"
            f"投票权 {float(founder.get('voting_rights', 0) or 0) * 100:.2f}%｜"
            f"分红权 {float(founder.get('dividend_rights', 0) or 0) * 100:.2f}%",
        ),
        ("项目/产品进度", project_summary or "暂无进行中项目"),
        (
            "市场环境",
            f"行业周期 {market.get('industry_cycle', '')}｜资本 {market.get('capital_environment', '')}｜"
            f"监管 {market.get('regulation_environment', '')}｜竞争对手 {competitor_summary or '待生成'}",
        ),
        ("风险提示", "；".join(high_risks) if high_risks else "暂无高风险项"),
    ]

    print("## 核心数值面板")
    print()
    print("| 模块 | 内容 |")
    print("|---|---|")
    for module, content in rows:
        print(f"| {module} | {content} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
