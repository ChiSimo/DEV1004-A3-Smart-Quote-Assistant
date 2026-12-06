import os
import sqlite3
import psycopg
from contextlib import closing


def save_quote(minimum, maximum, complexity, inspection):
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        with psycopg.connect(database_url, connect_timeout=10) as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS quotes (
                        id SERIAL PRIMARY KEY,
                        minimum REAL NOT NULL,
                        maximum REAL NOT NULL,
                        complexity TEXT NOT NULL,
                        inspection TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                cursor.execute("""
                    INSERT INTO quotes
                    (minimum, maximum, complexity, inspection)
                    VALUES (%s, %s, %s, %s)
                """, (minimum, maximum, complexity, inspection))

    else:
        database_path = os.getenv("DATABASE_PATH", "quotes.db")

        with closing(sqlite3.connect(database_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS quotes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    minimum REAL NOT NULL,
                    maximum REAL NOT NULL,
                    complexity TEXT NOT NULL,
                    inspection TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                INSERT INTO quotes
                (minimum, maximum, complexity, inspection)
                VALUES (?, ?, ?, ?)
            """, (minimum, maximum, complexity, inspection))

            conn.commit()