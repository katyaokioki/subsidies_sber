#!/usr/bin/env python3
"""
Пример использования parser_main с добавлением ссылок из словаря
"""

from parser_main import parser_main

def main():
    # Пример словаря ссылок
    links_dict = {
        "22-174-62687-2-0005": "https://example.com/subsidy1",
        "22-107-64160-1-0009": "https://example.com/subsidy2",
        "22-095-62412-1-0001": "https://example.com/subsidy3",
        # Добавьте больше ссылок по необходимости
    }
    
    print("Запуск парсера с добавлением ссылок...")
    print(f"Словарь содержит {len(links_dict)} ссылок")
    
    # Запускаем парсер с передачей словаря ссылок
    result = parser_main(
        a=None,  # параметр a (не используется в текущей реализации)
        append_mode=True,  # добавляем к существующим данным
        links_dict=links_dict  # передаем словарь ссылок
    )
    
    if result == 0:
        print("✅ Парсинг завершен успешно!")
    else:
        print("❌ Ошибка при парсинге")

if __name__ == "__main__":
    main() 