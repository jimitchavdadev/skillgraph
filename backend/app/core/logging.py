"""Structured JSON-friendly logging setup."""

import logging
import sys


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger with consistent timestamped formatting."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
        stream=sys.stdout,
        force=True,
    )
