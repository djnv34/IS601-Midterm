"""Tests for CalculatorConfig."""

import os
import pytest
from unittest.mock import patch
from app.calculator_config import CalculatorConfig
from app.exceptions import ConfigurationError


class TestCalculatorConfig:
    def test_default_config(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
        }, clear=False):
            config = CalculatorConfig()
        assert config.precision == 10
        assert config.auto_save is True
        assert config.max_history_size == 100

    def test_custom_config(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
            "CALCULATOR_MAX_HISTORY_SIZE": "25",
            "CALCULATOR_AUTO_SAVE": "false",
            "CALCULATOR_PRECISION": "5",
            "CALCULATOR_MAX_INPUT_VALUE": "9999",
        }):
            config = CalculatorConfig()
        assert config.max_history_size == 25
        assert config.auto_save is False
        assert config.precision == 5
        assert config.max_input_value == 9999.0

    def test_auto_save_true_variants(self, tmp_path):
        for val in ("true", "1", "yes"):
            with patch.dict(os.environ, {
                "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
                "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
                "CALCULATOR_AUTO_SAVE": val,
            }):
                config = CalculatorConfig()
                assert config.auto_save is True

    def test_invalid_max_history_size(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
            "CALCULATOR_MAX_HISTORY_SIZE": "notanint",
        }):
            with pytest.raises(ConfigurationError, match="integer"):
                CalculatorConfig()

    def test_invalid_precision(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
            "CALCULATOR_PRECISION": "notanint",
        }):
            with pytest.raises(ConfigurationError, match="integer"):
                CalculatorConfig()

    def test_invalid_max_input_value(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
            "CALCULATOR_MAX_INPUT_VALUE": "notafloat",
        }):
            with pytest.raises(ConfigurationError, match="number"):
                CalculatorConfig()

    def test_directories_created(self, tmp_path):
        log_dir = tmp_path / "newlogs"
        hist_dir = tmp_path / "newhist"
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(log_dir),
            "CALCULATOR_HISTORY_DIR": str(hist_dir),
        }):
            config = CalculatorConfig()
        assert log_dir.exists()
        assert hist_dir.exists()

    def test_repr(self, tmp_path):
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
        }):
            config = CalculatorConfig()
        r = repr(config)
        assert "CalculatorConfig" in r