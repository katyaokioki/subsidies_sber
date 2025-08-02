import fitz  # PyMuPDF
import pandas as pd
import re
# import psycopg2
# import csv
from loguru import logger

def parser_pdf(name_doc, ans):
    """
    Парсит PDF документ и извлекает структурированные данные
    
    Args:
        name_doc: путь к PDF файлу
        ans: список названий разделов для поиска
        
    Returns:
        dict: структурированные данные из документа или None при ошибке
    """
    try:
        doc = fitz.open(name_doc)
        header_pattern = re.compile(r'^\d+\.\s*(?!\d)(.+)')
        current_section = None
        current_subsection = None
        res = {}
        
        # Инициализируем структуру результата
        for section in ans:
            res[section] = {}
        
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
                    
                    if font == 'TimesNewRomanPS-BoldMT':
                        isbold = True
                
                # Проверяем, является ли это заголовком раздела
                if current_subsection == "Требования к участникам отбора" and len(line_text) == 0:
                    res[current_section][current_subsection] += "\n"
                    continue
                if line_text.strip() in ans and isbold:
                    current_section = line_text.strip()
                    current_subsection = None
                    logger.debug(f"Найден раздел: {current_section}")
                    
                
                                   
                
                # Проверяем, является ли это подразделом (начинается с цифры)
                elif header_pattern.match(line_text) and isbold and current_section:
                    cleaned_text = re.sub(r'^\d+\.\s*', '', line_text.strip())
                    current_subsection = cleaned_text
                    res[current_section][current_subsection] = ""
                    logger.debug(f"Найден подраздел: {current_subsection}")
                
                # Обычный текст (не жирный)
                elif not isbold and current_section and current_subsection:
                    if res[current_section][current_subsection] == "":
                        res[current_section][current_subsection] = line_text.strip()
                    else:
                        res[current_section][current_subsection] += " " + line_text.strip()
        
        doc.close()
        
        # Проверяем, что нашли хотя бы один раздел
        found_sections = [section for section in ans if section in res and res[section]]
        if not found_sections:
            logger.warning(f'Не найдено ни одного раздела в файле {name_doc}')
            return None
        
        return res
        
    except Exception as e:
        logger.error(f"Ошибка при парсинге файла {name_doc}: {e}")
        return None

def parse_year_and_sum(text):
    """
    Парсит год и сумму из текста
    
    Args:
        text: текст для парсинга
        
    Returns:
        dict: словарь с годом и суммой
    """
    # Приводим все пробельные символы к обычному пробелу
    text = re.sub(r'\s+', ' ', text)
    # Ищем пары: год (4 цифры) и сумма (числа с пробелами и запятой)
    pattern = r'(\d{4})\s+([\d\s]+,\d{2})'
    matches = re.findall(pattern, text)
    result = {}
    for year, summ in matches:
        result[int(year)] = summ.strip()
    return result


