import fitz  # PyMuPDF
import pandas as pd
import re
import os
from loguru import logger

def parser_pdf(name_doc, sections):
    """
    Парсит PDF документ и извлекает структурированные данные
    Сохраняет переносы строк в тексте
    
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
        
        for page_num, page in enumerate(doc, start=1):
            blocks = page.get_text("dict")["blocks"]
            all_lines = []
            
            for block in blocks:
                if "lines" not in block:
                    continue
                all_lines.extend(block["lines"])
            
            # Исключаем последние строки страницы (последние 2 строки)
            lines_to_process = all_lines[:-1] if len(all_lines) > 2 else []
            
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
                
                # Нормализуем переносы строк в тексте (заменяем \r\n на \n)
                line_text = line_text.replace('\r\n', '\n').replace('\r', '\n')
                
                # Проверяем, является ли это заголовком раздела
                if line_text.strip() in sections and isbold:
                    current_section = line_text.strip()
                    current_subsection = None
                    logger.debug(f"Найден раздел: {current_section}")
                
                # Проверяем, является ли это подразделом (начинается с цифры)
                elif header_pattern.match(line_text) and isbold and current_section:
                    cleaned_text = re.sub(r'^\d+\.\s*', '', line_text.strip())
                    current_subsection = cleaned_text
                    result[current_section][current_subsection] = ""
                    logger.debug(f"Найден подраздел: {current_subsection}")
                
                # Обычный текст (не жирный)
                elif not isbold and current_section and current_subsection:
                    # Очищаем строку от лишних пробелов, но сохраняем переносы строк
                    cleaned_line = line_text.strip()
                    
                    # Пропускаем пустые строки
                    if not cleaned_line:
                        continue
                    
                    if result[current_section][current_subsection] == "":
                        result[current_section][current_subsection] = cleaned_line
                    else:
                        # Проверяем, заканчивается ли предыдущий текст на перенос строки
                        current_text = result[current_section][current_subsection]
                        if current_text.endswith('\n'):
                            # Если уже есть перенос строки, не добавляем еще один
                            result[current_section][current_subsection] += cleaned_line
                        else:
                            # Добавляем перенос строки перед новой строкой
                            result[current_section][current_subsection] += "\n" + cleaned_line
        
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

def flatten_document_data(document_data, sections):
    """
    Преобразует структурированные данные документа в плоский словарь
    Использует только названия подразделов как названия полей
    
    Args:
        document_data: структурированные данные документа
        sections: список разделов
        
    Returns:
        dict: плоский словарь с данными
    """
    flat_data = {}
    
    # Собираем все уникальные названия подразделов
    all_subsection_names = set()
    
    for section in sections:
        if section in document_data:
            section_data = document_data[section]
            for subsection in section_data.keys():
                all_subsection_names.add(subsection)
    
    # Инициализируем все поля пустыми значениями
    for subsection_name in all_subsection_names:
        flat_data[subsection_name] = ""
    
    # Заполняем данные из документа
    for section in sections:
        if section in document_data:
            section_data = document_data[section]
            for subsection, content in section_data.items():
                flat_data[subsection] = content
    
    return flat_data

def process_pdf_directory(directory_path, sections, output_file="parsed_data.xlsx", append_mode=False):
    """
    Обрабатывает все PDF файлы в директории и создает Excel файл
    
    Args:
        directory_path: путь к директории с PDF файлами
        sections: список разделов для поиска
        output_file: имя выходного Excel файла
        append_mode: если True, добавляет данные к существующему файлу
        
    Returns:
        bool: True если обработка прошла успешно, False иначе
    """
    if not os.path.exists(directory_path):
        logger.error(f"Директория {directory_path} не существует")
        return False
    
    # Получаем список PDF файлов
    pdf_files = [f for f in sorted(os.listdir(directory_path)) 
                 if f.lower().endswith('.pdf') or not '.' in f]  # Некоторые файлы могут быть без расширения
    
    if not pdf_files:
        logger.error(f"В директории {directory_path} не найдено PDF файлов")
        return False
    
    logger.info(f"Найдено {len(pdf_files)} файлов для обработки")
    
    # Загружаем существующие данные если файл существует и включен режим добавления
    existing_df = None
    existing_files = set()
    
    if append_mode and os.path.exists(output_file):
        try:
            existing_df = pd.read_excel(output_file)
            existing_files = set(existing_df['source_file'].tolist())
            logger.info(f"Загружен существующий файл с {len(existing_df)} записями")
            logger.info(f"Уже обработанные файлы: {existing_files}")
        except Exception as e:
            logger.warning(f"Не удалось загрузить существующий файл: {e}")
            existing_df = None
            existing_files = set()
    
    # Фильтруем файлы, которые еще не обработаны
    if append_mode and existing_files:
        pdf_files = [f for f in pdf_files if f not in existing_files]
        logger.info(f"Осталось обработать {len(pdf_files)} новых файлов")
        
        if not pdf_files:
            logger.info("Все файлы уже обработаны")
            return True
    
    all_data = []
    all_subsection_names = set()  # Для сбора всех возможных названий полей
    
    # Первый проход: собираем все возможные названия подразделов
    logger.info("Собираю все возможные названия полей...")
    for file_name in pdf_files:
        file_path = os.path.join(directory_path, file_name)
        document_data = parser_pdf(file_path, sections)
        
        if document_data is not None:
            for section in sections:
                if section in document_data:
                    for subsection in document_data[section].keys():
                        all_subsection_names.add(subsection)
    
    # Если есть существующие данные, добавляем их колонки
    if existing_df is not None:
        existing_columns = set(existing_df.columns) - {'source_file', 'file_path'}
        all_subsection_names.update(existing_columns)
    
    logger.info(f"Найдено {len(all_subsection_names)} уникальных полей: {list(all_subsection_names)}")
    
    # Второй проход: обрабатываем данные
    for file_name in pdf_files:
        file_path = os.path.join(directory_path, file_name)
        logger.info(f"Обрабатываю файл: {file_name}")
        
        # Парсим документ
        document_data = parser_pdf(file_path, sections)
        
        if document_data is None:
            logger.warning(f"Не удалось обработать файл {file_name}")
            continue
        
        # Преобразуем в плоский формат
        flat_data = flatten_document_data(document_data, sections)
        
        # Добавляем информацию о файле
        flat_data['source_file'] = file_name
        flat_data['file_path'] = file_path
        
        all_data.append(flat_data)
    
    if not all_data and not append_mode:
        logger.error("Не удалось обработать ни одного файла")
        return False
    
    # Создаем DataFrame из новых данных
    if all_data:
        new_df = pd.DataFrame(all_data)
        
        # Объединяем с существующими данными
        if existing_df is not None:
            # Убеждаемся, что все колонки присутствуют в обоих DataFrame
            all_columns = list(all_subsection_names) + ['source_file', 'file_path']
            
            # Добавляем недостающие колонки в существующий DataFrame
            for col in all_columns:
                if col not in existing_df.columns:
                    existing_df[col] = ""
            
            # Добавляем недостающие колонки в новый DataFrame
            for col in all_columns:
                if col not in new_df.columns:
                    new_df[col] = ""
            
            # Объединяем данные
            final_df = pd.concat([existing_df, new_df], ignore_index=True)
            logger.info(f"Объединено {len(existing_df)} существующих и {len(new_df)} новых записей")
        else:
            final_df = new_df
    else:
        # Если новых данных нет, используем существующие
        final_df = existing_df if existing_df is not None else pd.DataFrame()
    
    # Сохраняем в Excel
    try:
        final_df.to_excel(output_file, index=False)
        logger.info(f"Данные сохранены в файл {output_file}")
        logger.info(f"Всего записей: {len(final_df)}")
        logger.info(f"DataFrame имеет размер: {final_df.shape}")
        
        # Выводим информацию о колонках
        logger.info(f"Колонки в DataFrame: {list(final_df.columns)}")
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при сохранении в Excel: {e}")
        return False

def pars_otst():
    """Основная функция для запуска парсера"""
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
    
    # Обрабатываем файлы (append_mode=True для добавления к существующему файлу)
    success = process_pdf_directory(directory, sections, "parsed_subsidies_data_with_linebreaks.xlsx", append_mode=True)
    
    if success:
        logger.info("Обработка завершена успешно!")
    else:
        logger.error("Обработка завершена с ошибками!")
    
    return 0 if success else 1

# if __name__ == "__main__":
#     main() 