#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для диагностики пропущенных ячеек в парсере
"""

import os
from parser_pdf import parser_pdf
import pandas as pd

def debug_missing_cells():
    """Диагностирует пропущенные ячейки"""
    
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
    
    print(f"📁 Найдено {len(pdf_files)} файлов для анализа")
    
    # Анализируем первые 2 файла
    for i, file_name in enumerate(pdf_files[:2]):
        file_path = os.path.join(directory, file_name)
        print(f"\n🔍 Анализирую файл {i+1}: {file_name}")
        
        # Парсим документ
        document_data = parser_pdf(file_path, sections)
        
        if document_data is None:
            print(f"❌ Не удалось обработать файл {file_name}")
            continue
        
        print(f"✅ Файл успешно обработан")
        
        # Анализируем найденные разделы
        found_sections = []
        total_subsections = 0
        filled_subsections = 0
        
        for section in sections:
            if section in document_data and document_data[section]:
                found_sections.append(section)
                subsections = document_data[section]
                total_subsections += len(subsections)
                
                # Подсчитываем заполненные подразделы
                for subsection, content in subsections.items():
                    if content and content.strip():
                        filled_subsections += 1
                    else:
                        print(f"  ⚠️  Пустой подраздел: '{subsection}' в разделе '{section}'")
        
        print(f"📊 Статистика для файла {file_name}:")
        print(f"  Найдено разделов: {len(found_sections)} из {len(sections)}")
        print(f"  Всего подразделов: {total_subsections}")
        print(f"  Заполненных подразделов: {filled_subsections}")
        print(f"  Пустых подразделов: {total_subsections - filled_subsections}")
        
        if found_sections:
            print(f"  Найденные разделы: {found_sections}")
        
        # Показываем детальную информацию по каждому разделу
        for section in sections:
            if section in document_data:
                print(f"\n📋 Раздел: {section}")
                subsections = document_data[section]
                
                if not subsections:
                    print(f"  ❌ Раздел пустой")
                    continue
                
                for subsection, content in subsections.items():
                    status = "✅" if content and content.strip() else "❌"
                    length = len(content) if content else 0
                    print(f"  {status} {subsection}: {length} символов")
                    
                    if content and len(content) < 10:
                        print(f"    Содержимое: '{content}'")
            else:
                print(f"\n📋 Раздел: {section} - НЕ НАЙДЕН")
        
        print("-" * 60)

def analyze_pdf_structure():
    """Анализирует структуру PDF файлов для понимания проблем"""
    
    print("\n🔍 АНАЛИЗ СТРУКТУРЫ PDF ФАЙЛОВ")
    print("=" * 60)
    
    directory = "subsidies"
    pdf_files = [f for f in sorted(os.listdir(directory)) 
                 if f.lower().endswith('.pdf') or not '.' in f]
    
    if not pdf_files:
        return
    
    # Анализируем первый файл детально
    file_path = os.path.join(directory, pdf_files[0])
    print(f"📄 Анализирую структуру файла: {pdf_files[0]}")
    
    import fitz
    
    try:
        doc = fitz.open(file_path)
        
        for page_num, page in enumerate(doc, start=1):
            print(f"\n📄 Страница {page_num}:")
            
            blocks = page.get_text("dict")["blocks"]
            all_lines = []
            
            for block in blocks:
                if "lines" not in block:
                    continue
                all_lines.extend(block["lines"])
            
            # Исключаем последние строки страницы
            lines_to_process = all_lines[:-2] if len(all_lines) > 2 else []
            
            print(f"  Всего строк на странице: {len(all_lines)}")
            print(f"  Обрабатываемых строк: {len(lines_to_process)}")
            
            # Анализируем первые 10 строк
            for i, line in enumerate(lines_to_process[:10]):
                line_text = ""
                isbold = False
                
                for span in line["spans"]:
                    font = span["font"]
                    text = span["text"]
                    line_text += text
                    
                    if font == 'TimesNewRomanPS-BoldMT':
                        isbold = True
                
                bold_mark = "🔴" if isbold else "⚪"
                print(f"  {i+1:2d}. {bold_mark} '{line_text.strip()}'")
        
        doc.close()
        
    except Exception as e:
        print(f"❌ Ошибка при анализе PDF: {e}")

def check_section_names():
    """Проверяет, правильно ли определены названия разделов"""
    
    print("\n🔍 ПРОВЕРКА НАЗВАНИЙ РАЗДЕЛОВ")
    print("=" * 60)
    
    # Стандартные названия разделов
    standard_sections = [
        'Основная информация', 
        'Распределение средств', 
        'Порядок проведения', 
        'Критерии рассмотрения и оценки заявок', 
        'дополнительная информация'
    ]
    
    print("📋 Стандартные названия разделов:")
    for i, section in enumerate(standard_sections, 1):
        print(f"  {i}. '{section}'")
    
    print("\n💡 Возможные проблемы:")
    print("  1. Разделы могут называться по-другому в PDF")
    print("  2. Регистр букв может отличаться")
    print("  3. Могут быть лишние пробелы")
    print("  4. Разделы могут отсутствовать в документе")
    print("  5. Шрифт может быть не TimesNewRomanPS-BoldMT")

if __name__ == "__main__":
    print("🔍 ДИАГНОСТИКА ПРОПУЩЕННЫХ ЯЧЕЕК")
    print("=" * 60)
    
    debug_missing_cells()
    analyze_pdf_structure()
    check_section_names()
    
    print("\n💡 ВОЗМОЖНЫЕ ПРИЧИНЫ ПРОПУЩЕННЫХ ЯЧЕЕК:")
    print("1. Разделы не найдены в PDF (неправильные названия)")
    print("2. Подразделы не распознаны (неправильный формат)")
    print("3. Шрифт не TimesNewRomanPS-BoldMT")
    print("4. Пустые разделы в PDF")
    print("5. Проблемы с кодировкой текста")
    print("6. Неправильная структура PDF") 