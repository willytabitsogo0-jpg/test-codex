from lbo.config import load_config
from lbo.scenarios import build_rate_risk, run_pipeline


def test_rate_shock_increases_year1_interest():
    cfg = load_config("config/lbo_spec.yaml")
    base = run_pipeline(cfg)
    rr = build_rate_risk(cfg, base)
    shock100 = rr[(rr["type"] == "shock_bp") & (rr["name"] == "100")].iloc[0]
    assert shock100["delta_vs_base"] > 0
