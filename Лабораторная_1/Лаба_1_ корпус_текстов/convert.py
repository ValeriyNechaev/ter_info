
from pathlib import Path
from pypdf import PdfReader

# Папка, в которой находится сам скрипт
BASE_DIR = Path(__file__).resolve().parent

# Общая статистика
total_size = 0
total_files = 0
empty_files = []
errors = []

# Статистика по языкам
statistics = {
    "Русский": {"files": 0, "size": 0},
    "English": {"files": 0, "size": 0}
}

# Ищем все PDF во всём проекте
pdf_files = [
    file for file in BASE_DIR.rglob("*.pdf")
    if "TXT" not in file.relative_to(BASE_DIR).parts
]

print(f"Найдено PDF-файлов: {len(pdf_files)}")

for pdf_file in pdf_files:
    try:
        # Открываем PDF
        reader = PdfReader(pdf_file)

        # Извлекаем текст со всех страниц
        text = ""

        for page in reader.pages:
            extracted = page.extract_text()

            if extracted:
                text += extracted + "\n"

        # Создаём папку TXT рядом с исходным PDF
        txt_dir = pdf_file.parent / "TXT"
        txt_dir.mkdir(exist_ok=True)

        # Формируем имя TXT-файла
        txt_file = txt_dir / (pdf_file.stem + ".txt")

        # Записываем извлечённый текст
        txt_file.write_text(text, encoding="utf-8")

        # Получаем размер текстового файла
        size = txt_file.stat().st_size

        total_size += size
        total_files += 1

        # Определяем язык по папке
        relative_path = pdf_file.relative_to(BASE_DIR)
        language = relative_path.parts[0]

        if language in statistics:
            statistics[language]["files"] += 1
            statistics[language]["size"] += size

        # Запоминаем PDF без извлечённого текста
        if not text.strip():
            empty_files.append(pdf_file.name)

        print(
            f"{pdf_file.name}: "
            f"{size / 1024:.2f} КБ"
        )

    except Exception as error:
        errors.append((pdf_file.name, str(error)))
        print(f"ОШИБКА: {pdf_file.name} — {error}")

# Итоговая статистика
print("\n" + "=" * 50)
print("ИТОГИ КОНВЕРТАЦИИ")
print("=" * 50)

print(f"Обработано PDF: {total_files}")
print(f"Создано TXT: {total_files}")

print(
    f"\nОбщий размер текста: "
    f"{total_size / (1024 * 1024):.2f} МиБ"
)

for language, data in statistics.items():
    print(f"\n{language}:")
    print(f"Количество файлов: {data['files']}")
    print(
        f"Размер текста: "
        f"{data['size'] / (1024 * 1024):.2f} МиБ"
    )

print(f"\nPDF без извлечённого текста: {len(empty_files)}")

for name in empty_files:
    print(f"  - {name}")

print(f"\nОшибок обработки: {len(errors)}")

for name, error in errors:
    print(f"  - {name}: {error}")

print("\nКонвертация завершена!")
