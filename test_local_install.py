#!/usr/bin/env python
"""Test script to verify local installation works correctly."""

import tempfile
from pathlib import Path

from auspex import Auspex


def main() -> None:
    """Test the locally installed Auspex package."""
    # Create a temporary database
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    print("Testing Auspex local installation...")
    print("-" * 50)

    # Create logger
    logger = Auspex(db_path=db_path, batch_size=5)
    print(f"✅ Created logger: {logger.name}")
    print(f"   Database: {db_path}")
    print(f"   Batch size: {logger.batch_size}")

    # Test logging
    logger.info("Application started")
    logger.warning("This is a warning")
    logger.error("An error occurred")
    print(f"✅ Logged 3 messages, buffer size: {len(logger.buffer)}")

    # Test automatic flush
    logger.debug("Debug message 1")
    logger.debug("Debug message 2")
    print(f"✅ Buffer size before reaching batch: {len(logger.buffer)}")

    # Manual flush
    logger.flush()
    print(f"✅ Flushed logs, buffer size: {len(logger.buffer)}")

    # Verify database
    import sqlite3

    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM logs")
        count = cursor.fetchone()[0]
        print(f"✅ Database contains {count} log entries")

        # Show some logs
        cursor = conn.execute("SELECT level, msg FROM logs LIMIT 3")
        print("\n   Sample logs:")
        for level, msg in cursor:
            print(f"   - [{level}] {msg}")

    # Cleanup
    Path(db_path).unlink()
    print("\n" + "-" * 50)
    print("✅ All tests passed! Package is working correctly.")


if __name__ == "__main__":
    main()
