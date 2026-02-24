from __future__ import annotations

import numpy as np
import pandas as pd


def build_ops_forecast(config: dict, timeline_df: pd.DataFrame) -> pd.DataFrame:
    ops = config["operations"]
    g_m = (1 + ops["revenue"]["growth_annual"]) ** (1 / 12)
    rev0 = ops["revenue"]["value0"]
    wc_pct = ops["working_capital_pct_revenue"]

    df = timeline_df.copy()
    df["revenue"] = rev0 * np.power(g_m, df["month_idx"])
    df["ebitda"] = df["revenue"] * ops["ebitda_margin"]["value0"]
    df["taxes"] = np.maximum(df["ebitda"], 0) * ops["tax_rate"]
    wc = df["revenue"] * wc_pct
    df["delta_wc"] = wc.diff().fillna(wc.iloc[0] - rev0 * wc_pct)
    df["capex"] = df["revenue"] * ops["capex_pct_revenue"]
    df["fcff_pre_debt"] = df["ebitda"] - df["taxes"] - df["delta_wc"] - df["capex"]
    return df
