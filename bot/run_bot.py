#!/usr/bin/env python3
"""
Скрипт для запуска бота с правильными путями импорта
"""

import os
import sys

# Добавляем родительскую директорию в путь для импорта
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

# Теперь можно импортировать модули из родительской директории
from good_subsidies import split_text_on_capital_non_proper

# Импортируем и запускаем бота
from bot.bot import main

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 