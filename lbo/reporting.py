from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import flatten_dict


def export_excel(path: str | Path, config: dict, outputs: dict, rate_risk_df: pd.DataFrame, liquidity_df: pd.DataFrame, scen_df: pd.DataFrame) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    assumptions = pd.DataFrame(list(flatten_dict(config).items()), columns=["assumption", "value"])

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        assumptions.to_excel(writer, sheet_name="Assumptions", index=False)
        outputs["timeline"].to_excel(writer, sheet_name="Timeline", index=False)
        outputs["ops"].to_excel(writer, sheet_name="Ops_Forecast", index=False)
        outputs["debt"].to_excel(writer, sheet_name="Debt_Schedule", index=False)
        outputs["waterfall"].to_excel(writer, sheet_name="Cash_Waterfall", index=False)
        outputs["leverage"].to_excel(writer, sheet_name="Leverage_Metrics", index=False)
        rate_risk_df.to_excel(writer, sheet_name="Rate_Risk", index=False)
        liquidity_df.to_excel(writer, sheet_name="Liquidity_Risk", index=False)
        scen_df.to_excel(writer, sheet_name="Scenario_Summary", index=False)
