import pandas as pd
from pathlib import Path
from parser_main import parse_pdf_requirements, split_requirements_by_sentences

def test_specific_file():
    pdf_path = '../subsidies/22-107-68866-1-0236.pdf'
    
    print(f"Тестируем файл: {pdf_path}")
    
    # Проверяем, существует ли файл
    if not Path(pdf_path).exists():
        print("❌ Файл не найден!")
        return
    
    print("✅ Файл найден")
    
    # Извлекаем требования
    requirements = parse_pdf_requirements(pdf_path)
    
    print(f"Найдено требований: {len(requirements)}")
    
    if len(requirements) > 0:
        # Структурируем требования
        structured_requirements = split_requirements_by_sentences(requirements[0])
        print(f"Структурировано требований: {len(structured_requirements)}")
        
        print("\n=== СТРУКТУРИРОВАННЫЕ ТРЕБОВАНИЯ ===")
        for i, req in enumerate(structured_requirements, 1):
            print(f"{i}. {req}")
            print("-" * 80)
    else:
        print("❌ Требования не найдены в файле")

if __name__ == "__main__":
    test_specific_file() 