"""Tests for Logger."""

import pytest
from pathlib import Path
from app.logger import Logger


@pytest.fixture(autouse=True)
def reset_logger():
    Logger.reset()
    yield
    Logger.reset()


class TestLogger:
    def test_singleton(self, tmp_path):
        l1 = Logger(tmp_path / "a.log")
        l2 = Logger(tmp_path / "b.log")
        assert l1 is l2

    def test_log_file_created(self, tmp_path):
        log_file = tmp_path / "test.log"
        logger = Logger(log_file)
        logger.info("test message")
        assert log_file.exists()

    def test_info_logged(self, tmp_path):
        log_file = tmp_path / "test.log"
        logger = Logger(log_file)
        logger.info("info message")
        content = log_file.read_text()
        assert "info message" in content

    def test_debug_logged(self, tmp_path):
        log_file = tmp_path / "test.log"
        logger = Logger(log_file)
        logger.debug("debug message")
        content = log_file.read_text()
        assert "debug message" in content

    def test_error_logged(self, tmp_path):
        log_file = tmp_path / "test.log"
        logger = Logger(log_file)
        logger.error("error message")
        content = log_file.read_text()
        assert "error message" in content

    def test_warning_logged(self, tmp_path):
        log_file = tmp_path / "test.log"
        logger = Logger(log_file)
        logger.warning("warning message")
        content = log_file.read_text()
        assert "warning message" in content

    def test_get_logger_returns_logger(self, tmp_path):
        import logging
        logger = Logger(tmp_path / "test.log")
        assert isinstance(logger.get_logger(), logging.Logger)