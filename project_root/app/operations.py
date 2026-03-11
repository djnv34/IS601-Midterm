"""
Arithmetic operations module using the Factory Design Pattern.
Each operation is a class with a __call__ method.
"""

from abc import ABC, abstractmethod
from app.exceptions import OperationError, ValidationError


class Operation(ABC):
    """Abstract base class for all arithmetic operations."""

    @abstractmethod
    def __call__(self, a: float, b: float) -> float:
        """Execute the operation on two operands."""
        pass  # pragma: no cover

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the operation."""
        pass  # pragma: no cover


class Add(Operation):
    """Addition operation."""

    @property
    def name(self) -> str:
        return "add"

    def __call__(self, a: float, b: float) -> float:
        return a + b


class Subtract(Operation):
    """Subtraction operation."""

    @property
    def name(self) -> str:
        return "subtract"

    def __call__(self, a: float, b: float) -> float:
        return a - b


class Multiply(Operation):
    """Multiplication operation."""

    @property
    def name(self) -> str:
        return "multiply"

    def __call__(self, a: float, b: float) -> float:
        return a * b


class Divide(Operation):
    """Division operation."""

    @property
    def name(self) -> str:
        return "divide"

    def __call__(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Division by zero is not allowed.")
        return a / b


class Power(Operation):
    """Exponentiation operation."""

    @property
    def name(self) -> str:
        return "power"

    def __call__(self, a: float, b: float) -> float:
        try:
            return a ** b
        except (ValueError, OverflowError) as e:
            raise OperationError(f"Power operation failed: {e}")


class Root(Operation):
    """Nth root operation: calculates the b-th root of a."""

    @property
    def name(self) -> str:
        return "root"

    def __call__(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Root degree (b) cannot be zero.")
        if a < 0 and b % 2 == 0:
            raise OperationError("Cannot compute even root of a negative number.")
        try:
            if a < 0:
                return -((-a) ** (1.0 / b))
            return a ** (1.0 / b)
        except (ValueError, OverflowError) as e:
            raise OperationError(f"Root operation failed: {e}")


class Modulus(Operation):
    """Modulus operation."""

    @property
    def name(self) -> str:
        return "modulus"

    def __call__(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Modulus by zero is not allowed.")
        return a % b


class IntDivide(Operation):
    """Integer division operation."""

    @property
    def name(self) -> str:
        return "int_divide"

    def __call__(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Integer division by zero is not allowed.")
        return float(int(a // b))


class Percent(Operation):
    """Percentage calculation: (a / b) * 100."""

    @property
    def name(self) -> str:
        return "percent"

    def __call__(self, a: float, b: float) -> float:
        if b == 0:
            raise OperationError("Cannot compute percentage with zero divisor.")
        return (a / b) * 100


class AbsDiff(Operation):
    """Absolute difference between two numbers."""

    @property
    def name(self) -> str:
        return "abs_diff"

    def __call__(self, a: float, b: float) -> float:
        return abs(a - b)


class OperationFactory:
    """
    Factory class for creating operation instances.
    Uses the Factory Design Pattern to manage operation creation.
    """

    _operations: dict = {
        "add": Add,
        "subtract": Subtract,
        "multiply": Multiply,
        "divide": Divide,
        "power": Power,
        "root": Root,
        "modulus": Modulus,
        "int_divide": IntDivide,
        "percent": Percent,
        "abs_diff": AbsDiff,
    }

    @classmethod
    def create(cls, operation_name: str) -> Operation:
        """
        Create and return an operation instance by name.

        Args:
            operation_name: The name of the operation to create.

        Returns:
            An instance of the requested operation.

        Raises:
            ValidationError: If the operation name is not recognized.
        """
        op_class = cls._operations.get(operation_name.lower())
        if op_class is None:
            raise ValidationError(
                f"Unknown operation '{operation_name}'. "
                f"Available operations: {', '.join(cls.get_operations())}"
            )
        return op_class()

    @classmethod
    def get_operations(cls) -> list:
        """Return a list of all available operation names."""
        return list(cls._operations.keys())

    @classmethod
    def register(cls, name: str, op_class: type) -> None:
        """Register a new operation class."""
        cls._operations[name.lower()] = op_class