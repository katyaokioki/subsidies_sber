import sys
import os
sys.path.append('.')

from good_subsidies import split_text_on_capital_non_proper
import pandas as pd

def test_split_function():
    # Загружаем данные из db.xlsx
    try:
        df = pd.read_excel('db.xlsx')
        print(f"Загружено {len(df)} строк из db.xlsx")
        
        # Проверяем столбец с требованиями
        if 'requirements' in df.columns:
            print("✅ Столбец requirements найден")
            
            # Находим строки с требованиями
            rows_with_requirements = df[df['requirements'].notna() & (df['requirements'] != '')]
            print(f"📊 Строк с требованиями: {len(rows_with_requirements)}")
            
            # Тестируем на первых 3 строках с требованиями
            for i, (idx, row) in enumerate(rows_with_requirements.head(3).iterrows()):
                shifr = row['Шифр отбора']
                requirements = row['requirements']
                
                print(f"\n--- Тест {i+1}: {shifr} ---")
                print(f"Исходные требования ({len(requirements)} символов):")
                print(requirements[:200] + "..." if len(requirements) > 200 else requirements)
                
                try:
                    # Тестируем функцию split_text_on_capital_non_proper
                    split_result = split_text_on_capital_non_proper(requirements)
                    print(f"✅ Разделено на {len(split_result)} предложений:")
                    
                    for j, sentence in enumerate(split_result[:3], 1):  # Показываем первые 3
                        print(f"  {j}. {sentence[:100]}{'...' if len(sentence) > 100 else ''}")
                    
                    if len(split_result) > 3:
                        print(f"  ... и еще {len(split_result) - 3} предложений")
                        
                except Exception as e:
                    print(f"❌ Ошибка при разделении: {e}")
        else:
            print("❌ Столбец requirements не найден")
            
    except Exception as e:
        print(f"❌ Ошибка при загрузке файла: {e}")

def test_with_sample_text():
    """Тестируем функцию на образце текста"""
    sample_text = """Участник отбора не является иностранным юридическим лицом. Участник отбора не является российским юридическим лицом, в уставном (складочном) капитале которого доля участия иностранных юридических лиц, местом регистрации которых является государство или территория, включенные в утвержденный Министерством финансов Российской Федерации перечень государств и территорий, предоставляющих льготный налоговый режим налогообложения и (или) не предусматривающих раскрытия и предоставления информации при проведении финансовых операций (офшорные зоны), в совокупности превышает 50 процентов. Участник отбора не получает средства из бюджета бюджетной системы Российской Федерации."""
    
    print("\n--- Тест с образцом текста ---")
    print("Исходный текст:")
    print(sample_text)
    
    try:
        result = split_text_on_capital_non_proper(sample_text)
        print(f"\n✅ Разделено на {len(result)} предложений:")
        for i, sentence in enumerate(result, 1):
            print(f"{i}. {sentence}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    test_split_function()
    test_with_sample_text() 