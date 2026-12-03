"""Logging configuration utilities for the EGS data mining tool."""

import logging
import sys


def get_logger(name: str, verbose: bool = True) -> logging.Logger:
    """Get a configured logger instance.

    Args:
        name: Logger name (typically the module name).
        verbose: If True, set level to INFO; otherwise WARNING.

    Returns:
        Configured logger instance.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter("%(levelname)s: %(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO if verbose else logging.WARNING)
    return logger
