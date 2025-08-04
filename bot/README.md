# Telegram Bot для субсидий

## Структура проекта

```
mvp/
├── bot/                    # Компонент бота
│   ├── bot.py             # Основной файл бота
│   ├── func.py            # Функции для форматирования
│   ├── paths.py           # Настройки путей
│   └── __init__.py        # Делает папку пакетом
├── good_subsidies.py      # Функции из другого компонента
└── parsed_subsidies_data.xlsx  # Данные субсидий
```

## Способы запуска бота

### Способ 1: Запуск из папки bot
```bash
cd bot
python bot.py
```

### Способ 2: Запуск из корня проекта
```bash
python bot/bot.py
```

### Способ 3: Использование run_bot.py
```bash
cd bot
python run_bot.py
```

## Импорт модулей из других компонентов

### Из bot.py можно импортировать:
```python
# Функции из good_subsidies.py
from good_subsidies import split_text_on_capital_non_proper

# Функции из parser_pdf
from parser_pdf.parser_main import parser_main
```

### Настройка путей
Файл `paths.py` автоматически настраивает пути для импорта модулей из родительской директории.

## Примеры использования

### Импорт функции из good_subsidies.py
```python
from paths import setup_paths
setup_paths()

from good_subsidies import split_text_on_capital_non_proper
```

### Доступ к файлам данных
```python
from paths import get_data_file_path

excel_file = get_data_file_path('parsed_subsidies_data.xlsx')
df = pd.read_excel(excel_file)
```

## Примечания

- Файл `__init__.py` делает папку `bot` пакетом Python
- Файл `paths.py` настраивает пути для импорта из родительской директории
- Все пути к файлам данных автоматически разрешаются относительно корня проекта 