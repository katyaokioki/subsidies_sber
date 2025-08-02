#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для проверки добавления переносов строк
"""

def test_line_break_addition():
    """Тестирует добавление переносов строк"""
    
    print("🧪 ТЕСТИРОВАНИЕ ДОБАВЛЕНИЯ ПЕРЕНОСОВ СТРОК")
    print("=" * 60)
    
    # Симулируем логику из парсера
    lines = [
        "Первая строка текста из PDF",
        "Вторая строка текста из PDF", 
        "Третья строка текста из PDF",
        "",  # Пустая строка
        "Четвертая строка текста"
    ]
    
    print("📋 Исходные строки:")
    for i, line in enumerate(lines, 1):
        print(f"  {i}: '{line}'")
    print()
    
    # Тестируем логику парсера
    result = ""
    
    for i, line in enumerate(lines, 1):
        # Нормализуем переносы строк
        line_text = line.replace('\r\n', '\n').replace('\r', '\n')
        cleaned_line = line_text.strip()
        
        print(f"🔍 Обработка строки {i}:")
        print(f"  Исходная: '{line}'")
        print(f"  Очищенная: '{cleaned_line}'")
        
        # Пропускаем пустые строки
        if not cleaned_line:
            print(f"  -> Пропущена (пустая)")
            print()
            continue
        
        if result == "":
            result = cleaned_line
            print(f"  -> Первая строка: '{result}'")
        else:
            # Проверяем, заканчивается ли предыдущий текст на перенос строки
            if result.endswith('\n'):
                result += cleaned_line
                print(f"  -> Добавлена без переноса: '{cleaned_line}'")
            else:
                result += "\n" + cleaned_line
                print(f"  -> Добавлена с переносом: '{cleaned_line}'")
        
        print(f"  Текущий результат: '{result}'")
        print(f"  Длина: {len(result)} символов")
        print(f"  Содержит \\n: {'\\n' in result}")
        print(f"  Количество \\n: {result.count('\\n')}")
        print("-" * 40)
    
    print("\n🎯 ФИНАЛЬНЫЙ РЕЗУЛЬТАТ:")
    print(f"'{result}'")
    print()
    
    # Показываем скрытые символы
    print("🔍 СКРЫТЫЕ СИМВОЛЫ:")
    print(f"repr(): {repr(result)}")
    print()
    
    # Разбиваем по переносам строк
    print("📋 РАЗБИЕНИЕ ПО ПЕРЕНОСАМ СТРОК:")
    lines_result = result.split('\n')
    for i, line in enumerate(lines_result, 1):
        print(f"  {i}: '{line}'")
    print()
    
    # Проверяем, что переносы действительно есть
    if '\n' in result:
        print("✅ ПЕРЕНОСЫ СТРОК УСПЕШНО ДОБАВЛЕНЫ!")
        print(f"   Найдено {result.count('\\n')} переносов строк")
    else:
        print("❌ ПЕРЕНОСЫ СТРОК НЕ ДОБАВЛЕНЫ!")
    
    print(f"   Общая длина текста: {len(result)} символов")

if __name__ == "__main__":
    test_line_break_addition() 