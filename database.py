
import sqlite3
import os
from pathlib import Path

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATABASE_PATH = BASE_DIR / "docverify.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            issuer TEXT NOT NULL,
            filename TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS verification_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            result TEXT NOT NULL,
            uploaded_filename TEXT
        )
    """)

    # Create the initial admin account if it does not exist
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")

    if not username or not password:
        connection.close()
        raise ValueError(
            "ADMIN_USERNAME and ADMIN_PASSWORD must be set in .env"
        )

    existing_admin = connection.execute(
        "SELECT id FROM admins WHERE username = ?",
        (username,)
    ).fetchone()

    if existing_admin is None:
        password_hash = generate_password_hash(password)

        connection.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    init_db()
    print("Database and admin account initialized successfully!")
