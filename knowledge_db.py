
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
KNOWLEDGE_DIR = ROOT / "knowledge"
DB_PATH = KNOWLEDGE_DIR / "devantra.db"

KNOWLEDGE_DIR.mkdir(exist_ok=True)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                subject TEXT NOT NULL,
                branch TEXT NOT NULL,
                topic TEXT NOT NULL,
                subtopic TEXT NOT NULL,

                title TEXT NOT NULL,
                content TEXT NOT NULL,
                keywords TEXT,

                source_title TEXT,
                source_url TEXT,
                source_page TEXT,

                verification_status TEXT DEFAULT 'unverified',
                version TEXT DEFAULT '1.0',

                diagram_path TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_subject_topic
            ON knowledge_chunks(subject, topic)
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS idx_subtopic
            ON knowledge_chunks(subtopic)
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                branch_code TEXT UNIQUE NOT NULL,
                branch_name TEXT NOT NULL
            )
        """)

        db.execute("""
            INSERT OR IGNORE INTO subjects
            (branch_code, branch_name)
            VALUES ('ECE', 'Electronics and Communication Engineering')
        """)

    print("DEVANTRA knowledge database initialized.")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
