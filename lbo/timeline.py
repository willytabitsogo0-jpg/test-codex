from __future__ import annotations

import pandas as pd


def build_timeline(config: dict) -> pd.DataFrame:
    model = config["model"]
    dates = pd.date_range(start=model["start"], periods=int(model["periods"]), freq="M")
    return pd.DataFrame({"date": dates, "month_idx": range(len(dates))})
