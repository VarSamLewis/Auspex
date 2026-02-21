"""Tests for Auspex logger."""

import logging
import sqlite3
import tempfile
from pathlib import Path

import pytest

from auspex import Auspex


@pytest.fixture
def temp_db() -> Path:
    """Create a temporary database file for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        return Path(f.name)


def test_auspex_initialization(temp_db: Path) -> None:
    """Test Auspex logger initialization."""
    logger = Auspex(db_path=str(temp_db), batch_size=10, level=logging.INFO)

    assert logger.name == "Auspex"
    assert logger.level == logging.INFO
    assert logger.batch_size == 10
    assert logger.db_path == str(temp_db)
    assert len(logger.buffer) == 0


def test_database_creation(temp_db: Path) -> None:
    """Test that database and table are created correctly."""
    logger = Auspex(db_path=str(temp_db), batch_size=100)

    # Check that database file exists
    assert temp_db.exists()

    # Check that logs table exists
    with sqlite3.connect(str(temp_db)) as conn:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='logs'")
        assert cursor.fetchone() is not None


def test_logging_and_buffering(temp_db: Path) -> None:
    """Test that logs are buffered correctly."""
    logger = Auspex(db_path=str(temp_db), batch_size=5)

    # Log messages
    logger.info("Test message 1")
    logger.warning("Test message 2")
    logger.error("Test message 3")

    # Check buffer
    assert len(logger.buffer) == 3
    assert logger.buffer[0] == ("INFO", "Test message 1")
    assert logger.buffer[1] == ("WARNING", "Test message 2")
    assert logger.buffer[2] == ("ERROR", "Test message 3")


def test_automatic_flush_on_batch_size(temp_db: Path) -> None:
    """Test that logs are flushed when batch size is reached."""
    logger = Auspex(db_path=str(temp_db), batch_size=3)

    # Log 3 messages (reaches batch_size)
    logger.info("Message 1")
    logger.info("Message 2")
    assert len(logger.buffer) == 2

    logger.info("Message 3")
    # After this, buffer should be flushed automatically
    assert len(logger.buffer) == 0

    # Check database contains the logs
    with sqlite3.connect(str(temp_db)) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM logs")
        count = cursor.fetchone()[0]
        assert count == 3


def test_manual_flush(temp_db: Path) -> None:
    """Test manual flushing of logs."""
    logger = Auspex(db_path=str(temp_db), batch_size=100)

    logger.info("Test log 1")
    logger.info("Test log 2")
    assert len(logger.buffer) == 2

    logger.flush()
    assert len(logger.buffer) == 0

    # Check database
    with sqlite3.connect(str(temp_db)) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM logs")
        count = cursor.fetchone()[0]
        assert count == 2


def test_flush_empty_buffer(temp_db: Path) -> None:
    """Test that flushing an empty buffer doesn't cause errors."""
    logger = Auspex(db_path=str(temp_db))

    # Should not raise any exception
    logger.flush()
    assert len(logger.buffer) == 0


def test_log_levels(temp_db: Path) -> None:
    """Test that different log levels are recorded correctly."""
    logger = Auspex(db_path=str(temp_db), batch_size=100, level=logging.DEBUG)

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")

    assert len(logger.buffer) == 5
    assert logger.buffer[0][0] == "DEBUG"
    assert logger.buffer[1][0] == "INFO"
    assert logger.buffer[2][0] == "WARNING"
    assert logger.buffer[3][0] == "ERROR"
    assert logger.buffer[4][0] == "CRITICAL"


def test_database_wal_mode(temp_db: Path) -> None:
    """Test that WAL mode is enabled in the database."""
    logger = Auspex(db_path=str(temp_db))

    with sqlite3.connect(str(temp_db)) as conn:
        cursor = conn.execute("PRAGMA journal_mode;")
        mode = cursor.fetchone()[0]
        assert mode.upper() == "WAL"


def test_thread_safety(temp_db: Path) -> None:
    """Test that logging is thread-safe."""
    import threading

    logger = Auspex(db_path=str(temp_db), batch_size=50)

    def log_messages(thread_id: int) -> None:
        for i in range(20):
            logger.info(f"Thread {thread_id} message {i}")

    threads = [threading.Thread(target=log_messages, args=(i,)) for i in range(5)]

    for thread in threads:
        thread.start()

    for thread in threads:
        thread.join()

    logger.flush()

    # Check that all 100 messages were logged
    with sqlite3.connect(str(temp_db)) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM logs")
        count = cursor.fetchone()[0]
        assert count == 100
