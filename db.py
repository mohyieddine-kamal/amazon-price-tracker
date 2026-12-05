import sqlite3
from datetime import datetime, timezone

DB_FILE = "prices.db"


def init_db(path: str = DB_FILE) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            url TEXT,
            price REAL,
            scraped_at TEXT
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_price_history_url ON price_history(url)")
    conn.commit()
    return conn


def insert_price(conn: sqlite3.Connection, title: str, url: str, price: float) -> None:
    conn.execute(
        "INSERT INTO price_history (title, url, price, scraped_at) VALUES (?, ?, ?, ?)",
        (title, url, price, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()


def get_last_price(conn: sqlite3.Connection, url: str):
    row = conn.execute(
        "SELECT price FROM price_history WHERE url = ? ORDER BY scraped_at DESC, id DESC LIMIT 1",
        (url,),
    ).fetchone()
    return row[0] if row else None
