import os
import sys
import json
import csv
from pathlib import Path

from typing import List, Dict, Any

try:
    from weasyprint import HTML
except ImportError:
    print("Ошибка: не установлен пакет 'WeasyPrint'. Установите его командой:")
    print("    pip install weasyprint")
    sys.exit(1)


# Базовая директория проекта (где лежит main.py)
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"
FONTS_DIR = BASE_DIR / "fonts"
OUTPUT_DIR = BASE_DIR / "output"


# ========================= ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =========================

def list_data_files() -> List[Path]:
    """
    Возвращает список всех CSV и JSON файлов в ./data/.
    """
    if not DATA_DIR.exists():
        return []
    files = []
    for p in DATA_DIR.iterdir():
        if p.is_file() and p.suffix.lower() in {".csv", ".json"}:
            files.append(p)
    return sorted(files)


def list_template_files() -> List[Path]:
    """
    Возвращает список всех HTML-шаблонов в ./templates/.
    """
    if not TEMPLATES_DIR.exists():
        return []
    files = []
    for p in TEMPLATES_DIR.iterdir():
        if p.is_file() and p.suffix.lower() == ".html":
            files.append(p)
    return sorted(files)


def prompt_choice(items: List[Any], title: str, display_func=str) -> Any:
    """
    Универсальное меню выбора элемента списка по номеру.
    - items: список объектов
    - title: заголовок меню
    - display_func: функция, которая превращает объект в строку для отображения

    Возвращает выбранный элемент.
    """
    if not items:
        raise ValueError(f"Нет доступных вариантов для: {title}")

    while True:
        print(f"\n=== {title} ===")
        for idx, item in enumerate(items, start=1):
            print(f"[{idx}] {display_func(item)}")

        choice_str = input("Введите номер: ").strip()
        if not choice_str.isdigit():
            print("Некорректный ввод. Введите номер варианта.")
            continue

        choice = int(choice_str)
        if 1 <= choice <= len(items):
            return items[choice - 1]
        else:
            print(f"Номер вне диапазона 1..{len(items)}. Попробуйте ещё раз.")


def load_csv_data(path: Path) -> List[Dict[str, Any]]:
    """
    Читает CSV-файл и возвращает список словарей.
    Каждая строка -> dict(колонка -> значение).
    """
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"Файл CSV '{path.name}' пустой или без заголовка.")
        for row in reader:
            # Убираем возможные пробелы вокруг ключей
            clean_row = {k.strip(): v for k, v in row.items()}
            rows.append(clean_row)
    if not rows:
        raise ValueError(f"Файл CSV '{path.name}' не содержит данных.")
    return rows


def normalize_json_data(obj: Any, filename: str) -> List[Dict[str, Any]]:
    """
    Приводит JSON-структуру к списку словарей.
    Поддерживаемые варианты:
    - список объектов: [ {...}, {...} ]
    - словарь с одним ключом, внутри которого список: { "data": [ {...}, ... ] }
    """
    if isinstance(obj, list):
        if not obj:
            raise ValueError(f"JSON-файл '{filename}' содержит пустой список.")
        if not all(isinstance(x, dict) for x in obj):
            raise ValueError(f"JSON-файл '{filename}' должен содержать список объектов.")
        return obj

    if isinstance(obj, dict):
        # Пытаемся найти внутри список словарей
        list_values = [v for v in obj.values() if isinstance(v, list)]
        if len(list_values) == 1 and list_values[0]:
            if all(isinstance(x, dict) for x in list_values[0]):
                return list_values[0]

    raise ValueError(
        f"Неподдерживаемая структура JSON в файле '{filename}'. "
        f"Ожидается список объектов или словарь с одним списком объектов."
    )


def load_json_data(path: Path) -> List[Dict[str, Any]]:
    """
    Читает JSON-файл и возвращает список словарей.
    """
    with path.open("r", encoding="utf-8") as f:
        try:
            obj = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Ошибка разбора JSON в '{path.name}': {e}") from e

    rows = normalize_json_data(obj, path.name)
    if not rows:
        raise ValueError(f"JSON-файл '{path.name}' не содержит данных.")
    # Нормализуем ключи
    norm_rows: List[Dict[str, Any]] = []
    for row in rows:
        clean_row = {str(k).strip(): v for k, v in row.items()}
        norm_rows.append(clean_row)
    return norm_rows


def load_data_file(path: Path) -> List[Dict[str, Any]]:
    """
    Определяет тип файла (CSV/JSON) и загружает данные в список словарей.
    """
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return load_csv_data(path)
    elif suffix == ".json":
        return load_json_data(path)
    else:
        raise ValueError(f"Неподдерживаемый формат файла данных: {path.name}")


def extract_invoice_ids(rows: List[Dict[str, Any]]) -> List[str]:
    """
    Извлекает все уникальные значения поля 'invoice_id' из данных.
    Возвращает список строк (invoice_id), отсортированный.
    """
    # Проверяем наличие ключа хотя бы в одной строке
    field_present = any("invoice_id" in row for row in rows)
    if not field_present:
        raise ValueError("В данных отсутствует поле 'invoice_id'.")

    ids_set = set()
    for row in rows:
        if "invoice_id" in row:
            value = row["invoice_id"]
            if value is not None and value != "":
                ids_set.add(str(value))

    if not ids_set:
        raise ValueError("Не найдено ни одного корректного значения 'invoice_id'.")

    return sorted(ids_set, key=lambda x: (len(x), x))  # простая сортировка


def choose_invoice_id(invoice_ids: List[str]) -> str:
    """
    Показывает меню выбора invoice_id и возвращает выбранный идентификатор.
    """
    return prompt_choice(invoice_ids, "Выбор invoice_id", display_func=str)


def find_row_by_invoice_id(rows: List[Dict[str, Any]], invoice_id: str) -> Dict[str, Any]:
    """
    Находит первую строку с нужным invoice_id.
    """
    for row in rows:
        if "invoice_id" in row and str(row["invoice_id"]) == str(invoice_id):
            return row
    raise ValueError(f"Строка с invoice_id={invoice_id} не найдена.")


def load_template(path: Path) -> str:
    """
    Читает HTML-шаблон в строку.
    """
    with path.open("r", encoding="utf-8") as f:
        content = f.read()
    if not content.strip():
        raise ValueError(f"HTML-шаблон '{path.name}' пустой.")
    return content


def render_html(template_str: str, context: Dict[str, Any]) -> str:
    """
    Подставляет данные в HTML-шаблон через str.format().
    В шаблоне необходимо использовать плейсхолдеры вида {invoice_id}, {customer_name}, ...
    """
    # Превращаем все значения в строки, чтобы .format() не падал на None/числах
    safe_context = {k: ("" if v is None else v) for k, v in context.items()}
    try:
        html = template_str.format(**safe_context)
    except KeyError as e:
        missing = e.args[0]
        raise ValueError(
            f"В шаблоне используется плейсхолдер '{{{missing}}}', "
            f"но такого поля нет в данных."
        ) from e
    return html


def generate_pdf_from_html(html_str: str, output_path: Path) -> None:
    """
    Генерирует PDF из HTML-строки с помощью WeasyPrint и сохраняет в output_path.
    Использует base_url=BASE_DIR, чтобы корректно находились шрифты/картинки.
    """
    # Убеждаемся, что директория существует
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        HTML(string=html_str, base_url=str(BASE_DIR)).write_pdf(str(output_path))
    except Exception as e:
        raise IOError(f"Не удалось создать PDF-файл: {e}") from e


def open_pdf(path: Path) -> None:
    """
    Открывает PDF в системной программе в зависимости от ОС.
    - Windows: os.startfile
    - macOS:   open
    - Linux:   xdg-open (если доступен)
    """
    if not path.exists():
        print(f"Файл '{path}' не найден, не могу открыть.")
        return

    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            import subprocess
            subprocess.run(["open", str(path)], check=False)
        else:
            # Для Linux и прочих *nix
            import subprocess
            subprocess.run(["xdg-open", str(path)], check=False)
    except Exception as e:
        print(f"Не удалось автоматически открыть PDF: {e}")


# ========================= ОСНОВНОЙ СЦЕНАРИЙ =========================

def main() -> None:
    print("=== PDF Generator по CSV/JSON + HTML-шаблону (WeasyPrint) ===")

    # 1. Считываем список файлов данных
    data_files = list_data_files()
    if not data_files:
        print(f"Ошибка: в директории 'data' не найдено ни одного CSV/JSON файла.")
        return

    # 2. Считываем список HTML-шаблонов
    template_files = list_template_files()
    if not template_files:
        print(f"Ошибка: в директории 'templates' не найдено ни одного HTML-шаблона.")
        return

    # 3. Пользователь выбирает файл данных
    selected_data_file = prompt_choice(
        data_files,
        "Выбор файла данных (CSV/JSON)",
        display_func=lambda p: p.name,
    )

    # 4. Пользователь выбирает HTML-шаблон
    selected_template_file = prompt_choice(
        template_files,
        "Выбор HTML-шаблона",
        display_func=lambda p: p.name,
    )

    print(f"\nВыбран файл данных: {selected_data_file.name}")
    print(f"Выбран шаблон:      {selected_template_file.name}")

    # 5. Загружаем данные
    try:
        rows = load_data_file(selected_data_file)
    except Exception as e:
        print(f"\nОшибка при чтении файла данных: {e}")
        return

    # 6. Извлекаем invoice_id
    try:
        invoice_ids = extract_invoice_ids(rows)
    except Exception as e:
        print(f"\nОшибка при анализе invoice_id: {e}")
        return

    # 7. Пользователь выбирает invoice_id
    selected_invoice_id = choose_invoice_id(invoice_ids)
    print(f"\nВыбран invoice_id: {selected_invoice_id}")

    # 8. Находим строку данных по invoice_id
    try:
        row = find_row_by_invoice_id(rows, selected_invoice_id)
    except Exception as e:
        print(f"\nОшибка поиска строки: {e}")
        return

    # 9. Загружаем HTML-шаблон
    try:
        template_str = load_template(selected_template_file)
    except Exception as e:
        print(f"\nОшибка при чтении шаблона: {e}")
        return

    # 10. Генерируем HTML с подставленными данными
    try:
        html_result = render_html(template_str, row)
    except Exception as e:
        print(f"\nОшибка при генерации HTML: {e}")
        return

    # 11. Генерируем PDF
    output_pdf_path = OUTPUT_DIR / f"invoice_{selected_invoice_id}.pdf"
    print(f"\nГенерирую PDF: {output_pdf_path.name} ...")
    try:
        generate_pdf_from_html(html_result, output_pdf_path)
    except Exception as e:
        print(f"\nОшибка при генерации PDF: {e}")
        return

    print(f"PDF успешно создан: {output_pdf_path}")

    # 12. Открываем PDF
    print("Пробую автоматически открыть PDF...")
    open_pdf(output_pdf_path)
    print("Готово.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nОперация прервана пользователем.")

