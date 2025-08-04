import pandas as pd
from good_subsidies import good_subsidies

def test_fixed_good_subsidies():
    # Создаем тестовый DataFrame с NaN значениями
    test_data = {
        'Шифр отбора': ['22-107-64320-2-0017', '22-095-62412-1-0006'],
        'Наименование отбора': ['Тестовая субсидия 1', 'Тестовая субсидия 2'],
        'Требования к участникам отбора': ['Участник отбора не является иностранным юридическим лицом.', float('nan')],
        'Организатор отбора': ['Тестовая организация 1', 'Тестовая организация 2'],
        'Срок приема заявок': ['01.01.2024 - 31.12.2024', '01.02.2024 - 28.02.2024']
    }
    
    df = pd.DataFrame(test_data)
    
    print("Тестируем обработку требований:")
    
    for i, row in df.iterrows():
        shifr = row['Шифр отбора']
        print(f"\n--- Тест {i+1}: {shifr} ---")
        
        try:
            result = good_subsidies(df, shifr)
            print(f"✅ Успешно обработано")
            print(f"Результат содержит 'Требования не указаны': {'Требования не указаны' in result}")
        except Exception as e:
            print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    test_fixed_good_subsidies() 