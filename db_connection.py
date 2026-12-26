
import os
import mysql.connector
from dotenv import load_dotenv

# Load database settings from .env
load_dotenv()


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "3715"),
        database=os.getenv("DB_NAME", "querymind_ai"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

    return connection
