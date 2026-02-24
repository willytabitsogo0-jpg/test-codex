from __future__ import annotations

import pandas as pd


def build_base_index_curve(config: dict, timeline_df: pd.DataFrame, level: float | None = None) -> pd.DataFrame:
    scenario = config["interest_rate_risk"]["curve_scenarios"][0]
    curve_level = level if level is not None else scenario["level"]
    if scenario.get("method") != "flat":
        raise ValueError("Only flat method implemented")
    df = timeline_df[["date", "month_idx"]].copy()
    df["index_rate"] = curve_level
    return df


def apply_shock(curve_df: pd.DataFrame, shock_bp: float) -> pd.DataFrame:
    out = curve_df.copy()
    out["index_rate"] = out["index_rate"] + shock_bp / 10000.0
    return out


def compute_fixing(index_series: pd.Series, index_name: str, month_idx: pd.Series) -> pd.Series:
    if index_name == "EURIBOR1M":
        return index_series
    if index_name == "EURIBOR3M":
        buckets = (month_idx // 3).astype(int)
        return index_series.groupby(buckets).transform("first")
    raise ValueError(f"Unsupported index {index_name}")
