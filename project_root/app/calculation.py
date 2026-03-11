"""
Calculation module representing a single calculation record.
"""

from datetime import datetime
from app.operations import Operation


class Calculation:
    """
    Represents a single calculation with its operation, operands, result, and timestamp.
    """

    def __init__(self, operation: Operation, a: float, b: float, result: float):
        """
        Initialize a Calculation instance.

        Args:
            operation: The operation object used for the calculation.
            a: The first operand.
            b: The second operand.
            result: The result of the calculation.
        """
        self.operation = operation
        self.a = a
        self.b = b
        self.result = result
        self.timestamp = datetime.now()

    @property
    def operation_name(self) -> str:
        """Return the name of the operation."""
        return self.operation.name

    def __repr__(self) -> str:
        return (
            f"Calculation(operation={self.operation_name}, "
            f"a={self.a}, b={self.b}, result={self.result}, "
            f"timestamp={self.timestamp.isoformat()})"
        )

    def __str__(self) -> str:
        return (
            f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
            f"{self.operation_name}({self.a}, {self.b}) = {self.result}"
        )

    def to_dict(self) -> dict:
        """Convert calculation to dictionary for serialization."""
        return {
            "operation": self.operation_name,
            "a": self.a,
            "b": self.b,
            "result": self.result,
            "timestamp": self.timestamp.isoformat(),
        }