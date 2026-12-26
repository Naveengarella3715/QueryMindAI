
import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from db_connection import get_connection


def test_database_connection():
    connection = None

    try:
        connection = get_connection()
        assert connection.is_connected()
        print("SUCCESS: Connected to QueryMindAI MySQL database!")

    except Exception as error:
        print(f"FAILED: Database connection error: {error}")
        raise

    finally:
        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    test_database_connection()
