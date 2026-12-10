from __future__ import annotations

from pathlib import Path

import pytest

from termtune import config


def test_config_paths_exist_as_pathlib() -> None:
    assert config.SEED == 13
    assert isinstance(config.DATA_DIR, Path)
    assert isinstance(config.RESULTS_DIR, Path)
    assert config.DATA_DIR.is_dir()
    assert config.RESULTS_DIR.is_dir()


def test_require_env_returns_value_when_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TERMTUNE_TEST_VAR", "hello")
    assert config.require_env("TERMTUNE_TEST_VAR") == "hello"


def test_require_env_error_does_not_leak_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "sk-this-must-not-appear-in-the-error"
    monkeypatch.setenv("TERMTUNE_SECRET_VAR", secret)
    monkeypatch.delenv("TERMTUNE_MISSING_VAR", raising=False)

    with pytest.raises(OSError) as excinfo:
        config.require_env("TERMTUNE_MISSING_VAR")

    message = str(excinfo.value)
    assert "TERMTUNE_MISSING_VAR" in message
    assert secret not in message
