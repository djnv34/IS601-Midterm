"""
History management module with Observer pattern for logging and auto-save.
Uses pandas for CSV serialization.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import pandas as pd

from app.calculation import Calculation
from app.exceptions import HistoryError


# ─── Observer Pattern ───────────────────────────────────────────────────────

class CalculatorObserver(ABC):
    """Abstract base class for calculator observers."""

    @abstractmethod
    def update(self, calculation: Calculation) -> None:
        """Called when a new calculation is performed."""
        pass  # pragma: no cover


class LoggingObserver(CalculatorObserver):
    """Observer that logs each calculation to the application logger."""

    def __init__(self, logger):
        """
        Args:
            logger: Logger instance (app.logger.Logger).
        """
        self._logger = logger

    def update(self, calculation: Calculation) -> None:
        """Log the calculation details."""
        self._logger.info(
            f"Calculation: {calculation.operation_name}({calculation.a}, {calculation.b}) "
            f"= {calculation.result}"
        )


class AutoSaveObserver(CalculatorObserver):
    """Observer that auto-saves history to CSV after each calculation."""

    def __init__(self, history_manager: "HistoryManager"):
        """
        Args:
            history_manager: The HistoryManager instance to trigger save on.
        """
        self._history_manager = history_manager

    def update(self, calculation: Calculation) -> None:
        """Trigger auto-save of history to CSV."""
        try:
            self._history_manager.save_to_csv()
        except HistoryError:
            pass  # pragma: no cover


# ─── History Manager ─────────────────────────────────────────────────────────

class HistoryManager:
    """
    Manages the calculation history with Observer pattern support.
    Supports serialization/deserialization via pandas.
    """

    def __init__(self, history_file: Path, max_history_size: int = 100,
                 encoding: str = "utf-8"):
        """
        Args:
            history_file: Path to the CSV history file.
            max_history_size: Maximum number of history entries to keep.
            encoding: File encoding for CSV operations.
        """
        self._history: List[Calculation] = []
        self._history_file = history_file
        self._max_history_size = max_history_size
        self._encoding = encoding
        self._observers: List[CalculatorObserver] = []

    # ── Observer management ──────────────────────────────────────────────────

    def register_observer(self, observer: CalculatorObserver) -> None:
        """Register a new observer."""
        self._observers.append(observer)

    def remove_observer(self, observer: CalculatorObserver) -> None:
        """Remove an observer."""
        self._observers.remove(observer)

    def notify_observers(self, calculation: Calculation) -> None:
        """Notify all registered observers of a new calculation."""
        for observer in self._observers:
            observer.update(calculation)

    # ── History management ───────────────────────────────────────────────────

    def add(self, calculation: Calculation) -> None:
        """Add a calculation and notify observers."""
        self._history.append(calculation)
        # Trim if over max size
        if len(self._history) > self._max_history_size:
            self._history = self._history[-self._max_history_size:]
        self.notify_observers(calculation)

    def get_history(self) -> List[Calculation]:
        """Return a copy of the current history."""
        return list(self._history)

    def set_history(self, history: List[Calculation]) -> None:
        """Replace the current history (used by undo/redo)."""
        self._history = list(history)

    def clear(self) -> None:
        """Clear all history."""
        self._history.clear()

    def __len__(self) -> int:
        return len(self._history)

    # ── Serialization ────────────────────────────────────────────────────────

    def save_to_csv(self) -> None:
        """
        Save history to CSV file using pandas.

        Raises:
            HistoryError: If saving fails.
        """
        try:
            self._history_file.parent.mkdir(parents=True, exist_ok=True)
            if not self._history:
                df = pd.DataFrame(columns=["operation", "a", "b", "result", "timestamp"])
            else:
                records = [calc.to_dict() for calc in self._history]
                df = pd.DataFrame(records)
            df.to_csv(self._history_file, index=False, encoding=self._encoding)
        except Exception as e:
            raise HistoryError(f"Failed to save history to CSV: {e}")

    def load_from_csv(self) -> None:
        """
        Load history from CSV file using pandas.

        Raises:
            HistoryError: If loading fails.
        """
        from app.operations import OperationFactory
        from app.exceptions import ValidationError

        if not self._history_file.exists():
            raise HistoryError(f"History file not found: {self._history_file}")

        try:
            df = pd.read_csv(self._history_file, encoding=self._encoding)
        except Exception as e:
            raise HistoryError(f"Failed to read history CSV: {e}")

        required_columns = {"operation", "a", "b", "result", "timestamp"}
        if not required_columns.issubset(df.columns):
            raise HistoryError(
                f"History CSV is missing required columns. "
                f"Expected: {required_columns}, Got: {set(df.columns)}"
            )

        loaded = []
        for _, row in df.iterrows():
            try:
                operation = OperationFactory.create(row["operation"])
                a = float(row["a"])
                b = float(row["b"])
                result = float(row["result"])
                calc = Calculation(operation, a, b, result)
                calc.timestamp = datetime.fromisoformat(str(row["timestamp"]))
                loaded.append(calc)
            except (ValidationError, ValueError, KeyError) as e:
                raise HistoryError(f"Malformed history row: {row.to_dict()} — {e}")

        self._history = loaded

    def to_dataframe(self) -> pd.DataFrame:
        """Convert history to a pandas DataFrame."""
        if not self._history:
            return pd.DataFrame(columns=["operation", "a", "b", "result", "timestamp"])
        records = [calc.to_dict() for calc in self._history]
        return pd.DataFrame(records)