#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для проверки новой версии парсера с сохранением переносов строк
"""

import os
from improved_parser_with_linebreaks import parser_pdf

def test_new_parser():
    """Тестирует новую версию парсера"""
    
    # Определяем разделы для поиска
    sections = [
        'Основная информация', 
        'Распределение средств', 
        'Порядок проведения', 
        'Критерии рассмотрения и оценки заявок', 
        'дополнительная информация'
    ]
    
    # Путь к директории с PDF файлами
    directory = "../download/subsidies"
    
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
    
    # Тестируем первые 2 файла
    test_files = pdf_files[:2]
    
    for file_name in test_files:
        file_path = os.path.join(directory, file_name)
        print(f"\n🔍 Тестирую файл: {file_name}")
        
        # Парсим документ
        document_data = parser_pdf(file_path, sections)
        
        if document_data is None:
            print(f"❌ Не удалось обработать файл {file_name}")
            continue
        
        print(f"✅ Файл успешно обработан")
        
        # Показываем результаты
        for section in sections:
            if section in document_data and document_data[section]:
                print(f"\n📋 Раздел: {section}")
                for subsection, content in document_data[section].items():
                    print(f"  📝 {subsection}:")
                    
                    # Показываем первые 200 символов с переносами строк
                    preview = content[:200]
                    if len(content) > 200:
                        preview += "..."
                    
                    # Заменяем \n на видимые переносы строк
                    preview_lines = preview.split('\n')
                    for i, line in enumerate(preview_lines):
                        print(f"    {i+1:2d}: {line}")
                    
                    if len(content) > 200:
                        print(f"    ... (еще {len(content) - 200} символов)")
                    
                    print(f"    Всего символов: {len(content)}")
                    print(f"    Количество строк: {len(content.split('\\n'))}")
                    print()

if __name__ == "__main__":
    print("🧪 Тестирование новой версии парсера с сохранением переносов строк...")
    test_new_parser() 