
import sqlite3
from pathlib import Path
from contextlib import contextmanager


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# SQLite database file path
DATABASE_PATH = BASE_DIR / "data" / "helpdesk.db"


@contextmanager
def get_connection():
    """Provide a managed SQLite database connection."""

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
