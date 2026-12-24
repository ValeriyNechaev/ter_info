from pathlib import Path
import sqlite3
import random

DATABASE = Path(__file__).resolve().parents[1] / "Лабораторная_2" / "markov.db"
MAX_ORDER = 13
ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя .,!?"


def normalize_text(text):
    clean = "".join(char if char in ALPHABET else " " for char in text.lower())
    context = " ".join(clean.split())
    if context and clean.endswith(" "):
        context += " "
    return context


def get_distribution(conn, context, order):
    for k in range(min(order, len(context)), -1, -1):
        suffix = context[-k:] if k > 0 else ""
        rows = conn.execute(
            f"SELECT symbol, probability FROM markov_{k} WHERE context = ?",
            (suffix,)
        ).fetchall()

        if rows:
            return rows

    raise ValueError("В базе нет вероятностей.")


def generate_text(conn, text, length, order):
    if not 0 <= order <= MAX_ORDER or length < 0:
        raise ValueError("Недопустимый порядок или длина.")

    context = normalize_text(text)
    result = []

    for _ in range(length):
        rows = get_distribution(conn, context, order)
        symbols, probabilities = zip(*rows)
        symbol = random.choices(symbols, weights=probabilities, k=1)[0]
        result.append(symbol)
        context += symbol

    return text + "".join(result)


def main():
    try:
       
        database = DATABASE if DATABASE.is_file() else Path(r"E:\2 лаба\markov.db")

        text = input("Введите начальный текст: ")
        if not text.strip() or any(char not in ALPHABET for char in text.lower()):
            raise ValueError("Введите коректные символы")

        order = int(input("Порядок цепи Маркова (0–13): "))
        length = int(input("Количество новых символов: "))


        conn = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            result = generate_text(conn, text, length, order)
            print("\nРезультат генерации:\n", result, sep="")
            print(f"\nДобавлено символов: {len(result) - len(text)}")
        finally:
            conn.close()
    except (ValueError, sqlite3.Error) as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
