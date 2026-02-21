# Auspex

A high-performance logging library with SQLite backend. Auspex provides a thread-safe logger that efficiently batches log records to a SQLite database with Write-Ahead Logging (WAL) enabled for optimal performance in high-throughput logging scenarios.

## Features

- **Thread-Safe**: Built-in locking ensures safe concurrent logging from multiple threads
- **High-Performance**: Batches log records for efficient database writes
- **Write-Ahead Logging**: SQLite WAL mode enabled for better concurrency
- **Type-Hinted**: Full PEP 561 compliance for excellent IDE support
- **Python 3.8+**: Compatible with Python 3.8 and newer
- **Simple API**: Extends the standard `logging.Logger` for familiar usage

## Installation

```bash
pip install auspex
```

Or, for development:

```bash
git clone https://github.com/yourusername/auspex
cd auspex
pip install -e .
pip install -r requirements.txt
```

## Quick Start

```python
from auspex import Auspex

# Create a logger instance
logger = Auspex(db_path="logs.db", batch_size=100)

# Use it like any standard Python logger
logger.info("Application started")
logger.warning("This is a warning message")
logger.error("An error occurred")
logger.debug("Debug information")

# Logs are automatically flushed when batch_size is reached
# Or manually flush remaining logs
logger.flush()
```

## Configuration

### Parameters

- **`db_path`** (str, default: `"auspex.db"`): Path to the SQLite database file
- **`batch_size`** (int, default: `100`): Number of log records to buffer before flushing to database
- **`level`** (int, default: `logging.INFO`): Logging level (see Python's logging module)

### Example with Custom Configuration

```python
import logging
from auspex import Auspex

logger = Auspex(
    db_path="/var/log/myapp.db",
    batch_size=500,
    level=logging.DEBUG
)

logger.debug("This debug message will be logged")
```

## Database Schema

Auspex automatically creates the following table in SQLite:

```sql
CREATE TABLE logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level TEXT,
    msg TEXT,
    time DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

## Type Hints

Auspex is fully type-hinted and compatible with type checkers like mypy:

```python
from auspex import Auspex

logger: Auspex = Auspex(db_path="logs.db")
logger.info("Type-safe logging")
```

## How It Works

1. **Buffering**: Log records are buffered in memory
2. **Automatic Flushing**: When the buffer reaches `batch_size`, logs are written to the database in a single transaction
3. **Manual Flushing**: Call `logger.flush()` to immediately write buffered logs
4. **Automatic Cleanup**: Remaining logs are flushed automatically on program exit via `atexit`

## Performance Considerations

- Adjust `batch_size` based on your logging volume. Higher values (500-1000) are better for high-throughput scenarios
- WAL mode enables better concurrent reads during writes
- The SQLite database file can grow large; consider implementing log rotation or cleanup policies

## Thread Safety

Auspex is fully thread-safe. Multiple threads can log concurrently without explicit synchronization:

```python
import threading
from auspex import Auspex

logger = Auspex()

def worker(thread_id: int) -> None:
    for i in range(100):
        logger.info(f"Thread {thread_id} iteration {i}")

threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

logger.flush()
```

## Development

### Running Tests

```bash
pytest
```

### Type Checking

```bash
mypy src/
```

### Building the Package

```bash
python setup.py sdist bdist_wheel
```

### Publishing to PyPI

```bash
twine upload dist/*
```

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.
