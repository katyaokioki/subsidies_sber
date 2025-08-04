import fitz  # PyMuPDF
import pandas as pd
import re
import os
from loguru import logger

def parser_pdf_flexible(name_doc, sections):
    """
    Улучшенный парсер PDF с более гибким поиском разделов
    
    Args:
        name_doc: путь к PDF файлу
        sections: список названий разделов для поиска
        
    Returns:
        dict: структурированные данные из документа
    """
    try:
        doc = fitz.open(name_doc)
        header_pattern = re.compile(r'^\d+\.\s*(?!\d)(.+)')
        current_section = None
        current_subsection = None
        result = {}
        
        # Инициализируем структуру результата
        for section in sections:
            result[section] = {}
        
        # Создаем гибкие варианты названий разделов
        flexible_sections = {}
        for section in sections:
            flexible_sections[section] = [
                section,
                section.lower(),
                section.upper(),
                section.strip(),
                section.replace(' ', ''),
                section.replace(' ', '  '),  # двойные пробелы
            ]
        
        for page_num, page in enumerate(doc, start=1):
            blocks = page.get_text("dict")["blocks"]
            all_lines = []
            
            for block in blocks:
                if "lines" not in block:
                    continue
                all_lines.extend(block["lines"])
            
            # Исключаем последние строки страницы (последние 2 строки)
            lines_to_process = all_lines[:-2] if len(all_lines) > 2 else []
            
            for line in lines_to_process:
                line_text = ""
                isbold = False
                
                # Собираем весь текст строки и проверяем жирность
                for span in line["spans"]:
                    font = span["font"]
                    text = span["text"]
                    line_text += text
                    
                    # Расширенная проверка жирных шрифтов
                    if font in ['TimesNewRomanPS-BoldMT', 'Arial-BoldMT', 'Helvetica-Bold']:
                        isbold = True
                
                # Нормализуем текст для сравнения
                normalized_line = line_text.strip()
                
                # Гибкий поиск разделов
                found_section = None
                for section, variants in flexible_sections.items():
                    for variant in variants:
                        if normalized_line == variant and isbold:
                            found_section = section
                            break
                    if found_section:
                        break
                
                # Проверяем, является ли это заголовком раздела
                if found_section:
                    current_section = found_section
                    current_subsection = None
                    logger.debug(f"Найден раздел: {current_section}")
                
                # Проверяем, является ли это подразделом (начинается с цифры)
                elif header_pattern.match(normalized_line) and isbold and current_section:
                    cleaned_text = re.sub(r'^\d+\.\s*', '', normalized_line)
                    current_subsection = cleaned_text
                    result[current_section][current_subsection] = ""
                    logger.debug(f"Найден подраздел: {current_subsection}")
                
                # Обычный текст (не жирный)
                elif not isbold and current_section and current_subsection:
                    if result[current_section][current_subsection] == "":
                        result[current_section][current_subsection] = normalized_line
                    else:
                        result[current_section][current_subsection] += " " + normalized_line
        
        doc.close()
        
        # Проверяем, что нашли хотя бы один раздел
        found_sections = [section for section in sections if section in result and result[section]]
        if not found_sections:
            logger.warning(f'Не найдено ни одного раздела в файле {name_doc}')
            return None
        
        return result
        
    except Exception as e:
        logger.error(f"Ошибка при парсинге файла {name_doc}: {e}")
        return None

def analyze_pdf_content(name_doc):
    """
    Анализирует содержимое PDF для понимания структуры
    
    Args:
        name_doc: путь к PDF файлу
        
    Returns:
        dict: информация о структуре документа
    """
    try:
        doc = fitz.open(name_doc)
        analysis = {
            'total_pages': len(doc),
            'bold_texts': [],
            'numbered_items': [],
            'potential_sections': []
        }
        
        for page_num, page in enumerate(doc, start=1):
            blocks = page.get_text("dict")["blocks"]
            all_lines = []
            
            for block in blocks:
                if "lines" not in block:
                    continue
                all_lines.extend(block["lines"])
            
            lines_to_process = all_lines[:-2] if len(all_lines) > 2 else []
            
            for line in lines_to_process:
                line_text = ""
                isbold = False
                font_name = ""
                
                for span in line["spans"]:
                    font = span["font"]
                    text = span["text"]
                    line_text += text
                    font_name = font
                    
                    if font in ['TimesNewRomanPS-BoldMT', 'Arial-BoldMT', 'Helvetica-Bold']:
                        isbold = True
                
                normalized_line = line_text.strip()
                
                if isbold and normalized_line:
                    analysis['bold_texts'].append({
                        'text': normalized_line,
                        'font': font_name,
                        'page': page_num
                    })
                
                # Ищем пронумерованные элементы
                if re.match(r'^\d+\.', normalized_line):
                    analysis['numbered_items'].append({
                        'text': normalized_line,
                        'page': page_num
                    })
                
                # Ищем потенциальные разделы (длинные заголовки)
                if isbold and len(normalized_line) > 10 and len(normalized_line) < 100:
                    analysis['potential_sections'].append({
                        'text': normalized_line,
                        'font': font_name,
                        'page': page_num
                    })
        
        doc.close()
        return analysis
        
    except Exception as e:
        logger.error(f"Ошибка при анализе файла {name_doc}: {e}")
        return None

def suggest_sections(name_doc):
    """
    Предлагает возможные названия разделов на основе анализа PDF
    
    Args:
        name_doc: путь к PDF файлу
        
    Returns:
        list: список предложенных названий разделов
    """
    analysis = analyze_pdf_content(name_doc)
    if not analysis:
        return []
    
    # Извлекаем потенциальные разделы
    potential_sections = []
    for item in analysis['potential_sections']:
        text = item['text']
        # Исключаем слишком короткие и слишком длинные тексты
        if 10 <= len(text) <= 80:
            potential_sections.append(text)
    
    # Удаляем дубликаты и сортируем по частоте
    from collections import Counter
    section_counts = Counter(potential_sections)
    
    # Возвращаем топ-10 наиболее частых
    return [section for section, count in section_counts.most_common(10)]

def main():
    """Основная функция для тестирования улучшенного парсера"""
    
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
        logger.error(f"Директория {directory} не существует")
        return 1
    
    # Получаем список PDF файлов
    pdf_files = [f for f in sorted(os.listdir(directory)) 
                 if f.lower().endswith('.pdf') or not '.' in f]
    
    if not pdf_files:
        logger.error(f"В директории {directory} не найдено PDF файлов")
        return 1
    
    logger.info(f"Найдено {len(pdf_files)} файлов для обработки")
    
    # Тестируем первый файл
    test_file = pdf_files[0]
    file_path = os.path.join(directory, test_file)
    
    logger.info(f"Анализирую файл: {test_file}")
    
    # Предлагаем возможные разделы
    suggested_sections = suggest_sections(file_path)
    logger.info(f"Предложенные разделы: {suggested_sections}")
    
    # Тестируем парсер с оригинальными разделами
    document_data = parser_pdf_flexible(file_path, sections)
    
    if document_data:
        logger.info("✅ Файл успешно обработан с оригинальными разделами")
        
        # Показываем статистику
        for section in sections:
            if section in document_data:
                subsections = document_data[section]
                logger.info(f"Раздел '{section}': {len(subsections)} подразделов")
                
                for subsection, content in subsections.items():
                    status = "✅" if content and content.strip() else "❌"
                    logger.info(f"  {status} {subsection}: {len(content)} символов")
            else:
                logger.warning(f"Раздел '{section}' не найден")
        
        # Тестируем с предложенными разделами
        if suggested_sections:
            logger.info("Тестируем с предложенными разделами...")
            document_data_suggested = parser_pdf_flexible(file_path, suggested_sections)
            
            if document_data_suggested:
                logger.info("✅ Файл успешно обработан с предложенными разделами")
                
                for section in suggested_sections:
                    if section in document_data_suggested:
                        subsections = document_data_suggested[section]
                        logger.info(f"Раздел '{section}': {len(subsections)} подразделов")
    
    return 0

if __name__ == "__main__":
    main() 