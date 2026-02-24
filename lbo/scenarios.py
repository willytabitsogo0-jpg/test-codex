from __future__ import annotations

import pandas as pd

from .config import deep_merge
from .debt import run_debt_waterfall
from .ops import build_ops_forecast
from .rates import apply_shock, build_base_index_curve
from .risk import build_leverage_metrics
from .timeline import build_timeline


def run_pipeline(config: dict, curve_level: float | None = None) -> dict:
    timeline = build_timeline(config)
    ops = build_ops_forecast(config, timeline)
    curve = build_base_index_curve(config, timeline, level=curve_level)
    debt, waterfall = run_debt_waterfall(config, ops, curve)
    lev = build_leverage_metrics(config, ops, debt)
    return {
        "timeline": timeline,
        "ops": ops,
        "curve": curve,
        "debt": debt,
        "waterfall": waterfall,
        "leverage": lev,
    }


def build_rate_risk(config: dict, base_outputs: dict) -> pd.DataFrame:
    rows = []
    base_y1 = base_outputs["debt"]["interest_cash_total"].head(12).sum()

    for shock in config["interest_rate_risk"]["shocks_bp"]:
        shocked_curve = apply_shock(base_outputs["curve"], shock)
        debt_shock, _ = run_debt_waterfall(config, base_outputs["ops"], shocked_curve)
        y1 = debt_shock["interest_cash_total"].head(12).sum()
        rows.append({"type": "shock_bp", "name": str(shock), "year1_interest": y1, "delta_vs_base": y1 - base_y1})

    for scen in config["interest_rate_risk"]["curve_scenarios"]:
        scen_out = run_pipeline(config, curve_level=scen["level"])
        rows.append(
            {
                "type": "curve_scenario",
                "name": scen["name"],
                "year1_interest": scen_out["debt"]["interest_cash_total"].head(12).sum(),
                "worst_cash": scen_out["debt"]["cash_close"].min(),
                "max_leverage": scen_out["leverage"]["nd_ebitda"].max(),
                "min_liquidity": scen_out["leverage"]["liquidity"].min(),
            }
        )
    return pd.DataFrame(rows)


def run_scenarios(config: dict) -> pd.DataFrame:
    rows = []
    for scen in config["scenarios"]:
        cfg = deep_merge(config, scen.get("overrides", {}))
        out = run_pipeline(cfg)
        debt = out["debt"]
        lev = out["leverage"]
        rows.append(
            {
                "scenario": scen["name"],
                "min_cash": debt["cash_close"].min(),
                "min_liquidity": lev["liquidity"].min(),
                "max_net_leverage": lev["nd_ebitda"].max(),
                "min_ICR": lev["icr"].min(),
                "total_interest_year1": debt["interest_cash_total"].head(12).sum(),
                "liquidity_shortfall_flag": bool(debt["liquidity_shortfall"].any()),
            }
        )
    return pd.DataFrame(rows)
