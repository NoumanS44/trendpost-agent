import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from app.core.config import ROOT

DB_PATH = ROOT / "data" / "trendpost.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS raw_trends (
    url_hash    TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    url         TEXT NOT NULL,
    source      TEXT NOT NULL,
    engagement  INTEGER DEFAULT 0,
    rank        INTEGER DEFAULT 0,
    published   TEXT,
    first_seen  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS posted_topics (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    tokens     TEXT NOT NULL,
    post_url   TEXT,
    status     TEXT DEFAULT 'posted',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approved_posts (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    topic      TEXT NOT NULL,
    post_text  TEXT NOT NULL,
    status     TEXT DEFAULT 'approved',
    linkedin_url TEXT,
    created_at TEXT NOT NULL
);
"""

def _connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

@contextmanager
def tx():
    """Transaction: error aaye to rollback, warna commit."""
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with tx() as c:
        c.executescript(SCHEMA)

def _now():
    return datetime.now(timezone.utc).isoformat()

def save_raw_trends(trends, url_hash_fn) -> int:
    """Raw data pehle save. Naye items ki ginti wapas karta hai."""
    rows = []
    for t in trends:
        try:
            rows.append((
                url_hash_fn(t.url), t.title, t.url, t.source, t.engagement,
                t.rank, t.published.isoformat() if t.published else None, _now(),
            ))
        except Exception as e:
            print(f"[DB] skipped bad item: {e}")
    with tx() as c:
        before = c.total_changes
        c.executemany(
            "INSERT OR IGNORE INTO raw_trends VALUES (?,?,?,?,?,?,?,?)", rows
        )
        return c.total_changes - before

def get_posted_tokens() -> list[set]:
    with tx() as c:
        rows = c.execute("SELECT tokens FROM posted_topics").fetchall()
    return [set(r["tokens"].split()) for r in rows]

def add_posted_topic(title: str, tokens: set, post_url: str | None = None,
                     status: str = "posted"):
    with tx() as c:
        c.execute(
            "INSERT INTO posted_topics (title, tokens, post_url, status, created_at) "
            "VALUES (?,?,?,?,?)",
            (title, " ".join(sorted(tokens)), post_url, status, _now()),
        )

def save_approved_post(topic: str, post_text: str):
    with tx() as c:
        c.execute(
            "INSERT INTO approved_posts (topic, post_text, created_at) VALUES (?,?,?)",
            (topic, post_text, _now()),
        )