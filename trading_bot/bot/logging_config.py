"""Logging configuration: file + console, structured for API and errors."""

import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logging(
    log_dir: str = "logs",
    log_level: int = logging.INFO,
    log_to_console: bool = True,
) -> logging.Logger:
    """
    Configure logging to a file and optionally to console.
    Returns the root logger used by the bot.
    """
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Single log file per day for easier inspection
    log_file = log_path / f"trading_bot_{datetime.utcnow().strftime('%Y-%m-%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(log_level)
    file_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)

    root = logging.getLogger("trading_bot")
    root.setLevel(log_level)
    root.handlers.clear()
    root.addHandler(file_handler)

    if log_to_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(file_format)
        root.addHandler(console_handler)

    return root
