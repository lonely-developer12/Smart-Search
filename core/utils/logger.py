"""
Centralized Logging System
============================
Structured, multi-level logging with file and console output.

Purpose:
--------
Provides centralized application logging with different output destinations
and severity levels. Enables debugging, monitoring, and audit trails.

Features:
- Console output (INFO level) - user-facing messages
- Debug file (DEBUG level) - detailed technical information
- Error file (ERROR level) - dedicated error tracking
- Automatic daily log rotation by filename
- Formatted output with timestamps and locations
- Extra context support (kwargs)

Log Levels (standard hierarchy):
- DEBUG: Detailed technical information for development
- INFO: General informational messages
- WARNING: Warning conditions that should be reviewed
- ERROR: Error events that may be recoverable
- CRITICAL: Critical conditions requiring immediate action

Output Destinations:
1. Console: INFO and above (user-visible)
2. General log: DEBUG and above (technical details)
3. Error log: ERROR and above (separate error tracking)

Files Created:
- logs/app_YYYY-MM-DD.log - All messages
- logs/errors_YYYY-MM-DD.log - Errors only
- New files created daily

Format:
Console: {time} - {logger} - {level} - {message}
File:    {time} - {logger} - {level} - [{file}:{line}] - {message}

Usage Examples:
    >>> logger.info("User searched for 'Pythagorean theorem'")
    >>> logger.warning("Slow Wikipedia response: 3.2 seconds")
    >>> logger.error("Formula detection failed", exception=e)
    >>> logger.debug("Cache hit for key: formula_ohms_law")
"""

import logging
import os
from datetime import datetime
from pathlib import Path


class AppLogger:
    """
    Centralized application logging system.

    Provides structured logging with multiple output destinations
    and severity levels. Thread-safe and suitable for many concurrent
    application activities.

    Design:
    - Single logger instance (singleton-like)
    - Multiple handlers for different purposes
    - Configurable log directory
    - Automatic file initialization
    """

    def __init__(self, log_dir: str = "logs"):
        """
        Initialize the logging system.

        Args:
            log_dir (str): Directory for log files
                          Default: "logs/" (created if missing)

        On initialization:
        - Creates log directory if needed
        - Sets up console handler (user-visible)
        - Sets up debug file handler (all details)
        - Sets up error file handler (errors only)
        - Configures formatters and levels
        - Removes duplicate handlers
        """
        self.log_dir = log_dir
        Path(log_dir).mkdir(exist_ok=True)

        # Create logger
        self.logger = logging.getLogger("LearningAssistant")
        self.logger.setLevel(logging.DEBUG)

        # Remove existing handlers to prevent duplicates
        self.logger.handlers = []

        # Date for filenames
        today = datetime.now().strftime("%Y-%m-%d")

        # Console handler (INFO level)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        console_handler.setFormatter(console_format)

        # Debug file handler (DEBUG level)
        debug_file = os.path.join(log_dir, f"app_{today}.log")
        debug_handler = logging.FileHandler(debug_file)
        debug_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        debug_handler.setFormatter(file_format)

        # Error file handler (ERROR level)
        error_file = os.path.join(log_dir, f"errors_{today}.log")
        error_handler = logging.FileHandler(error_file)
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_format)

        # Add handlers to logger
        self.logger.addHandler(console_handler)
        self.logger.addHandler(debug_handler)
        self.logger.addHandler(error_handler)

    def debug(self, message: str, **kwargs):
        """
        Log a debug message (most detailed level).

        Args:
            message (str): Message to log
            **kwargs: Extra context to include in log

        Use for:
        - Function entry/exit
        - Variable values
        - Internal state information
        - Performance metrics

        Example:
            >>> logger.debug("Cache lookup", key="formula_ohms_law", hit=True)
        """
        self.logger.debug(message, extra=kwargs)

    def info(self, message: str, **kwargs):
        """
        Log an informational message.

        Args:
            message (str): Message to log
            **kwargs: Extra context to include

        Use for:
        - Application events
        - User actions
        - Process milestones
        - State transitions

        Example:
            >>> logger.info("User searched for", query="Pythagorean theorem")
        """
        self.logger.info(message, extra=kwargs)

    def warning(self, message: str, **kwargs):
        """
        Log a warning message.

        Args:
            message (str): Message to log
            **kwargs: Extra context

        Use for:
        - Unexpected but recoverable conditions
        - Performance issues
        - Deprecated usage
        - Fallback activation

        Example:
            >>> logger.warning("Slow API response", time_ms=3200, threshold_ms=1000)
        """
        self.logger.warning(message, extra=kwargs)

    def error(self, message: str, exception: Exception = None, **kwargs):
        """
        Log an error message.

        Args:
            message (str): Error description
            exception (Exception, optional): Python exception for stack trace
            **kwargs: Extra context

        Use for:
        - Recoverable error conditions
        - Failed operations
        - API errors
        - Invalid input

        Note: Automatically logs full traceback if exception provided

        Example:
            >>> try:
            ...     response = requests.get(url)
            ... except Exception as e:
            ...     logger.error("Wikipedia fetch failed", exception=e, url=url)
        """
        if exception:
            self.logger.error(message, exc_info=True, extra=kwargs)
        else:
            self.logger.error(message, extra=kwargs)

    def critical(self, message: str, **kwargs):
        """
        Log a critical message (highest severity).

        Args:
            message (str): Critical condition description
            **kwargs: Extra context

        Use for:
        - Unrecoverable errors
        - System failures
        - Data integrity issues
        - Immediate action required

        Example:
            >>> logger.critical("Database connection lost", host=db_host)
        """
        self.logger.critical(message, extra=kwargs)


# Global logger instance
app_logger = AppLogger()
