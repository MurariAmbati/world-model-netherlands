"""Logging configuration."""

import logging
import sys
from pathlib import Path

from loguru import logger

# Remove default handler
logger.remove()


def setup_logging(
    level: str = "INFO",
    log_file: Path | None = None,
    format_string: str | None = None,
) -> None:
    """
    Configure logging for the application.
    
    Parameters
    ----------
    level : str
        Log level (DEBUG, INFO, WARNING, ERROR)
    log_file : Path, optional
        File to write logs to
    format_string : str, optional
        Custom format string
    """
    if format_string is None:
        format_string = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
    
    # Add console handler
    logger.add(
        sys.stderr,
        format=format_string,
        level=level,
        colorize=True,
    )
    
    # Add file handler if specified
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        logger.add(
            log_file,
            format=format_string,
            level=level,
            rotation="10 MB",
            retention="7 days",
        )


def get_logger(name: str) -> "logger":
    """Get a logger with given name."""
    return logger.bind(name=name)


# Configure default logging
setup_logging()
