from __future__ import annotations

from lbo.config import load_config
from lbo.reporting import export_excel
from lbo.risk import build_liquidity_risk
from lbo.scenarios import build_rate_risk, run_pipeline, run_scenarios


def main() -> None:
    config = load_config("config/lbo_spec.yaml")
    base = run_pipeline(config)
    rate_risk = build_rate_risk(config, base)
    liquidity = build_liquidity_risk(base["leverage"], base["debt"])
    scenario_summary = run_scenarios(config)

    export_excel(
        "outputs/lbo_output.xlsx",
        config,
        base,
        rate_risk,
        liquidity,
        scenario_summary,
    )

    print(
        "Base summary:",
        {
            "min_cash": round(base["debt"]["cash_close"].min(), 3),
            "max_nd_ebitda": round(base["leverage"]["nd_ebitda"].max(), 3),
            "min_liquidity": round(base["leverage"]["liquidity"].min(), 3),
        },
    )


if __name__ == "__main__":
    main()
