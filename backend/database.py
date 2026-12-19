
import os
import psycopg


def get_connection():
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "db"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "hackathon_db"),
        user=os.getenv("POSTGRES_USER", "hackathon"),
        password=os.getenv("POSTGRES_PASSWORD", "hackathon"),
    )

def create_tables():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """CREATE TABLE IF NOT EXISTS drawings (
                id SERIAL PRIMARY KEY,
                title VARCHAR(100) NOT NULL,
                image_path TEXT NOT NULL,
                predicted_label VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );"""
            )
        conn.commit()