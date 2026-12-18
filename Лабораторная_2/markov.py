from pathlib import Path 
import sqlite3
from collections import Counter 
import sys

BASE_DIR = Path(__file__).resolve().parent
TEXT_DIR = BASE_DIR / 'Русский'
DATABASE = BASE_DIR / 'markov.db'

MAX_ORDER = 13 
BATCH_SIZE = 100_000

ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя .,!?"


def text_read():

    files = list(TEXT_DIR.rglob("*.txt"))
    parts = []

    for file in files:
        content = file.read_text(encoding='utf-8').lower()
        parts.append(content)

    text = ' '.join(parts)

    clean_text = "".join(char if char in ALPHABET else ' '
                         for char in text
                         )

   
    norm_text = " ".join(clean_text.split())
    
    return norm_text

def connection():

    conn = sqlite3.connect(DATABASE)

    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")

    return conn 

def create_table(conn, order):
    table = f"markov_{order}"

    conn.execute(f"DROP TABLE IF EXISTS {table}")
    
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {table} (
            context TEXT NOT NULL,
            symbol TEXT NOT NULL,
            count INTEGER NOT NULL,
            probability REAL,
            PRIMARY KEY (context,symbol)
            )
        """)
    conn.commit()

def calculate_counts(conn, text, order):
    table = f"markov_{order}"

    total = len(text) - order

    query = f"""
        INSERT INTO {table} (context, symbol, count)
        VALUES (?, ?, ?)

        ON CONFLICT (context,symbol)
        DO UPDATE SET count = count + excluded.count
    """

    for start in range(0, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)

        frequencies = Counter(text[i:i + order + 1] 
                              for i in range(start, end))

        rows = []
        for sequence, count in frequencies.items():
            context = sequence[:-1]
            symbol = sequence[-1]

            rows.append((context, symbol, count))

        conn.executemany(query, rows)
        conn.commit()


def calculate_probabilities(conn, order):
    table = f"markov_{order}"

    conn.execute(f"""
        UPDATE {table} AS current
        SET probability = CAST(current.count AS REAL) / (
        SELECT SUM(other.count)
        FROM {table} AS other
        WHERE other.context = current.context
        )
    """)
    conn.commit()

def process_order(conn, text, order):
    create_table(conn, order)
    calculate_counts(conn, text, order)
    calculate_probabilities(conn, order)


def main():
    text = text_read()
    conn = connection()

    for order in range(MAX_ORDER + 1):
        print(f'Обработка порядка {order}', flush=True)
        process_order(conn, text, order)
        print(f'Порядок {order} завершен', flush=True)

    conn.close()


if __name__ == '__main__':
    main()


