#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для сравнения старой и новой логики обработки строк
"""

def old_logic():
    """Симулирует старую логику (объединение через пробел)"""
    print("🔴 СТАРАЯ ЛОГИКА (объединение через пробел):")
    
    # Симулируем строки из PDF
    lines = [
        "Первая строка текста",
        "Вторая строка текста", 
        "Третья строка с\nвнутренним переносом",
        "Четвертая строка",
        "",  # Пустая строка
        "Пятая строка"
    ]
    
    result = ""
    
    for i, line in enumerate(lines):
        cleaned_line = line.strip()
        print(f"  Строка {i+1}: '{line}'")
        
        if not cleaned_line:
            print(f"    -> Пропущена (пустая)")
            continue
        
        if result == "":
            result = cleaned_line
            print(f"    -> Первая строка: '{result}'")
        else:
            result += " " + cleaned_line
            print(f"    -> Добавлена через пробел: '{cleaned_line}'")
        
        print(f"    Текущий результат: '{result}'")
        print("-" * 30)
    
    print(f"\n🎯 Финальный результат:")
    print(f"'{result}'")
    print("=" * 50)

def new_logic():
    """Симулирует новую логику (сохранение переносов строк)"""
    print("🟢 НОВАЯ ЛОГИКА (сохранение переносов строк):")
    
    # Симулируем строки из PDF
    lines = [
        "Первая строка текста",
        "Вторая строка текста", 
        "Третья строка с\nвнутренним переносом",
        "Четвертая строка",
        "",  # Пустая строка
        "Пятая строка"
    ]
    
    result = ""
    
    for i, line in enumerate(lines):
        # Нормализуем переносы строк
        line_text = line.replace('\r\n', '\n').replace('\r', '\n')
        cleaned_line = line_text.strip()
        
        print(f"  Строка {i+1}: '{line}'")
        print(f"    Очищенная: '{cleaned_line}'")
        
        if not cleaned_line:
            print(f"    -> Пропущена (пустая)")
            continue
        
        if result == "":
            result = cleaned_line
            print(f"    -> Первая строка: '{result}'")
        else:
            # Проверяем, заканчивается ли предыдущий текст на перенос строки
            if result.endswith('\n'):
                result += cleaned_line
                print(f"    -> Добавлена без переноса: '{cleaned_line}'")
            else:
                result += "\n" + cleaned_line
                print(f"    -> Добавлена с переносом: '{cleaned_line}'")
        
        print(f"    Текущий результат: '{result}'")
        print("-" * 30)
    
    print(f"\n🎯 Финальный результат:")
    print(f"'{result}'")
    print("=" * 50)
    
    # Показываем переносы строк визуально
    print(f"\n📋 Результат с видимыми переносами строк:")
    for i, line in enumerate(result.split('\n')):
        print(f"  {i+1:2d}: '{line}'")

def main():
    """Сравнивает старую и новую логику"""
    print("🧪 Сравнение логики обработки строк")
    print("=" * 60)
    
    old_logic()
    print()
    new_logic()
    
    print("\n💡 ВЫВОД:")
    print("Старая логика объединяла все строки через пробел, теряя структуру.")
    print("Новая логика сохраняет переносы строк, делая текст более читабельным.")

if __name__ == "__main__":
    main() 