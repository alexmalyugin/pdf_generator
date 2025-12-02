=== PDF Invoice Generator ===

Описание:
---------
Инструмент для генерации PDF-счетов из данных CSV/JSON с использованием HTML-шаблонов.
Программа использует WeasyPrint для преобразования HTML в PDF.

Структура проекта:
------------------
invoices_pdf_tools/
├── main.py              - Главный скрипт
├── requirements.txt     - Список зависимостей Python
├── README.txt          - Этот файл
├── data/               - Директория с файлами данных (CSV/JSON)
├── templates/          - Директория с HTML-шаблонами
├── fonts/              - Директория со шрифтами (опционально)
└── output/             - Директория для сгенерированных PDF-файлов

Установка:
----------
1. Убедитесь, что у вас установлен Python 3.7 или выше.

2. Создайте виртуальное окружение (рекомендуется):
   python -m venv venv

3. Активируйте виртуальное окружение:
   - Windows: venv\Scripts\activate
   - Linux/Mac: source venv/bin/activate

4. Установите зависимости:
   pip install -r requirements.txt

Использование:
--------------
1. Подготовьте файлы данных:
   - Разместите CSV или JSON файлы в директории data/
   - Файлы должны содержать поле 'invoice_id'
   - Пример CSV: invoice_id,date,customer_name,total,currency,...

2. Подготовьте HTML-шаблоны:
   - Разместите HTML-шаблоны в директории templates/
   - Используйте плейсхолдеры вида {invoice_id}, {customer_name}, и т.д.
   - Пример: <h1>Счёт #{invoice_id}</h1>

3. Запустите программу:
   python main.py

4. Следуйте инструкциям:
   - Выберите файл данных из списка
   - Выберите HTML-шаблон
   - Выберите invoice_id
   - PDF будет создан в директории output/ и автоматически откроется

Пример формата данных CSV:
--------------------------
invoice_id,date,due_date,customer_name,customer_email,item_description,quantity,total,currency,notes
1001,1/15/2025,2/14/2025,Ирина Коваль,irina@example.com,Консультационные услуги,5,1200,RUB,Оплата в течение 30 дней

Пример формата данных JSON:
---------------------------
[
  {
    "invoice_id": "1001",
    "date": "1/15/2025",
    "customer_name": "Ирина Коваль",
    "total": "1200",
    "currency": "RUB"
  }
]

Или:

{
  "orders": [
    {
      "invoice_id": "1001",
      "date": "1/15/2025",
      "customer_name": "Ирина Коваль",
      "total": "1200",
      "currency": "RUB"
    }
  ]
}

Требования:
-----------
- Python 3.7+
- WeasyPrint (устанавливается через requirements.txt)

Зависимости WeasyPrint:
-----------------------
WeasyPrint требует установки системных библиотек. Для Windows обычно всё работает
из коробки. Для Linux может потребоваться установка дополнительных пакетов:
- libpango
- libcairo
- libgdk-pixbuf

Для Ubuntu/Debian:
  sudo apt-get install python3-dev python3-pip python3-cffi libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info

Для macOS (с Homebrew):
  brew install cairo pango gdk-pixbuf libffi

Примечания:
-----------
- Шрифты можно добавить в директорию fonts/ и использовать в CSS через @font-face
- PDF-файлы сохраняются в директории output/ с именем invoice_{invoice_id}.pdf
- Программа автоматически открывает созданный PDF после генерации (если возможно)

Автор:
------
Создано для генерации PDF-счетов из структурированных данных.

