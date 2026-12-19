import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "hot.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS hot_items (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                platform    TEXT NOT NULL,
                item_key    TEXT NOT NULL,
                title       TEXT NOT NULL,
                author      TEXT,
                rank        INTEGER,
                heat        INTEGER,
                like_count  INTEGER,
                favorite    INTEGER,
                danmaku     INTEGER,
                tname       TEXT,
                pubdate     INTEGER,
                snapshot_at TEXT NOT NULL,
                UNIQUE (platform, item_key, snapshot_at)
            )
            """
        )


def save_items(items, snapshot_at):
    rows = []
    for item in items:
        rows.append((
            item["platform"],
            item["key"],
            item["title"],
            item.get("author"),
            item["rank"],
            item.get("heat"),
            item.get("like_count"),
            item.get("favorite"),
            item.get("danmaku"),
            item.get("tname"),
            item.get("pubdate"),
            snapshot_at,
        ))
    sql = """
        INSERT OR IGNORE INTO hot_items
            (platform, item_key, title, author, rank, heat, like_count, favorite, danmaku, tname, pubdate, snapshot_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    with connect() as conn:
        before = conn.total_changes
        conn.executemany(sql, rows)
        added = conn.total_changes - before
    return added


def count_items():
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM hot_items").fetchone()[0]
