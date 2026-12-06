import sqlite3
from contextlib import closing

from database import save_quote


def test_save_quote(monkeypatch, tmp_path):
    database_path = tmp_path / "test_quotes.db"

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_PATH", str(database_path))

    save_quote(6750, 8250, "Medium", "No")

    with closing(sqlite3.connect(database_path)) as conn:
        result = conn.execute(
            "SELECT minimum, maximum, complexity, inspection FROM quotes"
        ).fetchone()

    assert result == (6750, 8250, "Medium", "No")


def test_multiple_quotes(monkeypatch, tmp_path):
    database_path = tmp_path / "test_quotes.db"

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_PATH", str(database_path))

    save_quote(6750, 8250, "Medium", "No")
    save_quote(8437.50, 10312.50, "High", "Yes")

    with closing(sqlite3.connect(database_path)) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM quotes"
        ).fetchone()[0]

    assert count == 2