"""
Memento Design Pattern implementation for undo/redo functionality.
"""

from typing import List, Optional
from app.calculation import Calculation


class HistoryMemento:
    """
    Memento object storing a snapshot of the calculator history state.
    """

    def __init__(self, history: List[Calculation]):
        """
        Store a deep copy of the history list.

        Args:
            history: The current list of calculations to snapshot.
        """
        self._state: List[Calculation] = list(history)

    def get_state(self) -> List[Calculation]:
        """Return the saved history state."""
        return list(self._state)


class CalculatorMemento:
    """
    Manages undo/redo stacks using the Memento pattern.
    """

    def __init__(self):
        """Initialize empty undo and redo stacks."""
        self._undo_stack: List[HistoryMemento] = []
        self._redo_stack: List[HistoryMemento] = []

    def save(self, history: List[Calculation]) -> None:
        """
        Save the current state to the undo stack and clear the redo stack.

        Args:
            history: Current calculation history to save.
        """
        self._undo_stack.append(HistoryMemento(history))
        self._redo_stack.clear()

    def undo(self, current_history: List[Calculation]) -> Optional[List[Calculation]]:
        """
        Restore the previous state.

        Args:
            current_history: The current history before undoing.

        Returns:
            The previous history state, or None if nothing to undo.
        """
        if not self._undo_stack:
            return None
        # Save current state to redo stack
        self._redo_stack.append(HistoryMemento(current_history))
        memento = self._undo_stack.pop()
        return memento.get_state()

    def redo(self, current_history: List[Calculation]) -> Optional[List[Calculation]]:
        """
        Restore the next state (after an undo).

        Args:
            current_history: The current history before redoing.

        Returns:
            The next history state, or None if nothing to redo.
        """
        if not self._redo_stack:
            return None
        # Save current state to undo stack
        self._undo_stack.append(HistoryMemento(current_history))
        memento = self._redo_stack.pop()
        return memento.get_state()

    def can_undo(self) -> bool:
        """Return True if undo is available."""
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        """Return True if redo is available."""
        return len(self._redo_stack) > 0

    def clear(self) -> None:
        """Clear both undo and redo stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()