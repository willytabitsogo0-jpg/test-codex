from lbo.config import load_config
from lbo.ops import build_ops_forecast
from lbo.timeline import build_timeline


def test_ops_forecast_columns_and_growth():
    cfg = load_config("config/lbo_spec.yaml")
    tl = build_timeline(cfg)
    ops = build_ops_forecast(cfg, tl)
    assert "fcff_pre_debt" in ops.columns
    assert ops.loc[1, "revenue"] > ops.loc[0, "revenue"]
