#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для проверки исправленного парсера
"""

import os
from parser_pdf import parser_pdf

def test_fixed_parser():
    """Тестирует исправленный парсер"""
    
    # Определяем разделы для поиска
    sections = [
        'Основная информация', 
        'Распределение средств', 
        'Порядок проведения', 
        'Критерии рассмотрения и оценки заявок', 
        'дополнительная информация'
    ]
    
    # Путь к директории с PDF файлами
    directory = "subsidies"
    
    if not os.path.exists(directory):
        print(f"❌ Директория {directory} не существует")
        return
    
    # Получаем список PDF файлов
    pdf_files = [f for f in sorted(os.listdir(directory)) 
                 if f.lower().endswith('.pdf') or not '.' in f]
    
    if not pdf_files:
        print(f"❌ В директории {directory} не найдено PDF файлов")
        return
    
    print(f"📁 Найдено {len(pdf_files)} файлов для тестирования")
    
    # Тестируем первый файл
    test_file = pdf_files[0]
    file_path = os.path.join(directory, test_file)
    print(f"\n🔍 Тестирую файл: {test_file}")
    
    # Парсим документ
    document_data = parser_pdf(file_path, sections)
    
    if document_data is None:
        print(f"❌ Не удалось обработать файл {test_file}")
        return
    
    print(f"✅ Файл успешно обработан")
    
    # Показываем результаты
    for section in sections:
        if section in document_data and document_data[section]:
            print(f"\n📋 Раздел: {section}")
            for subsection, content in document_data[section].items():
                print(f"  📝 {subsection}:")
                
                if content:
                    # Показываем статистику
                    lines = content.split('\n')
                    print(f"    Всего строк: {len(lines)}")
                    print(f"    Всего символов: {len(content)}")
                    print(f"    Содержит переносы строк: {'\\n' in content}")
                    print(f"    Количество переносов: {content.count('\\n')}")
                    
                    # Показываем первые несколько строк
                    print(f"    Первые строки:")
                    for i, line in enumerate(lines[:5], 1):
                        if line.strip():
                            print(f"      {i}: {line[:100]}{'...' if len(line) > 100 else ''}")
                        else:
                            print(f"      {i}: [пустая строка]")
                    
                    if len(lines) > 5:
                        print(f"      ... и еще {len(lines) - 5} строк")
                else:
                    print(f"    [пустое содержимое]")
                
                print()

def test_simple_case():
    """Тестирует простой случай для проверки логики"""
    
    print("\n🧪 ТЕСТИРОВАНИЕ ПРОСТОГО СЛУЧАЯ")
    print("=" * 50)
    
    # Симулируем данные из PDF
    test_lines = [
        "Основная информация",  # Заголовок раздела (жирный)
        "1. Первый подраздел",  # Подраздел (жирный)
        "Текст первой строки",  # Обычный текст
        "Текст второй строки",  # Обычный текст
        "Текст третьей строки", # Обычный текст
        "2. Второй подраздел",  # Подраздел (жирный)
        "Текст четвертой строки", # Обычный текст
        "Текст пятой строки"    # Обычный текст
    ]
    
    # Симулируем логику парсера
    sections = ['Основная информация']
    current_section = None
    current_subsection = None
    result = {}
    
    # Инициализируем структуру
    for section in sections:
        result[section] = {}
    
    for line in test_lines:
        # Симулируем определение жирности
        isbold = line.startswith('Основная информация') or line.startswith('1.') or line.startswith('2.')
        
        if line.strip() in sections and isbold:
            current_section = line.strip()
            current_subsection = None
            print(f"✅ Найден раздел: {current_section}")
        
        elif line.startswith(('1.', '2.')) and isbold and current_section:
            cleaned_text = line.split('.', 1)[1].strip()
            current_subsection = cleaned_text
            result[current_section][current_subsection] = ""
            print(f"✅ Найден подраздел: {current_subsection}")
        
        elif not isbold and current_section and current_subsection:
            cleaned_line = line.strip()
            
            if not cleaned_line:
                continue
            
            if result[current_section][current_subsection] == "":
                result[current_section][current_subsection] = cleaned_line
                print(f"📝 Первая строка: '{cleaned_line}'")
            else:
                current_text = result[current_section][current_subsection]
                if current_text.endswith('\n'):
                    result[current_section][current_subsection] += cleaned_line
                    print(f"📝 Добавлена без переноса: '{cleaned_line}'")
                else:
                    result[current_section][current_subsection] += "\n" + cleaned_line
                    print(f"📝 Добавлена с переносом: '{cleaned_line}'")
    
    # Показываем результат
    print(f"\n🎯 РЕЗУЛЬТАТ:")
    for section, subsections in result.items():
        print(f"Раздел: {section}")
        for subsection, content in subsections.items():
            print(f"  {subsection}:")
            print(f"    '{content}'")
            print(f"    Строк: {len(content.split('\\n'))}")
            print(f"    Переносы: {content.count('\\n')}")

if __name__ == "__main__":
    print("🧪 Тестирование исправленного парсера...")
    test_simple_case()
    test_fixed_parser() 