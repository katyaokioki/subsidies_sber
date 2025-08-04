import pandas as pd
from good_subsidies import good_subsidies

def test_good_subsidies():
    # Создаем тестовый DataFrame
    test_data = {
        'Шифр отбора': ['22-107-64320-2-0017'],
        'Наименование отбора': ['Тестовая субсидия'],
        'Требования к участникам отбора': ['Участник отбора не является иностранным юридическим лицом. Участник отбора не является российским юридическим лицом.'],
        'Организатор отбора': ['Тестовая организация'],
        'Срок приема заявок': ['01.01.2024 - 31.12.2024']
    }
    
    df = pd.DataFrame(test_data)
    
    try:
        # Тестируем функцию
        result = good_subsidies(df, '22-107-64320-2-0017')
        print("✅ Функция выполнилась успешно")
        print("Результат (первые 500 символов):")
        print(result[:500] + "..." if len(result) > 500 else result)
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    test_good_subsidies() 