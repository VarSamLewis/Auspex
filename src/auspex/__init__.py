"""Auspex: A high-performance logging library with SQLite backend.

Auspex provides a thread-safe logger that efficiently batches log records
to a SQLite database with Write-Ahead Logging (WAL) enabled for optimal
performance in high-throughput logging scenarios.

Example:
    >>> from auspex import Auspex
    >>> logger = Auspex(db_path="logs.db", batch_size=100)
    >>> logger.info("Application started")
    >>> logger.warning("This is a warning")
    >>> logger.flush()  # Manually flush remaining logs
"""

from .main import Auspex

__version__ = "0.1.0"
__author__ = "Auspex Contributors"
__all__ = ["Auspex"]
