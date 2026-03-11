"""Unit tests for history management and observers."""

import pytest
import os
import pandas as pd
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.calculation import Calculation
from app.history import HistoryManager, LoggingObserver, AutoSaveObserver
from app.operations import Add, Multiply
from app.exceptions import HistoryError
from app.logger import Logger


@pytest.fixture(autouse=True)
def reset_logger():
    Logger.reset()
    yield
    Logger.reset()


def make_calc(op_name="add", a=1.0, b=2.0, result=3.0):
    from app.operations import OperationFactory
    op = OperationFactory.create(op_name)
    return Calculation(op, a, b, result)


@pytest.fixture
def history_manager(tmp_path):
    return HistoryManager(
        history_file=tmp_path / "history.csv",
        max_history_size=10,
    )


class TestHistoryManager:
    def test_add_and_get(self, history_manager):
        calc = make_calc()
        history_manager.add(calc)
        assert len(history_manager) == 1
        assert history_manager.get_history()[0] is calc

    def test_max_size_enforced(self, tmp_path):
        hm = HistoryManager(tmp_path / "h.csv", max_history_size=3)
        for i in range(5):
            hm.add(make_calc(a=float(i), b=1.0, result=float(i + 1)))
        assert len(hm) == 3

    def test_clear(self, history_manager):
        history_manager.add(make_calc())
        history_manager.clear()
        assert len(history_manager) == 0

    def test_set_history(self, history_manager):
        calcs = [make_calc(), make_calc(op_name="multiply", a=2.0, b=3.0, result=6.0)]
        history_manager.set_history(calcs)
        assert len(history_manager) == 2

    def test_get_history_returns_copy(self, history_manager):
        history_manager.add(make_calc())
        h1 = history_manager.get_history()
        h2 = history_manager.get_history()
        assert h1 is not h2

    def test_save_and_load_csv(self, history_manager):
        history_manager.add(make_calc("add", 1, 2, 3))
        history_manager.add(make_calc("multiply", 2, 3, 6))
        history_manager.save_to_csv()
        history_manager.clear()
        history_manager.load_from_csv()
        assert len(history_manager) == 2

    def test_load_nonexistent_csv(self, history_manager):
        with pytest.raises(HistoryError, match="not found"):
            history_manager.load_from_csv()

    def test_load_malformed_csv(self, tmp_path):
        bad_csv = tmp_path / "bad.csv"
        bad_csv.write_text("invalid,columns\n1,2\n")
        hm = HistoryManager(bad_csv, max_history_size=10)
        with pytest.raises(HistoryError, match="missing required columns"):
            hm.load_from_csv()

    def test_load_bad_operation(self, tmp_path):
        bad_csv = tmp_path / "bad_op.csv"
        bad_csv.write_text("operation,a,b,result,timestamp\nbadop,1,2,3,2024-01-01T00:00:00\n")
        hm = HistoryManager(bad_csv, max_history_size=10)
        with pytest.raises(HistoryError, match="Malformed history row"):
            hm.load_from_csv()

    def test_to_dataframe_empty(self, history_manager):
        df = history_manager.to_dataframe()
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0

    def test_to_dataframe_with_data(self, history_manager):
        history_manager.add(make_calc())
        df = history_manager.to_dataframe()
        assert len(df) == 1
        assert "operation" in df.columns

    def test_save_empty_history(self, history_manager):
        history_manager.save_to_csv()
        assert history_manager._history_file.exists()


class TestObservers:
    def test_logging_observer(self, tmp_path):
        Logger.reset()
        logger = Logger(tmp_path / "test.log")
        observer = LoggingObserver(logger)
        calc = make_calc()
        observer.update(calc)  # Should not raise

    def test_auto_save_observer(self, history_manager):
        observer = AutoSaveObserver(history_manager)
        calc = make_calc()
        history_manager.add(calc)
        observer.update(calc)  # Should not raise
        assert history_manager._history_file.exists()

    def test_register_and_notify_observers(self, history_manager, tmp_path):
        Logger.reset()
        mock_observer = MagicMock()
        history_manager.register_observer(mock_observer)
        calc = make_calc()
        history_manager.add(calc)
        mock_observer.update.assert_called_once_with(calc)

    def test_remove_observer(self, history_manager):
        mock_observer = MagicMock()
        history_manager.register_observer(mock_observer)
        history_manager.remove_observer(mock_observer)
        history_manager.add(make_calc())
        mock_observer.update.assert_not_called()