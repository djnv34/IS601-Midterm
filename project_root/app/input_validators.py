"""
Input validation module for the calculator application.
"""

from app.exceptions import ValidationError


class InputValidator:
    """Validates user inputs for calculator operations."""

    def __init__(self, max_input_value: float = 1e15):
        """
        Initialize the validator.

        Args:
            max_input_value: Maximum allowed absolute value for inputs.
        """
        self.max_input_value = max_input_value

    def validate_number(self, value: str) -> float:
        """
        Validate and convert a string to a float.

        Args:
            value: The string to validate and convert.

        Returns:
            The converted float value.

        Raises:
            ValidationError: If the value is not a valid number or out of range.
        """
        try:
            num = float(value)
        except (ValueError, TypeError):
            raise ValidationError(f"'{value}' is not a valid number.")

        if not _is_finite(num):
            raise ValidationError(f"'{value}' is not a finite number.")

        if abs(num) > self.max_input_value:
            raise ValidationError(
                f"'{value}' exceeds the maximum allowed value of {self.max_input_value}."
            )

        return num

    def validate_operands(self, a_str: str, b_str: str) -> tuple:
        """
        Validate and return two operands.

        Args:
            a_str: First operand as string.
            b_str: Second operand as string.

        Returns:
            Tuple of (a, b) as floats.
        """
        a = self.validate_number(a_str)
        b = self.validate_number(b_str)
        return a, b


def _is_finite(value: float) -> bool:
    """Return True if value is a finite number."""
    import math
    return math.isfinite(value)