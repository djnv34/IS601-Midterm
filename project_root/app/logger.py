"""
Logger module for the calculator application.
Configures Python's logging module for file and console output.
"""

import logging
from pathlib import Path


class Logger:
    """
    Singleton-style logger for the calculator application.
    Configures logging to both file and console.
    """

    _instance = None
    _initialized = False

    def __new__(cls, log_file: Path = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, log_file: Path = None):
        if self._initialized:
            return
        self._initialized = True
        self._log_file = log_file or Path("logs/calculator.log")
        self._setup_logging()

    def _setup_logging(self):
        """Configure the logging system."""
        self._log_file.parent.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger("calculator")
        self.logger.setLevel(logging.DEBUG)

        # Remove existing handlers to avoid duplicates
        self.logger.handlers.clear()

        # File handler
        file_handler = logging.FileHandler(self._log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)

        # Console handler (WARNING and above)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)
        console_formatter = logging.Formatter("%(levelname)s: %(message)s")
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

    def get_logger(self) -> logging.Logger:
        """Return the configured logger instance."""
        return self.logger

    def info(self, message: str):
        """Log an INFO message."""
        self.logger.info(message)

    def warning(self, message: str):
        """Log a WARNING message."""
        self.logger.warning(message)

    def error(self, message: str):
        """Log an ERROR message."""
        self.logger.error(message)

    def debug(self, message: str):
        """Log a DEBUG message."""
        self.logger.debug(message)

    @classmethod
    def reset(cls):
        """Reset the singleton (mainly for testing)."""
        if cls._instance is not None:
            for handler in cls._instance.logger.handlers[:]:
                handler.close()
                cls._instance.logger.removeHandler(handler)
        cls._instance = None
        cls._initialized = False