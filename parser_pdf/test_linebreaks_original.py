#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для проверки сохранения переносов строк в оригинальном парсере
"""

import os
from parser_pdf import parser_pdf

def test_original_parser_with_linebreaks():
    """Тестирует оригинальный парсер с сохранением переносов строк"""
    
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
    
    # Показываем результаты с переносами строк
    for section in sections:
        if section in document_data and document_data[section]:
            print(f"\n📋 Раздел: {section}")
            for subsection, content in document_data[section].items():
                print(f"  📝 {subsection}:")
                
                # Показываем содержимое с видимыми переносами строк
                if content:
                    lines = content.split('\n')
                    print(f"    Всего строк: {len(lines)}")
                    print(f"    Всего символов: {len(content)}")
                    print(f"    Содержимое:")
                    
                    for i, line in enumerate(lines, 1):
                        if line.strip():  # Показываем только непустые строки
                            print(f"      {i:2d}: {line}")
                        else:
                            print(f"      {i:2d}: [пустая строка]")
                else:
                    print(f"    [пустое содержимое]")
                
                print()

if __name__ == "__main__":
    print("🧪 Тестирование оригинального парсера с сохранением переносов строк...")
    test_original_parser_with_linebreaks() 