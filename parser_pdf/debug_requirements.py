import pandas as pd
from pathlib import Path
from parser_main import parse_pdf_requirements, split_requirements_by_sentences

def debug_requirements():
    pdf_path = '../subsidies/22-107-68866-1-0236.pdf'
    
    print(f"Отладка файла: {pdf_path}")
    
    # Извлекаем требования
    requirements = parse_pdf_requirements(pdf_path)
    
    print(f"Найдено требований: {len(requirements)}")
    
    if len(requirements) > 0:
        print("\n=== ИСХОДНЫЙ ТЕКСТ ТРЕБОВАНИЙ ===")
        print(requirements[0])
        print("\n" + "="*80 + "\n")
        
        # Структурируем требования
        structured_requirements = split_requirements_by_sentences(requirements[0])
        print(f"Структурировано требований: {len(structured_requirements)}")
        
        if len(structured_requirements) == 0:
            print("❌ Все требования были отфильтрованы!")
            print("Возможные причины:")
            print("1. Предложения не начинаются с заглавных букв")
            print("2. Предложения слишком короткие")
            print("3. Предложения содержат технические детали")
        else:
            print("\n=== СТРУКТУРИРОВАННЫЕ ТРЕБОВАНИЯ ===")
            for i, req in enumerate(structured_requirements, 1):
                print(f"{i}. {req}")
                print("-" * 80)

if __name__ == "__main__":
    debug_requirements() 