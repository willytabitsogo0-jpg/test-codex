from __future__ import annotations

import numpy as np
import pandas as pd

from .rates import compute_fixing


def run_debt_waterfall(config: dict, ops_df: pd.DataFrame, curve_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    debt_cfg = config["debt"]
    min_cash = float(config["model"]["min_cash"])
    sweep_pct = float(config["waterfall"]["tlb_sweep_percent"])

    n = len(ops_df)
    out = []

    cash_open = min_cash
    rcf_open = float(debt_cfg["rcf"]["opening"])
    tlb_open = float(debt_cfg["tlb"]["opening"])
    sl_open = float(debt_cfg["second_lien"]["opening"])
    mezz_open = float(debt_cfg["mezz_pik"]["opening"])

    rate_1m_fix = compute_fixing(curve_df["index_rate"], "EURIBOR1M", curve_df["month_idx"])
    rate_3m_fix = compute_fixing(curve_df["index_rate"], "EURIBOR3M", curve_df["month_idx"])

    for i in range(n):
        fcff = float(ops_df.loc[i, "fcff_pre_debt"])

        # provisional closes for average principal approximation
        mandatory_amort = min(tlb_open * debt_cfg["tlb"]["amort_pct_annual"] / 12.0, tlb_open)
        tlb_close_pre = tlb_open - mandatory_amort
        sl_close_pre = sl_open
        rcf_close_pre = rcf_open

        rcf_avg = (rcf_open + rcf_close_pre) / 2
        tlb_avg = (tlb_open + tlb_close_pre) / 2
        sl_avg = (sl_open + sl_close_pre) / 2

        rcf_rate = max(rate_1m_fix.iloc[i], debt_cfg["rcf"].get("floor", 0.0)) + debt_cfg["rcf"]["spread"]
        tlb_rate = max(rate_3m_fix.iloc[i], debt_cfg["tlb"].get("floor", 0.0)) + debt_cfg["tlb"]["spread"]
        sl_rate = max(rate_3m_fix.iloc[i], debt_cfg["second_lien"].get("floor", 0.0)) + debt_cfg["second_lien"]["spread"]

        int_rcf = rcf_avg * rcf_rate / 12.0
        int_tlb = tlb_avg * tlb_rate / 12.0
        int_sl = sl_avg * sl_rate / 12.0
        mezz_cash = mezz_open * debt_cfg["mezz_pik"]["coupon_cash"] / 12.0
        mezz_pik = mezz_open * debt_cfg["mezz_pik"]["coupon_pik"] / 12.0

        undrawn = max(debt_cfg["rcf"]["limit"] - rcf_avg, 0.0)
        fee_rcf = undrawn * debt_cfg["rcf"]["commitment_fee"] / 12.0
        total_interest_cash = int_rcf + int_tlb + int_sl + mezz_cash + fee_rcf

        cash_after_interest = cash_open + fcff - total_interest_cash
        cash_after_amort = cash_after_interest - mandatory_amort

        # min cash topup / draw
        rcf_draw = 0.0
        if cash_after_amort < min_cash:
            need = min_cash - cash_after_amort
            available = debt_cfg["rcf"]["limit"] - rcf_open
            rcf_draw = max(min(need, available), 0.0)
        cash_after_draw = cash_after_amort + rcf_draw
        rcf_mid = rcf_open + rcf_draw

        # rcf repay
        rcf_repay = 0.0
        if cash_after_draw > min_cash and rcf_mid > 0:
            rcf_repay = min(cash_after_draw - min_cash, rcf_mid)
        cash_after_rcf_repay = cash_after_draw - rcf_repay
        rcf_close = rcf_mid - rcf_repay

        # tlb sweep
        tlb_sweep = 0.0
        if cash_after_rcf_repay > min_cash and tlb_close_pre > 0:
            tlb_sweep = min((cash_after_rcf_repay - min_cash) * sweep_pct, tlb_close_pre)
        cash_after_tlb = cash_after_rcf_repay - tlb_sweep
        tlb_close = tlb_close_pre - tlb_sweep

        # second lien prepay if tlb == 0
        sl_prepay = 0.0
        if cash_after_tlb > min_cash and np.isclose(tlb_close, 0.0) and sl_open > 0:
            sl_prepay = min(cash_after_tlb - min_cash, sl_open)
        cash_close = cash_after_tlb - sl_prepay
        sl_close = sl_open - sl_prepay

        mezz_close = mezz_open + mezz_pik
        liquidity_shortfall = cash_close < min_cash - 1e-9

        out.append(
            {
                "date": ops_df.loc[i, "date"],
                "month_idx": int(ops_df.loc[i, "month_idx"]),
                "cash_open": cash_open,
                "fcff_pre_debt": fcff,
                "interest_rcf": int_rcf,
                "interest_tlb": int_tlb,
                "interest_second_lien": int_sl,
                "interest_mezz_cash": mezz_cash,
                "interest_mezz_pik": mezz_pik,
                "rcf_fee": fee_rcf,
                "interest_cash_total": total_interest_cash,
                "mandatory_amort_tlb": mandatory_amort,
                "rcf_draw": rcf_draw,
                "rcf_repay": rcf_repay,
                "tlb_sweep": tlb_sweep,
                "second_lien_prepay": sl_prepay,
                "cash_close": cash_close,
                "rcf_open": rcf_open,
                "rcf_close": rcf_close,
                "tlb_open": tlb_open,
                "tlb_close": tlb_close,
                "second_lien_open": sl_open,
                "second_lien_close": sl_close,
                "mezz_open": mezz_open,
                "mezz_close": mezz_close,
                "liquidity_shortfall": liquidity_shortfall,
            }
        )

        cash_open = cash_close
        rcf_open = rcf_close
        tlb_open = tlb_close
        sl_open = sl_close
        mezz_open = mezz_close

    debt_df = pd.DataFrame(out)
    waterfall_cols = [
        "date",
        "cash_open",
        "fcff_pre_debt",
        "interest_cash_total",
        "mandatory_amort_tlb",
        "rcf_draw",
        "rcf_repay",
        "tlb_sweep",
        "second_lien_prepay",
        "cash_close",
        "liquidity_shortfall",
    ]
    return debt_df, debt_df[waterfall_cols].copy()
