#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для проверки логики обработки переносов строк
"""

def test_line_break_logic():
    """Тестирует логику обработки переносов строк"""
    
    # Симулируем данные из PDF
    test_lines = [
        "Первая строка текста",
        "Вторая строка текста", 
        "Третья строка с\nвнутренним переносом",
        "Четвертая строка",
        "",  # Пустая строка
        "Пятая строка"
    ]
    
    print("🧪 Тестирование логики обработки переносов строк...")
    print("=" * 50)
    
    # Симулируем логику парсера
    result = ""
    
    for i, line in enumerate(test_lines):
        # Нормализуем переносы строк
        line_text = line.replace('\r\n', '\n').replace('\r', '\n')
        
        # Очищаем строку от лишних пробелов
        cleaned_line = line_text.strip()
        
        print(f"Строка {i+1}: '{line}'")
        print(f"  Очищенная: '{cleaned_line}'")
        
        # Пропускаем пустые строки
        if not cleaned_line:
            print("  -> Пропущена (пустая)")
            continue
        
        if result == "":
            result = cleaned_line
            print(f"  -> Первая строка: '{result}'")
        else:
            # Проверяем, заканчивается ли предыдущий текст на перенос строки
            if result.endswith('\n'):
                # Если уже есть перенос строки, не добавляем еще один
                result += cleaned_line
                print(f"  -> Добавлена без переноса: '{cleaned_line}'")
            else:
                # Добавляем перенос строки перед новой строкой
                result += "\n" + cleaned_line
                print(f"  -> Добавлена с переносом: '{cleaned_line}'")
        
        print(f"  Текущий результат: '{result}'")
        print("-" * 30)
    
    print("\n🎯 Финальный результат:")
    print("=" * 50)
    print(result)
    print("=" * 50)
    
    # Показываем переносы строк визуально
    print("\n📋 Результат с видимыми переносами строк:")
    print("=" * 50)
    for i, line in enumerate(result.split('\n')):
        print(f"{i+1:2d}: '{line}'")

if __name__ == "__main__":
    test_line_break_logic() 