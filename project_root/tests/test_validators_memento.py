"""Unit tests for input validators and memento."""

import pytest
import math
from app.input_validators import InputValidator
from app.exceptions import ValidationError
from app.calculator_memento import CalculatorMemento, HistoryMemento
from app.calculation import Calculation
from app.operations import Add


def make_calc():
    return Calculation(Add(), 1.0, 2.0, 3.0)


# ─── InputValidator ──────────────────────────────────────────────────────────

class TestInputValidator:
    @pytest.fixture
    def validator(self):
        return InputValidator(max_input_value=1e10)

    @pytest.mark.parametrize("value, expected", [
        ("5", 5.0), ("3.14", 3.14), ("-7", -7.0), ("0", 0.0), ("1e5", 1e5)
    ])
    def test_valid_numbers(self, validator, value, expected):
        assert validator.validate_number(value) == expected

    def test_invalid_string(self, validator):
        with pytest.raises(ValidationError, match="not a valid number"):
            validator.validate_number("abc")

    def test_none_input(self, validator):
        with pytest.raises(ValidationError):
            validator.validate_number(None)

    def test_exceeds_max(self, validator):
        with pytest.raises(ValidationError, match="exceeds the maximum"):
            validator.validate_number(str(2e10))

    def test_infinity(self, validator):
        with pytest.raises(ValidationError, match="not a finite number"):
            validator.validate_number("inf")

    def test_nan(self, validator):
        with pytest.raises(ValidationError, match="not a finite number"):
            validator.validate_number("nan")

    def test_validate_operands(self, validator):
        a, b = validator.validate_operands("3", "4")
        assert a == 3.0
        assert b == 4.0

    def test_validate_operands_invalid(self, validator):
        with pytest.raises(ValidationError):
            validator.validate_operands("3", "xyz")


# ─── CalculatorMemento ───────────────────────────────────────────────────────

class TestCalculatorMemento:
    @pytest.fixture
    def memento(self):
        return CalculatorMemento()

    def test_undo_returns_previous_state(self, memento):
        history = [make_calc()]
        memento.save(history)
        new_history = [make_calc(), make_calc()]
        result = memento.undo(new_history)
        assert len(result) == 1

    def test_undo_nothing(self, memento):
        assert memento.undo([]) is None

    def test_redo_after_undo(self, memento):
        history = [make_calc()]
        memento.save(history)
        result = memento.undo([make_calc(), make_calc()])
        redo_result = memento.redo(result)
        assert len(redo_result) == 2

    def test_redo_nothing(self, memento):
        assert memento.redo([]) is None

    def test_can_undo_false_initially(self, memento):
        assert memento.can_undo() is False

    def test_can_undo_true_after_save(self, memento):
        memento.save([make_calc()])
        assert memento.can_undo() is True

    def test_can_redo_false_initially(self, memento):
        assert memento.can_redo() is False

    def test_can_redo_true_after_undo(self, memento):
        memento.save([make_calc()])
        memento.undo([make_calc(), make_calc()])
        assert memento.can_redo() is True

    def test_save_clears_redo(self, memento):
        history = [make_calc()]
        memento.save(history)
        memento.undo([make_calc(), make_calc()])
        memento.save([make_calc()])
        assert memento.can_redo() is False

    def test_clear(self, memento):
        memento.save([make_calc()])
        memento.clear()
        assert memento.can_undo() is False

    def test_history_memento_returns_copy(self):
        h = [make_calc()]
        m = HistoryMemento(h)
        state = m.get_state()
        assert state is not h