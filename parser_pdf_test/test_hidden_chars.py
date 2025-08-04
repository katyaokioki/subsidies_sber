#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для демонстрации работы со скрытыми символами
"""

def test_hidden_characters():
    """Демонстрирует работу со скрытыми символами"""
    
    print("🔍 ДЕМОНСТРАЦИЯ СКРЫТЫХ СИМВОЛОВ")
    print("=" * 50)
    
    # Тестовые строки
    line1 = "Первая строка"
    line2 = "Вторая строка"
    line3 = "Третья строка"
    
    print(f"Строка 1: '{line1}'")
    print(f"Строка 2: '{line2}'")
    print(f"Строка 3: '{line3}'")
    print()
    
    # 1. Простое сложение строк (БЕЗ переносов)
    print("1️⃣ ПРОСТОЕ СЛОЖЕНИЕ СТРОК (БЕЗ ПЕРЕННОСОВ):")
    result1 = line1 + line2 + line3
    print(f"Результат: '{result1}'")
    print(f"Длина: {len(result1)} символов")
    print(f"Содержит \\n: {'\\n' in result1}")
    print()
    
    # 2. Сложение с пробелами
    print("2️⃣ СЛОЖЕНИЕ С ПРОБЕЛАМИ:")
    result2 = line1 + " " + line2 + " " + line3
    print(f"Результат: '{result2}'")
    print(f"Длина: {len(result2)} символов")
    print(f"Содержит \\n: {'\\n' in result2}")
    print()
    
    # 3. Сложение с переносами строк
    print("3️⃣ СЛОЖЕНИЕ С ПЕРЕННОСАМИ СТРОК:")
    result3 = line1 + "\n" + line2 + "\n" + line3
    print(f"Результат: '{result3}'")
    print(f"Длина: {len(result3)} символов")
    print(f"Содержит \\n: {'\\n' in result3}")
    print(f"Количество \\n: {result3.count('\\n')}")
    print()
    
    # 4. Показываем скрытые символы
    print("4️⃣ ПОКАЗ СКРЫТЫХ СИМВОЛОВ:")
    print(f"Результат с \\n: {repr(result3)}")
    print()
    
    # 5. Разбиение по переносам строк
    print("5️⃣ РАЗБИЕНИЕ ПО ПЕРЕНОСАМ СТРОК:")
    lines = result3.split('\n')
    for i, line in enumerate(lines, 1):
        print(f"  Строка {i}: '{line}'")
    print()
    
    # 6. Демонстрация в PDF контексте
    print("6️⃣ ДЕМОНСТРАЦИЯ В PDF КОНТЕКСТЕ:")
    pdf_lines = [
        "Текст первой строки из PDF",
        "Текст второй строки из PDF", 
        "Текст третьей строки из PDF"
    ]
    
    print("Имитация обработки PDF строк:")
    result_pdf = ""
    
    for i, line in enumerate(pdf_lines, 1):
        print(f"  Обрабатываю строку {i}: '{line}'")
        
        if result_pdf == "":
            result_pdf = line
            print(f"    -> Первая строка: '{result_pdf}'")
        else:
            # БЕЗ переноса строки
            result_pdf += line
            print(f"    -> Добавлена БЕЗ переноса: '{line}'")
            print(f"    -> Результат: '{result_pdf}'")
        
        print()
    
    print("🎯 ИТОГОВЫЙ РЕЗУЛЬТАТ:")
    print(f"'{result_pdf}'")
    print(f"Длина: {len(result_pdf)} символов")
    print(f"Содержит \\n: {'\\n' in result_pdf}")
    print()
    
    # 7. Правильный способ с переносами
    print("7️⃣ ПРАВИЛЬНЫЙ СПОСОБ С ПЕРЕННОСАМИ:")
    result_correct = ""
    
    for i, line in enumerate(pdf_lines, 1):
        print(f"  Обрабатываю строку {i}: '{line}'")
        
        if result_correct == "":
            result_correct = line
            print(f"    -> Первая строка: '{result_correct}'")
        else:
            # С переносом строки
            result_correct += "\n" + line
            print(f"    -> Добавлена С переносом: '{line}'")
            print(f"    -> Результат: '{result_correct}'")
        
        print()
    
    print("🎯 ИТОГОВЫЙ РЕЗУЛЬТАТ (С ПЕРЕННОСАМИ):")
    print(f"'{result_correct}'")
    print(f"Длина: {len(result_correct)} символов")
    print(f"Содержит \\n: {'\\n' in result_correct}")
    print(f"Количество \\n: {result_correct.count('\\n')}")

if __name__ == "__main__":
    test_hidden_characters() 