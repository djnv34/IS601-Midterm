"""Unit tests for the Calculator class."""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
import tempfile
import os

from app.calculator import Calculator
from app.calculator_config import CalculatorConfig
from app.exceptions import OperationError, ValidationError, HistoryError
from app.logger import Logger


@pytest.fixture(autouse=True)
def reset_logger():
    """Reset logger singleton between tests."""
    Logger.reset()
    yield
    Logger.reset()


@pytest.fixture
def tmp_config(tmp_path):
    """Create a CalculatorConfig pointing to a temp directory."""
    with patch.dict(os.environ, {
        "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
        "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
        "CALCULATOR_MAX_HISTORY_SIZE": "50",
        "CALCULATOR_AUTO_SAVE": "false",
        "CALCULATOR_PRECISION": "10",
        "CALCULATOR_MAX_INPUT_VALUE": "1e15",
    }):
        yield CalculatorConfig()


@pytest.fixture
def calc(tmp_config):
    """Create a Calculator instance for testing."""
    return Calculator(tmp_config)


class TestCalculatorBasicOperations:
    @pytest.mark.parametrize("op, a, b, expected", [
        ("add", 2, 3, 5),
        ("subtract", 10, 4, 6),
        ("multiply", 3, 4, 12),
        ("divide", 10, 2, 5),
        ("power", 2, 8, 256),
        ("root", 8, 3, 2.0),
        ("modulus", 10, 3, 1),
        ("int_divide", 10, 3, 3),
        ("percent", 50, 200, 25.0),
        ("abs_diff", 7, 3, 4),
    ])
    def test_operations(self, calc, op, a, b, expected):
        result = calc.calculate(op, a, b)
        assert result == pytest.approx(expected, rel=1e-6)

    def test_calculate_stores_in_history(self, calc):
        calc.calculate("add", 1, 2)
        assert len(calc.get_history()) == 1

    def test_calculate_multiple_operations(self, calc):
        calc.calculate("add", 1, 2)
        calc.calculate("multiply", 3, 4)
        assert len(calc.get_history()) == 2


class TestCalculatorErrors:
    def test_divide_by_zero(self, calc):
        with pytest.raises(OperationError):
            calc.calculate("divide", 5, 0)

    def test_invalid_operation(self, calc):
        with pytest.raises(ValidationError):
            calc.calculate("invalid_op", 1, 2)

    def test_invalid_input_not_a_number(self, calc):
        with pytest.raises(ValidationError):
            calc.calculate("add", "abc", 2)

    def test_input_exceeds_max(self, calc):
        with pytest.raises(ValidationError):
            calc.calculate("add", 1e16, 1)

    def test_root_zero_degree(self, calc):
        with pytest.raises(OperationError):
            calc.calculate("root", 8, 0)


class TestUndoRedo:
    def test_undo_removes_last_calculation(self, calc):
        calc.calculate("add", 1, 2)
        calc.calculate("multiply", 3, 4)
        assert len(calc.get_history()) == 2
        result = calc.undo()
        assert result is True
        assert len(calc.get_history()) == 1

    def test_undo_nothing_to_undo(self, calc):
        result = calc.undo()
        assert result is False

    def test_redo_after_undo(self, calc):
        calc.calculate("add", 1, 2)
        calc.undo()
        result = calc.redo()
        assert result is True
        assert len(calc.get_history()) == 1

    def test_redo_nothing_to_redo(self, calc):
        result = calc.redo()
        assert result is False

    def test_new_operation_clears_redo(self, calc):
        calc.calculate("add", 1, 2)
        calc.undo()
        calc.calculate("subtract", 5, 3)
        result = calc.redo()
        assert result is False

    def test_multiple_undos(self, calc):
        calc.calculate("add", 1, 2)
        calc.calculate("add", 3, 4)
        calc.calculate("add", 5, 6)
        calc.undo()
        calc.undo()
        assert len(calc.get_history()) == 1


class TestHistory:
    def test_clear_history(self, calc):
        calc.calculate("add", 1, 2)
        calc.clear_history()
        assert len(calc.get_history()) == 0

    def test_clear_history_clears_undo(self, calc):
        calc.calculate("add", 1, 2)
        calc.clear_history()
        # Undo should have nothing to undo now
        assert calc.undo() is False

    def test_get_history_returns_copy(self, calc):
        calc.calculate("add", 1, 2)
        h1 = calc.get_history()
        h2 = calc.get_history()
        assert h1 is not h2


class TestPersistence:
    def test_save_and_load_history(self, calc):
        calc.calculate("add", 1, 2)
        calc.calculate("multiply", 3, 4)
        calc.save_history()
        calc.clear_history()
        assert len(calc.get_history()) == 0
        calc.load_history()
        assert len(calc.get_history()) == 2

    def test_load_nonexistent_file(self, calc):
        with pytest.raises(HistoryError, match="not found"):
            calc.load_history()

    def test_save_empty_history(self, calc):
        # Should not raise
        calc.save_history()


class TestAutoSave:
    def test_autosave_enabled(self, tmp_path):
        Logger.reset()
        with patch.dict(os.environ, {
            "CALCULATOR_LOG_DIR": str(tmp_path / "logs"),
            "CALCULATOR_HISTORY_DIR": str(tmp_path / "history"),
            "CALCULATOR_AUTO_SAVE": "true",
            "CALCULATOR_PRECISION": "10",
            "CALCULATOR_MAX_INPUT_VALUE": "1e15",
        }):
            config = CalculatorConfig()
            c = Calculator(config)
            c.calculate("add", 1, 2)
            assert config.history_file.exists()