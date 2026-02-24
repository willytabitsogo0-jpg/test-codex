from __future__ import annotations

import pandas as pd


def build_leverage_metrics(config: dict, ops_df: pd.DataFrame, debt_df: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame({"date": ops_df["date"]})
    total_debt = (
        debt_df["rcf_close"]
        + debt_df["tlb_close"]
        + debt_df["second_lien_close"]
        + debt_df["mezz_close"]
    )
    df["net_debt"] = total_debt - debt_df["cash_close"]
    df["nd_ebitda"] = df["net_debt"] / (ops_df["ebitda"] * 12.0)
    df["icr"] = ops_df["ebitda"] / debt_df["interest_cash_total"].replace(0, pd.NA)
    df["rcf_headroom"] = config["debt"]["rcf"]["limit"] - debt_df["rcf_close"]
    df["liquidity"] = debt_df["cash_close"] + df["rcf_headroom"]

    coverage_months = config["liquidity_risk"].get("liquidity_coverage_months", 12)
    burn = debt_df["interest_cash_total"] + debt_df["mandatory_amort_tlb"]
    denom = burn.rolling(int(coverage_months), min_periods=1).sum().shift(-int(coverage_months) + 1)
    df["liquidity_coverage_12m"] = df["liquidity"] / denom.replace(0, pd.NA)
    return df


def build_liquidity_risk(lev_df: pd.DataFrame, debt_df: pd.DataFrame) -> pd.DataFrame:
    out = lev_df[["date", "liquidity", "liquidity_coverage_12m"]].copy()
    out["liquidity_shortfall"] = debt_df["liquidity_shortfall"]
    return out
