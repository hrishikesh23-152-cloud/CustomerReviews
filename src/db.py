
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "reviewss.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id  INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL UNIQUE,
                review TEXT NOT NULL UNIQUE,
                label TEXT NOT NULL,
                score INTEGER,
                theme TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_review(list_of_reviews: list):
    with get_connection() as conn:
        for review in list_of_reviews:
            conn.execute("""
                INSERT INTO reviews
                (customer_name, review, label, score, theme)
                VALUES (?, ?, ?, ?, ?)
            """, (
                review["Name"],
                review["Review"],
                review["Sentiment"].lower(),
                int(str(review["Rating"]).split("/")[0]),
                review["Theme"]
            ))


def get_reviews():
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT customer_name, review, label, score, theme
            FROM reviews
            ORDER BY id DESC
        """).fetchall()

        return [
            {
                "Name": row["customer_name"],
                "Review": row["review"],
                "Sentiment": row["label"].title(),
                "Rating": f'{row["score"]}/5',
                "Theme": row["theme"]
            }
            for row in rows
        ]

def delete_review(customer_name: str, review: str):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM reviews
            WHERE customer_name = ? AND review = ?
        """, (customer_name, review))
        conn.commit()

def delete_all_reviews():
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM reviews
        """)
        conn.commit()

def close_connection():
    pass


initialize_db()
