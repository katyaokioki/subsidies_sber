import pandas as pd
from pathlib import Path
from parser_main import parse_pdf_requirements, split_requirements_by_sentences

def test_multiple_files():
    files_to_test = [
        '../subsidies/22-107-64320-2-0017.pdf',
        '../subsidies/22-095-62412-1-0006.pdf'
    ]
    
    for pdf_path in files_to_test:
        print(f"\n{'='*80}")
        print(f"ТЕСТИРУЕМ ФАЙЛ: {pdf_path}")
        print(f"{'='*80}")
        
        # Проверяем, существует ли файл
        if not Path(pdf_path).exists():
            print("❌ Файл не найден!")
            continue
        
        print("✅ Файл найден")
        
        # Извлекаем требования
        requirements = parse_pdf_requirements(pdf_path)
        
        print(f"Найдено требований: {len(requirements)}")
        
        if len(requirements) > 0:
            # Структурируем требования
            structured_requirements = split_requirements_by_sentences(requirements[0])
            print(f"Структурировано требований: {len(structured_requirements)}")
            
            if len(structured_requirements) == 0:
                print("❌ Все требования были отфильтрованы!")
            else:
                print("\n=== СТРУКТУРИРОВАННЫЕ ТРЕБОВАНИЯ ===")
                for i, req in enumerate(structured_requirements, 1):
                    print(f"{i}. {req}")
                    print("-" * 80)
        else:
            print("❌ Требования не найдены в файле")

if __name__ == "__main__":
    test_multiple_files() 