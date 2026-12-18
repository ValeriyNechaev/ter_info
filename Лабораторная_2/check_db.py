
import sqlite3
import markov

conn = sqlite3.connect(markov.DATABASE)
text = markov.text_read()

tables = {
    row[0]
    for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )
}

print(f"Длина обработанного текста: {len(text)}")
print(f"Найдено таблиц: {len(tables)}")

for order in range(markov.MAX_ORDER + 1):
    table = f"markov_{order}"

    if table not in tables:
        print(f"Порядок {order}: ТАБЛИЦА ОТСУТСТВУЕТ")
        continue

    total = conn.execute(
        f"SELECT SUM(count) FROM {table}"
    ).fetchone()[0]

    expected = len(text) - order

    null_probabilities = conn.execute(
        f"SELECT COUNT(*) FROM {table} "
        "WHERE probability IS NULL"
    ).fetchone()[0]

    incorrect_sums = conn.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT context
            FROM {table}
            GROUP BY context
            HAVING ABS(SUM(probability) - 1.0) > 0.000001
        )
        """
    ).fetchone()[0]

    print(f"\nПорядок {order}:")
    print(f"  Последовательностей: {total}")
    print(f"  Ожидалось: {expected}")
    print(f"  Верное количество: {total == expected}")
    print(f"  Пустых вероятностей: {null_probabilities}")
    print(f"  Контекстов с неверной суммой: {incorrect_sums}")

conn.close()
