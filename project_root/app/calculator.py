"""
Main Calculator class integrating all components.
"""

from app.calculation import Calculation
from app.calculator_config import CalculatorConfig
from app.calculator_memento import CalculatorMemento
from app.exceptions import OperationError, ValidationError
from app.history import HistoryManager, LoggingObserver, AutoSaveObserver
from app.input_validators import InputValidator
from app.logger import Logger
from app.operations import OperationFactory


class Calculator:
    """
    Advanced calculator with history, undo/redo, logging, and auto-save.
    Integrates Factory, Memento, and Observer design patterns.
    """

    def __init__(self, config: CalculatorConfig = None):
        """
        Initialize the calculator with optional configuration.

        Args:
            config: CalculatorConfig instance. If None, loads from environment.
        """
        self.config = config or CalculatorConfig()

        # Logger
        self._logger = Logger(self.config.log_file)
        self._logger.info("Calculator initialized.")

        # Validator
        self._validator = InputValidator(self.config.max_input_value)

        # History manager
        self._history_manager = HistoryManager(
            history_file=self.config.history_file,
            max_history_size=self.config.max_history_size,
            encoding=self.config.default_encoding,
        )

        # Memento for undo/redo
        self._memento = CalculatorMemento()

        # Register observers
        logging_observer = LoggingObserver(self._logger)
        self._history_manager.register_observer(logging_observer)

        if self.config.auto_save:
            auto_save_observer = AutoSaveObserver(self._history_manager)
            self._history_manager.register_observer(auto_save_observer)

    def calculate(self, operation_name: str, a_input, b_input) -> float:
        """
        Perform a calculation.

        Args:
            operation_name: Name of the operation to perform.
            a_input: First operand (str or float).
            b_input: Second operand (str or float).

        Returns:
            The result of the calculation.

        Raises:
            ValidationError: If inputs are invalid.
            OperationError: If the operation fails.
        """
        # Validate inputs
        a = self._validator.validate_number(str(a_input))
        b = self._validator.validate_number(str(b_input))

        # Get operation
        operation = OperationFactory.create(operation_name)

        # Save state for undo before performing operation
        self._memento.save(self._history_manager.get_history())

        # Perform calculation
        result = operation(a, b)

        # Round to configured precision
        result = round(result, self.config.precision)

        # Record calculation
        calc = Calculation(operation, a, b, result)
        self._history_manager.add(calc)

        self._logger.debug(f"Performed: {calc}")
        return result

    def undo(self) -> bool:
        """
        Undo the last calculation.

        Returns:
            True if undo was successful, False if nothing to undo.
        """
        previous = self._memento.undo(self._history_manager.get_history())
        if previous is None:
            self._logger.info("Nothing to undo.")
            return False
        self._history_manager.set_history(previous)
        self._logger.info("Undo performed.")
        return True

    def redo(self) -> bool:
        """
        Redo the last undone calculation.

        Returns:
            True if redo was successful, False if nothing to redo.
        """
        next_state = self._memento.redo(self._history_manager.get_history())
        if next_state is None:
            self._logger.info("Nothing to redo.")
            return False
        self._history_manager.set_history(next_state)
        self._logger.info("Redo performed.")
        return True

    def get_history(self) -> list:
        """Return the current calculation history."""
        return self._history_manager.get_history()

    def clear_history(self) -> None:
        """Clear all calculation history."""
        self._history_manager.clear()
        self._memento.clear()
        self._logger.info("History cleared.")

    def save_history(self) -> None:
        """Manually save history to CSV."""
        self._history_manager.save_to_csv()
        self._logger.info(f"History saved to {self.config.history_file}.")

    def load_history(self) -> None:
        """Load history from CSV."""
        self._history_manager.load_from_csv()
        self._logger.info(f"History loaded from {self.config.history_file}.")