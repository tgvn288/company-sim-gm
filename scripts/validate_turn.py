#!/usr/bin/env python3
"""Validate a company-sim-gm state.json and turn.json pair."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


TOLERANCE = 1e-6


def load_json(path: str) -> Any:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def number(value: Any, field: str, errors: list[str], default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, bool):
        errors.append(f"{field} must be a number, got boolean")
        return default
    if isinstance(value, (int, float)):
        return float(value)
    errors.append(f"{field} must be a number, got {type(value).__name__}")
    return default


def get_path(obj: Any, path: str, default: Any = None) -> Any:
    cur = obj
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


def is_close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=TOLERANCE, abs_tol=TOLERANCE)


def percent_sum_valid(total: float) -> bool:
    return is_close(total, 1.0) or is_close(total, 100.0)


def validate_equity(state: dict[str, Any], errors: list[str]) -> None:
    holders = get_path(state, "equity.holders", [])
    if not isinstance(holders, list) or not holders:
        errors.append("state.equity.holders must be a non-empty list")
        return

    share_sum = 0.0
    voting_sum = 0.0
    dividend_sum = 0.0
    for idx, holder in enumerate(holders):
        label = f"state.equity.holders[{idx}]"
        share_sum += number(holder.get("share"), f"{label}.share", errors)
        voting_sum += number(holder.get("voting_rights"), f"{label}.voting_rights", errors)
        dividend_sum += number(holder.get("dividend_rights"), f"{label}.dividend_rights", errors)

    if not percent_sum_valid(share_sum):
        errors.append(f"equity share total must be 100%, got {share_sum}")

    special_voting_note = str(get_path(state, "equity.special_voting_rights_note", "") or "").strip()
    if not percent_sum_valid(voting_sum) and not special_voting_note:
        errors.append(
            f"voting rights total must be 100% or state.equity.special_voting_rights_note must explain it, got {voting_sum}"
        )

    preferred_note = str(get_path(state, "equity.preferred_dividend_note", "") or "").strip()
    virtual_note = str(get_path(state, "equity.virtual_equity_note", "") or "").strip()
    if not percent_sum_valid(dividend_sum) and not (preferred_note or virtual_note):
        errors.append(
            f"dividend rights total must be 100% or a preferred/virtual equity note must explain it, got {dividend_sum}"
        )


def validate_cash(turn: dict[str, Any], errors: list[str]) -> None:
    begin_cash = number(get_path(turn, "beginning_state.cash"), "turn.beginning_state.cash", errors)
    fc = get_path(turn, "financial_changes", {}) or {}
    revenue = number(fc.get("revenue"), "turn.financial_changes.revenue", errors)
    operating_expenses = number(fc.get("operating_expenses"), "turn.financial_changes.operating_expenses", errors)
    taxes = number(fc.get("taxes"), "turn.financial_changes.taxes", errors)
    interest = number(fc.get("interest"), "turn.financial_changes.interest", errors)
    financing_inflow = number(fc.get("financing_inflow"), "turn.financial_changes.financing_inflow", errors)
    loan_inflow = number(fc.get("loan_inflow"), "turn.financial_changes.loan_inflow", errors)
    debt_repayment = number(fc.get("debt_repayment"), "turn.financial_changes.debt_repayment", errors)
    capital_expenditure = number(fc.get("capital_expenditure"), "turn.financial_changes.capital_expenditure", errors)
    other_cash_inflow = number(fc.get("other_cash_inflow"), "turn.financial_changes.other_cash_inflow", errors)
    other_cash_outflow = number(fc.get("other_cash_outflow"), "turn.financial_changes.other_cash_outflow", errors)
    expected = (
        begin_cash
        + revenue
        - operating_expenses
        - taxes
        - interest
        + financing_inflow
        + loan_inflow
        - debt_repayment
        - capital_expenditure
        + other_cash_inflow
        - other_cash_outflow
    )
    actual = number(get_path(turn, "ending_state.cash"), "turn.ending_state.cash", errors)
    if not is_close(expected, actual):
        errors.append(f"cash mismatch: expected ending_state.cash={expected}, got {actual}")


def validate_actions(turn: dict[str, Any], errors: list[str]) -> None:
    available = number(get_path(turn, "beginning_state.action_points_available"), "turn.beginning_state.action_points_available", errors)
    actions = get_path(turn, "player_actions", []) or []
    if not isinstance(actions, list):
        errors.append("turn.player_actions must be a list")
        return
    used = 0.0
    for idx, action in enumerate(actions):
        used += number(action.get("action_point_cost", 0), f"turn.player_actions[{idx}].action_point_cost", errors)
    if used > available + TOLERANCE:
        errors.append(f"action points overspent: used {used}, available {available}")


def validate_capacity(turn: dict[str, Any], errors: list[str]) -> None:
    allocation = get_path(turn, "capacity_allocation", {}) or {}
    available = allocation.get("available") or get_path(turn, "beginning_state.capacity_available", {}) or {}
    used = dict(allocation.get("used") or {})
    items = allocation.get("items", []) or []
    if items and isinstance(items, list):
        totals = {"research": 0.0, "design": 0.0, "marketing": 0.0}
        for idx, item in enumerate(items):
            for key in totals:
                totals[key] += number(item.get(key, 0), f"turn.capacity_allocation.items[{idx}].{key}", errors)
        for key, total in totals.items():
            used.setdefault(key, total)

    for key in ("research", "design", "marketing"):
        available_value = number(available.get(key, 0), f"turn.capacity_allocation.available.{key}", errors)
        used_value = number(used.get(key, 0), f"turn.capacity_allocation.used.{key}", errors)
        if used_value > available_value + TOLERANCE:
            errors.append(f"{key} capacity overspent: used {used_value}, available {available_value}")


def validate_projects(state: dict[str, Any], turn: dict[str, Any], errors: list[str]) -> None:
    for source, projects in (("state.projects", state.get("projects", [])), ("turn.project_changes", turn.get("project_changes", []))):
        if not isinstance(projects, list):
            errors.append(f"{source} must be a list")
            continue
        for idx, project in enumerate(projects):
            if not isinstance(project, dict):
                continue
            progress = project.get("progress_percent", project.get("after_progress_percent"))
            if progress is None:
                continue
            value = number(progress, f"{source}[{idx}].progress_percent", errors)
            if value > 100 + TOLERANCE:
                errors.append(f"{source}[{idx}] progress exceeds 100%: {value}")


def validate_financing(turn: dict[str, Any], errors: list[str]) -> None:
    round_data = get_path(turn, "equity_changes.financing_round")
    if not round_data:
        return
    pre = number(round_data.get("pre_money_valuation"), "turn.equity_changes.financing_round.pre_money_valuation", errors)
    investment = number(round_data.get("investment_amount"), "turn.equity_changes.financing_round.investment_amount", errors)
    actual = number(round_data.get("new_investor_share"), "turn.equity_changes.financing_round.new_investor_share", errors)
    post = pre + investment
    if post <= 0:
        errors.append("financing dilution cannot be checked because pre_money_valuation + investment_amount <= 0")
        return
    expected = investment / post
    if not is_close(expected, actual):
        errors.append(f"financing dilution mismatch: expected new_investor_share={expected}, got {actual}")


def validate_valuation_basis(turn: dict[str, Any], errors: list[str]) -> None:
    begin = number(get_path(turn, "beginning_state.valuation"), "turn.beginning_state.valuation", errors)
    end = number(get_path(turn, "ending_state.valuation"), "turn.ending_state.valuation", errors)
    if not is_close(begin, end):
        basis = turn.get("valuation_change_basis", [])
        if not basis:
            errors.append("valuation changed but turn.valuation_change_basis is empty")


def validate(state: dict[str, Any], turn: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    validate_cash(turn, errors)
    validate_equity(state, errors)
    validate_actions(turn, errors)
    validate_capacity(turn, errors)
    validate_projects(state, turn, errors)
    validate_financing(turn, errors)
    validate_valuation_basis(turn, errors)
    return errors


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Validate company-sim-gm turn settlement.")
    parser.add_argument("--state", required=True, help="Path to state.json")
    parser.add_argument("--turn", required=True, help="Path to turn.json")
    args = parser.parse_args()

    state = load_json(args.state)
    turn = load_json(args.turn)
    errors = validate(state, turn)
    if errors:
        print("FAILED: turn validation found errors")
        for error in errors:
            print(f"- {error}")
        return 1
    print("OK: turn validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
