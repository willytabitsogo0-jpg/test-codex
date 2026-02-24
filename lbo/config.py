from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Dict

import yaml


REQUIRED_PATHS = [
    "model.freq",
    "model.start",
    "model.periods",
    "model.min_cash",
    "operations.revenue.value0",
    "operations.revenue.growth_annual",
    "operations.ebitda_margin.value0",
    "operations.tax_rate",
    "operations.capex_pct_revenue",
    "operations.working_capital_pct_revenue",
    "debt.rcf.limit",
    "debt.rcf.opening",
    "debt.tlb.opening",
    "debt.second_lien.opening",
    "debt.mezz_pik.opening",
]


def load_config(path: str | Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    validate_config(cfg)
    return cfg


def _get_nested(data: Dict[str, Any], dotted: str) -> Any:
    cur: Any = data
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise KeyError(dotted)
        cur = cur[part]
    return cur


def validate_config(config: Dict[str, Any]) -> None:
    for path in REQUIRED_PATHS:
        _get_nested(config, path)

    if config["model"]["freq"] != "M":
        raise ValueError("model.freq must be 'M'")
    if int(config["model"]["periods"]) <= 0:
        raise ValueError("model.periods must be > 0")


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


def flatten_dict(data: Dict[str, Any], prefix: str = "") -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for key, value in data.items():
        dotted = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            out.update(flatten_dict(value, dotted))
        else:
            out[dotted] = value
    return out
