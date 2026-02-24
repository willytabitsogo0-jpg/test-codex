import numpy as np

from lbo.config import load_config
from lbo.rates import build_base_index_curve
from lbo.scenarios import run_pipeline


def test_cash_reconciliation_and_rcf_headroom():
    cfg = load_config("config/lbo_spec.yaml")
    out = run_pipeline(cfg)
    d = out["debt"]
    recon = (
        d["cash_open"]
        + d["fcff_pre_debt"]
        - d["interest_cash_total"]
        - d["mandatory_amort_tlb"]
        + d["rcf_draw"]
        - d["rcf_repay"]
        - d["tlb_sweep"]
        - d["second_lien_prepay"]
    )
    assert np.allclose(recon.values, d["cash_close"].values, atol=1e-6)
    assert (out["leverage"]["rcf_headroom"] >= -1e-9).all()


def test_debt_rollforward_mezz_and_tlb():
    cfg = load_config("config/lbo_spec.yaml")
    out = run_pipeline(cfg)
    d = out["debt"]
    assert np.allclose(
        d["tlb_open"] - d["mandatory_amort_tlb"] - d["tlb_sweep"],
        d["tlb_close"],
        atol=1e-6,
    )
    assert np.allclose(d["mezz_open"] + d["interest_mezz_pik"], d["mezz_close"], atol=1e-6)
