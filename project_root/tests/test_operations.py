"""Unit tests for operations module."""

import pytest
from app.operations import (
    Add, Subtract, Multiply, Divide, Power, Root,
    Modulus, IntDivide, Percent, AbsDiff, OperationFactory
)
from app.exceptions import OperationError, ValidationError


# ─── Individual Operation Tests ──────────────────────────────────────────────

class TestAdd:
    @pytest.mark.parametrize("a, b, expected", [
        (1, 2, 3), (0, 0, 0), (-1, 1, 0), (1.5, 2.5, 4.0), (-3, -4, -7)
    ])
    def test_add(self, a, b, expected):
        assert Add()(a, b) == expected

    def test_name(self):
        assert Add().name == "add"


class TestSubtract:
    @pytest.mark.parametrize("a, b, expected", [
        (5, 3, 2), (0, 0, 0), (-1, -1, 0), (3.5, 1.5, 2.0)
    ])
    def test_subtract(self, a, b, expected):
        assert Subtract()(a, b) == expected

    def test_name(self):
        assert Subtract().name == "subtract"


class TestMultiply:
    @pytest.mark.parametrize("a, b, expected", [
        (2, 3, 6), (0, 100, 0), (-2, 3, -6), (1.5, 2, 3.0)
    ])
    def test_multiply(self, a, b, expected):
        assert Multiply()(a, b) == expected

    def test_name(self):
        assert Multiply().name == "multiply"


class TestDivide:
    @pytest.mark.parametrize("a, b, expected", [
        (6, 2, 3.0), (1, 4, 0.25), (-6, 2, -3.0), (5.5, 2, 2.75)
    ])
    def test_divide(self, a, b, expected):
        assert Divide()(a, b) == expected

    def test_divide_by_zero(self):
        with pytest.raises(OperationError, match="Division by zero"):
            Divide()(5, 0)

    def test_name(self):
        assert Divide().name == "divide"


class TestPower:
    @pytest.mark.parametrize("a, b, expected", [
        (2, 3, 8), (5, 0, 1), (2, -1, 0.5), (9, 0.5, 3.0)
    ])
    def test_power(self, a, b, expected):
        assert Power()(a, b) == pytest.approx(expected)

    def test_name(self):
        assert Power().name == "power"


class TestRoot:
    @pytest.mark.parametrize("a, b, expected", [
        (8, 3, 2.0), (16, 4, 2.0), (9, 2, 3.0), (27, 3, 3.0)
    ])
    def test_root(self, a, b, expected):
        assert Root()(a, b) == pytest.approx(expected, rel=1e-6)

    def test_root_zero_degree(self):
        with pytest.raises(OperationError, match="Root degree"):
            Root()(9, 0)

    def test_root_even_root_of_negative(self):
        with pytest.raises(OperationError, match="even root"):
            Root()(-4, 2)

    def test_root_odd_root_of_negative(self):
        result = Root()(-8, 3)
        assert result == pytest.approx(-2.0, rel=1e-6)

    def test_name(self):
        assert Root().name == "root"


class TestModulus:
    @pytest.mark.parametrize("a, b, expected", [
        (10, 3, 1), (15, 5, 0), (7, 2, 1), (10.5, 3, 1.5)
    ])
    def test_modulus(self, a, b, expected):
        assert Modulus()(a, b) == pytest.approx(expected)

    def test_modulus_by_zero(self):
        with pytest.raises(OperationError, match="Modulus by zero"):
            Modulus()(10, 0)

    def test_name(self):
        assert Modulus().name == "modulus"


class TestIntDivide:
    @pytest.mark.parametrize("a, b, expected", [
        (10, 3, 3.0), (15, 5, 3.0), (7, 2, 3.0), (-7, 2, -4.0)
    ])
    def test_int_divide(self, a, b, expected):
        assert IntDivide()(a, b) == expected

    def test_int_divide_by_zero(self):
        with pytest.raises(OperationError, match="Integer division by zero"):
            IntDivide()(10, 0)

    def test_name(self):
        assert IntDivide().name == "int_divide"


class TestPercent:
    @pytest.mark.parametrize("a, b, expected", [
        (50, 200, 25.0), (1, 4, 25.0), (3, 3, 100.0), (0, 5, 0.0)
    ])
    def test_percent(self, a, b, expected):
        assert Percent()(a, b) == pytest.approx(expected)

    def test_percent_zero_divisor(self):
        with pytest.raises(OperationError, match="zero divisor"):
            Percent()(50, 0)

    def test_name(self):
        assert Percent().name == "percent"


class TestAbsDiff:
    @pytest.mark.parametrize("a, b, expected", [
        (5, 3, 2), (3, 5, 2), (-3, -5, 2), (0, 0, 0), (1.5, 2.5, 1.0)
    ])
    def test_abs_diff(self, a, b, expected):
        assert AbsDiff()(a, b) == pytest.approx(expected)

    def test_name(self):
        assert AbsDiff().name == "abs_diff"


# ─── Factory Tests ────────────────────────────────────────────────────────────

class TestOperationFactory:
    def test_create_all_operations(self):
        ops = OperationFactory.get_operations()
        for op_name in ops:
            op = OperationFactory.create(op_name)
            assert op is not None
            assert op.name == op_name

    def test_create_unknown_operation(self):
        with pytest.raises(ValidationError, match="Unknown operation"):
            OperationFactory.create("foobar")

    def test_create_case_insensitive(self):
        op = OperationFactory.create("ADD")
        assert op.name == "add"

    def test_get_operations_returns_list(self):
        ops = OperationFactory.get_operations()
        assert isinstance(ops, list)
        assert "add" in ops
        assert "divide" in ops

    def test_register_custom_operation(self):
        class Double(Add):
            @property
            def name(self):
                return "double_add"

            def __call__(self, a, b):
                return (a + b) * 2

        OperationFactory.register("double_add", Double)
        op = OperationFactory.create("double_add")
        assert op(2, 3) == 10