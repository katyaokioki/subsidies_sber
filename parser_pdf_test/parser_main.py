from parser_pdf.parser_pdf import parser_pdf
# from parser_pdf.improved_parser_with_linebreaks import pars_otst
import pandas as pd
import os
from loguru import logger

def flatten_document_data(document_data, sections):
    """
    Преобразует структурированные данные документа в плоский словарь
    Использует только названия подразделов как названия полей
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

def add_links_to_dataframe(df, links_dict, id_column='Шифр отбора', link_column='ссылка'):
    """
    Добавляет ссылки из словаря в DataFrame
    
    Args:
        df: DataFrame с данными
        links_dict: словарь {шифр: ссылка}
        id_column: название столбца с шифрами
        link_column: название столбца для ссылок
    
    Returns:
        DataFrame с добавленными ссылками
    """
    # Создаем копию DataFrame
    result_df = df.copy()
    
    # Добавляем столбец для ссылок, если его нет
    if link_column not in result_df.columns:
        result_df[link_column] = ""
    
    # Добавляем ссылки из словаря
    for index, row in result_df.iterrows():
        current_id = str(row[id_column]).strip()
        if current_id in links_dict:
            result_df.at[index, link_column] = links_dict[current_id]
            logger.info(f"Добавлена ссылка для шифра {current_id}: {links_dict[current_id]}")
    
    # Подсчитываем статистику
    added_links = result_df[link_column].notna().sum()
    total_rows = len(result_df)
    logger.info(f"Добавлено ссылок: {added_links} из {total_rows} записей")
    
    return result_df

def parser_main(a, append_mode=False):
    """
    Основная функция для обработки PDF файлов
    
    Args:
        append_mode: если True, добавляет данные к существующему файлу
        links_dict: словарь {шифр: ссылка} для добавления ссылок
    """
    # Определяем разделы для поиска
    sections = ['Основная информация', 'Распределение средств', 'Порядок проведения', 'Критерии рассмотрения и оценки заявок', 'дополнительная информация']
    directory = "subsidies"
    output_file = "parsed_subsidies_data.xlsx"
    
    if not os.path.exists(directory):
        logger.error(f"Директория {directory} не существует")
        return 1
    
    # Получаем список PDF файлов
    pdf_files = [f for f in sorted(os.listdir(directory)) 
                 if f.lower().endswith('.pdf') or not '.' in f]  # Некоторые файлы могут быть без расширения
    
    if not pdf_files:
        logger.error(f"В директории {directory} не найдено PDF файлов")
        return 1
    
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
            return 0
    
    logger.info(f"Найдено {len(pdf_files)} файлов для обработки")
    
    all_data = []
    all_subsection_names = set()  # Для сбора всех возможных названий полей
    
    # Первый проход: собираем все возможные названия подразделов
    logger.info("Собираю все возможные названия полей...")
    for file_name in pdf_files:
        file_path = os.path.join(directory, file_name)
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
        file_path = os.path.join(directory, file_name)
        logger.info(f"Обрабатываю файл: {file_name}")
        
        # Парсим документ
        document_data = parser_pdf(file_path, sections)
        
        if document_data is None or document_data == 1:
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
        return 1
    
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
    
    logger.info(a)
    # Добавляем ссылки из словаря, если он предоставлен
    if a is not None:
        logger.info(f"Добавляю ссылки из словаря ({len(a)} записей)")
        final_df = add_links_to_dataframe(final_df, a)
    
    # Сохраняем в Excel
    try:
        
        final_df.to_excel(output_file, index=False)
        logger.info(f"Данные сохранены в файл {output_file}")
        logger.info(f"Всего записей: {len(final_df)}")
        logger.info(f"DataFrame имеет размер: {final_df.shape}")
        
        # Выводим информацию о колонках
        logger.info(f"Колонки в DataFrame: {list(final_df.columns)}")
        
        # Показываем первые несколько строк для проверки
        logger.info("Первые строки данных:")
        print(final_df.head())
        
        return 0
        
    except Exception as e:
        logger.error(f"Ошибка при сохранении в Excel: {e}")
        return 1

# if __name__ == "__main__":
#     # По умолчанию используем режим добавления
#     main(append_mode=True)



    