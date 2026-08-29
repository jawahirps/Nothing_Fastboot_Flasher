"""Logging configuration and utilities."""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional


def setup_logging(
    log_dir: Optional[Path] = None,
    level: int = logging.INFO,
    console: bool = True,
) -> None:
    """Configure logging for the application."""
    if log_dir:
        log_dir = Path(log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)

    # Create logger
    logger = logging.getLogger("nothing_device_manager")
    logger.setLevel(level)

    # Clear existing handlers
    logger.handlers.clear()

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # File handler
    if log_dir:
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / "flasher.log",
            maxBytes=10 * 1024 * 1024,  # 10 MB
            backupCount=5,
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Device-specific log handler
        device_handler = logging.handlers.RotatingFileHandler(
            log_dir / "devices.log",
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
        )
        device_handler.setLevel(logging.DEBUG)
        device_handler.setFormatter(formatter)
        device_logger = logging.getLogger("nothing_device_manager.device")
        device_logger.addHandler(device_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(f"nothing_device_manager.{name}")
