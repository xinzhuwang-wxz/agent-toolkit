"""Test configuration loading."""

from agent_toolkit.core.config import Config, load_config


def test_default_config():
    """Default config should work without a config file."""
    config = Config()
    assert config.log_level == "INFO"
    assert config.log_format == "text"


def test_load_config_cached():
    """load_config should be cached."""
    c1 = load_config()
    c2 = load_config()
    assert c1 is c2


def test_config_overrides():
    """Config should accept overrides."""
    config = Config(log_level="DEBUG")
    assert config.get("log_level") == "DEBUG"


def test_config_get_default():
    """Config.get should return default for missing keys."""
    config = Config()
    assert config.get("nonexistent", "default") == "default"
