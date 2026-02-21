"""Auspex: A high-performance logging library with SQLite backend.

This module provides a thread-safe logger that efficiently batches log records
to a SQLite database with Write-Ahead Logging (WAL) enabled for optimal performance.
"""

import sqlite3
import logging
import atexit
import threading
from typing import List, Tuple, Any


class Auspex(logging.Logger):
    """A high-performance logger that batches logs to SQLite.

    Extends the standard logging.Logger to efficiently store log records in a SQLite
    database. Uses write-ahead logging and batching for optimal performance in
    high-throughput logging scenarios.

    Attributes:
        db_path: Path to the SQLite database file.
        batch_size: Number of logs to buffer before flushing to database.
        buffer: In-memory buffer for log records.
        lock: Threading lock for thread-safe operations.
    """

    def __init__(
        self,
        db_path: str = "auspex.db",
        batch_size: int = 100,
        level: int = logging.INFO,
    ) -> None:
        """Initialize the Auspex logger.

        Args:
            db_path: Path to the SQLite database file. Defaults to "auspex.db".
            batch_size: Number of log records to buffer before flushing to database.
                       Defaults to 100.
            level: Logging level. Defaults to logging.INFO.
        """
        super().__init__("Auspex", level)

        self.db_path: str = db_path
        self.batch_size: int = batch_size
        self.buffer: List[Tuple[str, str]] = []
        self.lock: threading.Lock = threading.Lock()

        self._prep_db()

        handler: logging.StreamHandler[Any] = logging.StreamHandler()
        handler.emit = self.emit  # type: ignore[method-assign]
        self.addHandler(handler)

        atexit.register(self.flush)

    def _prep_db(self) -> None:
        """Initialize the SQLite database with required schema.

        Creates the logs table if it doesn't exist and enables Write-Ahead Logging
        for better concurrency and performance.

        Raises:
            sqlite3.Error: If database initialization fails.
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("""CREATE TABLE IF NOT EXISTS logs 
                            (id INTEGER PRIMARY KEY AUTOINCREMENT,
                             level TEXT, 
                             msg TEXT, 
                             time DATETIME DEFAULT CURRENT_TIMESTAMP)""")

    def emit(self, record: logging.LogRecord) -> None:
        """Handle a log record by buffering it for batch insertion.

        This method is called by the logging framework when a log record is emitted.
        It buffers the record and flushes to database when batch_size is reached.

        Args:
            record: The log record to process.
        """
        with self.lock:
            self.buffer.append((record.levelname, record.getMessage()))

        if len(self.buffer) >= self.batch_size:
            self.flush()

    def flush(self) -> None:
        """Flush buffered log records to the SQLite database in a single transaction.

        Writes all buffered log records to the database in one transaction for
        efficiency. Clears the buffer on success. On failure, prints error message
        but does not raise an exception.
        """
        with self.lock:
            if not self.buffer:
                return

            try:
                with sqlite3.connect(self.db_path) as conn:
                    conn.executemany("INSERT INTO logs (level, msg) VALUES (?, ?)", self.buffer)
                self.buffer.clear()
            except Exception as e:
                print(f"Auspex Critical Failure: Could not yeet logs to DB: {e}")
