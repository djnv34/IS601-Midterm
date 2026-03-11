"""
Configuration management for the calculator application.
Uses python-dotenv to load settings from a .env file.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from app.exceptions import ConfigurationError

# Load environment variables from .env file
load_dotenv()


class CalculatorConfig:
    """
    Manages all configuration settings for the calculator application.
    Loads from environment variables with sensible defaults.
    """

    def __init__(self):
        """Load and validate configuration from environment variables."""
        self._load_config()

    def _load_config(self):
        """Load configuration from environment variables."""
        # Base directories
        self.log_dir = Path(os.getenv("CALCULATOR_LOG_DIR", "logs"))
        self.history_dir = Path(os.getenv("CALCULATOR_HISTORY_DIR", "history"))

        # Derived file paths
        self.log_file = self.log_dir / os.getenv("CALCULATOR_LOG_FILE", "calculator.log")
        self.history_file = self.history_dir / os.getenv("CALCULATOR_HISTORY_FILE", "history.csv")

        # History settings
        try:
            self.max_history_size = int(os.getenv("CALCULATOR_MAX_HISTORY_SIZE", "100"))
        except ValueError:
            raise ConfigurationError("CALCULATOR_MAX_HISTORY_SIZE must be an integer.")

        auto_save_str = os.getenv("CALCULATOR_AUTO_SAVE", "true").lower()
        self.auto_save = auto_save_str in ("true", "1", "yes")

        # Calculation settings
        try:
            self.precision = int(os.getenv("CALCULATOR_PRECISION", "10"))
        except ValueError:
            raise ConfigurationError("CALCULATOR_PRECISION must be an integer.")

        try:
            self.max_input_value = float(os.getenv("CALCULATOR_MAX_INPUT_VALUE", "1e15"))
        except ValueError:
            raise ConfigurationError("CALCULATOR_MAX_INPUT_VALUE must be a number.")

        self.default_encoding = os.getenv("CALCULATOR_DEFAULT_ENCODING", "utf-8")

        # Ensure directories exist
        self._ensure_directories()

    def _ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.history_dir.mkdir(parents=True, exist_ok=True)

    def __repr__(self) -> str:
        return (
            f"CalculatorConfig(log_dir={self.log_dir}, history_dir={self.history_dir}, "
            f"max_history_size={self.max_history_size}, auto_save={self.auto_save}, "
            f"precision={self.precision}, max_input_value={self.max_input_value})"
        )