from lbo.config import load_config, validate_config


def test_load_and_validate_config():
    cfg = load_config("config/lbo_spec.yaml")
    validate_config(cfg)
    assert cfg["model"]["periods"] == 60
