#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Тестовый скрипт для проверки форматирования требований
"""

def format_requirements(text):
    """Тестовая функция форматирования требований"""
    if text == "Не указано":
        return text
    
    # Более агрессивное разбиение текста на пункты
    separators = [';', '.', '\n', '•', '-', '—', '1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.']
    
    # Ищем разделители в тексте
    for sep in separators:
        if sep in text:
            items = []
            parts = text.split(sep)
            for part in parts:
                clean_part = part.strip()
                if clean_part and len(clean_part) > 3:
                    items.append(clean_part)
            if len(items) > 1:
                return items
    
    # Если не нашли разделители, разбиваем по предложениям
    sentences = []
    current_sentence = ""
    
    for char in text:
        current_sentence += char
        if char in ['.', '!', '?'] and len(current_sentence) > 20:
            clean_sentence = current_sentence.strip()
            if clean_sentence:
                sentences.append(clean_sentence)
            current_sentence = ""
    
    if current_sentence.strip():
        sentences.append(current_sentence.strip())
    
    if len(sentences) > 1:
        return sentences
    
    return [text]

def test_requirements():
    """Тестирует различные варианты текста требований"""
    
    test_cases = [
        "Требование 1. Первое условие. Требование 2. Второе условие. Требование 3. Третье условие.",
        "1. Первый пункт; 2. Второй пункт; 3. Третий пункт",
        "Организация должна иметь опыт работы не менее 3 лет. Финансовые показатели должны быть положительными. Документы должны быть поданы в срок.",
        "Простое требование без разделителей",
        "Требование 1. Первое условие\nТребование 2. Второе условие\nТребование 3. Третье условие"
    ]
    
    for i, test_text in enumerate(test_cases, 1):
        print(f"\n=== Тест {i} ===")
        print(f"Исходный текст: {test_text}")
        result = format_requirements(test_text)
        print(f"Результат разбиения:")
        if isinstance(result, list):
            for j, item in enumerate(result, 1):
                print(f"  {j}. {item}")
        else:
            print(f"  {result}")
        print("-" * 50)

if __name__ == "__main__":
    print("🧪 Тестирование форматирования требований...")
    test_requirements() 