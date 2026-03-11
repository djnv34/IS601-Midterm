"""Unit tests for the Calculation class."""

import pytest
from datetime import datetime
from app.calculation import Calculation
from app.operations import Add, Divide


class TestCalculation:
    def _make_calc(self, op=None, a=2.0, b=3.0, result=5.0):
        op = op or Add()
        return Calculation(op, a, b, result)

    def test_operation_name(self):
        calc = self._make_calc()
        assert calc.operation_name == "add"

    def test_timestamp_is_datetime(self):
        calc = self._make_calc()
        assert isinstance(calc.timestamp, datetime)

    def test_repr(self):
        calc = self._make_calc()
        r = repr(calc)
        assert "add" in r
        assert "2.0" in r

    def test_str(self):
        calc = self._make_calc()
        s = str(calc)
        assert "add" in s
        assert "5.0" in s

    def test_to_dict_keys(self):
        calc = self._make_calc()
        d = calc.to_dict()
        assert set(d.keys()) == {"operation", "a", "b", "result", "timestamp"}

    def test_to_dict_values(self):
        calc = self._make_calc(a=2.0, b=3.0, result=5.0)
        d = calc.to_dict()
        assert d["operation"] == "add"
        assert d["a"] == 2.0
        assert d["b"] == 3.0
        assert d["result"] == 5.0

    def test_timestamp_in_iso_format(self):
        calc = self._make_calc()
        d = calc.to_dict()
        # Should be parseable as ISO format
        datetime.fromisoformat(d["timestamp"])

    def test_divide_calculation(self):
        calc = Calculation(Divide(), 10.0, 2.0, 5.0)
        assert calc.operation_name == "divide"
        assert calc.result == 5.0