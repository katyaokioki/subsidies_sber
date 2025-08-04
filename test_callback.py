import sys
import os
sys.path.append('bot')

from bot.send_email import send_subsidy
from func import good_subsidies_tg
import pandas as pd

def test_callback_with_id():
    # Загружаем данные
    db = pd.read_excel('db.xlsx').head(5)
    
    # Тестируем с конкретным шифром
    test_id = "22-0540-62294-1-0023"
    
    print(f"Тестируем отправку субсидии для шифра: {test_id}")
    
    try:
        # Проверяем, что функция good_subsidies_tg работает
        html_content = good_subsidies_tg(db, test_id)
        print(f"✅ HTML контент сгенерирован ({len(html_content)} символов)")
        
        # Проверяем, что функция send_subsidy работает
        print("Отправляем субсидию...")
        send_subsidy(db, test_id)
        print("✅ Субсидия отправлена успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def test_callback_data_format():
    """Тестируем формат callback_data"""
    test_id = "22-0540-62294-1-0023"
    callback_data = f"send_subsidy:{test_id}"
    
    print(f"Callback data: {callback_data}")
    
    if callback_data.startswith("send_subsidy:"):
        shifr_id = callback_data.split(":")[1]
        print(f"✅ Извлеченный ID: {shifr_id}")
    else:
        print("❌ Неправильный формат callback_data")

if __name__ == "__main__":
    print("=== Тест формата callback_data ===")
    test_callback_data_format()
    
    print("\n=== Тест отправки субсидии ===")
    test_callback_with_id() 