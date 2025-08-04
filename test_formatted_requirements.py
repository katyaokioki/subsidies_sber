import sys
import os
sys.path.append('.')

from bot.func import good_subsidies_tg
import pandas as pd

def test_formatted_requirements():
    # Загружаем данные
    db = pd.read_excel('db.xlsx').head(5)
    
    # Тестируем с шифром, у которого есть требования
    test_id = "22-0540-62294-1-0023"
    
    print(f"Тестируем форматирование требований для шифра: {test_id}")
    
    try:
        # Генерируем HTML текст
        html_content = good_subsidies_tg(db, test_id)
        
        print("✅ HTML контент сгенерирован:")
        print("=" * 50)
        print(html_content)
        print("=" * 50)
        
        # Проверяем, содержит ли текст маркеры списка
        if "•" in html_content:
            print("✅ Требования отформатированы как список")
        else:
            print("❌ Требования не отформатированы как список")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def test_without_requirements():
    # Тестируем с шифром без требований
    db = pd.read_excel('db.xlsx').head(5)
    test_id = "22-107-64320-2-0017"  # Этот шифр не имеет требований
    
    print(f"\nТестируем форматирование для шифра без требований: {test_id}")
    
    try:
        html_content = good_subsidies_tg(db, test_id)
        
        print("✅ HTML контент сгенерирован:")
        print("=" * 50)
        print(html_content)
        print("=" * 50)
        
        if "Требования не указаны" in html_content:
            print("✅ Правильно обработаны отсутствующие требования")
        else:
            print("❌ Неправильная обработка отсутствующих требований")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    test_formatted_requirements()
    test_without_requirements() 