"""Configuration management — YAML-based, env-overridable.

Inspired by Peekaboo's ConfigurationManager: singleton pattern, file + env overrides,
credential management, and provider configuration support.

Usage:
    config = load_config()                        # auto-load from default paths
    config = load_config(path="/custom/config.yaml")
    value = config.get("key", default="fallback")
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class CoreConfig(BaseModel):
    """Core configuration model."""

    name: str = "agent-toolkit"
    version: str = "0.1.0"
    log_level: str = Field(default="INFO", alias="log_level")
    log_format: str = Field(default="text", alias="log_format")  # "text" | "json"

    # Values loaded from yaml and overridden by env vars
    extra: dict[str, Any] = Field(default_factory=dict)

    model_config = {"extra": "allow", "populate_by_name": True}


class Config:
    """Application configuration singleton.

    Loads from:
        1. Default YAML file (~/.agent-toolkit/config.yaml)
        2. Environment variables (AGENT_TOOLKIT_*)
        3. Explicit overrides via __init__
    """

    _instance: Config | None = None

    def __init__(self, path: str | Path | None = None, **overrides: Any) -> None:
        self._path = Path(path) if path else None
        self._core = self._load_core()
        self._overrides = dict(overrides)

    @classmethod
    def get_instance(cls) -> Config:
        """Get or create the singleton."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _default_config_path(self) -> Path:
        """Default config file path."""
        return Path.home() / ".agent-toolkit" / "config.yaml"

    def _load_core(self) -> CoreConfig:
        """Load core config from YAML, falling back to defaults."""
        config_path = self._path or self._default_config_path()
        data: dict[str, Any] = {}

        if config_path.exists():
            with open(config_path) as f:
                data = yaml.safe_load(f) or {}

        # Environment override
        for key in ("log_level", "log_format"):
            env_key = f"AGENT_TOOLKIT_{key.upper()}"
            if env_key in os.environ:
                data[key] = os.environ[env_key]

        return CoreConfig(**data)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value, checking overrides first."""
        if key in self._overrides:
            return self._overrides[key]
        if hasattr(self._core, key):
            return getattr(self._core, key)
        return (self._core.model_extra or {}).get(key, default)

    @property
    def log_level(self) -> str:
        return self._core.log_level

    @property
    def log_format(self) -> str:
        return self._core.log_format

    @property
    def name(self) -> str:
        return self._core.name


@lru_cache
def load_config(path: str | Path | None = None, **overrides: Any) -> Config:
    """Load configuration (cached)."""
    return Config(path=path, **overrides)
