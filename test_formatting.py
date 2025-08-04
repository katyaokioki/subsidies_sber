#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для тестирования форматирования писем
Позволяет посмотреть, как будут выглядеть письма, без их отправки
"""

import pandas as pd
import os
from good_subsidies import good_subsidies, statistic, bad_subsidies

def save_html_to_file(html_content, filename):
    """Сохраняет HTML-контент в файл для просмотра"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✅ HTML сохранен в файл: {filename}")

def test_formatting():
    """Тестирует форматирование всех трех типов писем"""
    
    # Проверяем наличие файлов с данными
    data_files = [
        'parsed_subsidies_data.xlsx',
        'Реестр отборов_classified.xlsx'
    ]
    
    for file_path in data_files:
        if not os.path.exists(file_path):
            print(f"❌ Файл не найден: {file_path}")
            return
    
    try:
        # Загружаем данные
        print("📊 Загружаем данные...")
        df = pd.read_excel('parsed_subsidies_data.xlsx')
        cl = pd.read_excel('Реестр отборов_classified.xlsx').head(10)
        
        print(f"✅ Загружено {len(df)} записей из parsed_subsidies_data.xlsx")
        print(f"✅ Загружено {len(cl)} записей из Реестр отборов_classified.xlsx")
        
        # Тестируем форматирование письма 1: Информация о субсидии
        print("\n📋 Тестируем форматирование письма 1: Информация о субсидии")
        subsidy_id = "22-174-62687-2-0005"
        print(df['Шифр отбора'])
        html_content_1 = good_subsidies(df, subsidy_id)
        save_html_to_file(html_content_1, 'test_letter_1_subsidy_info.html')
        
        # Тестируем форматирование письма 2: Статистика
        print("\n📊 Тестируем форматирование письма 2: Статистика")
        html_content_2 = statistic(cl, df)
        save_html_to_file(html_content_2, 'test_letter_2_statistics.html')
        
        # Тестируем форматирование письма 3: Список неподходящих субсидий
        print("\n📋 Тестируем форматирование письма 3: Список неподходящих субсидий")
        html_content_3 = bad_subsidies(cl)
        save_html_to_file(html_content_3, 'test_letter_3_bad_subsidies.html')
        
        print("\n🎉 Тестирование завершено!")
        print("📁 Созданы файлы для просмотра:")
        print("   - test_letter_1_subsidy_info.html")
        print("   - test_letter_2_statistics.html") 
        print("   - test_letter_3_bad_subsidies.html")
        print("\n💡 Откройте эти файлы в браузере для просмотра форматирования")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")

if __name__ == "__main__":
    print("🧪 Запуск тестирования форматирования писем...")
    test_formatting() 