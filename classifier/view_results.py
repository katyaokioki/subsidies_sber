#!/usr/bin/env python3
"""
Скрипт для просмотра результатов классификации реестра отборов
"""

import pandas as pd
import os

def view_classification_results(file_path="Реестр отборов_classified.xlsx"):
    """
    Просматривает результаты классификации
    
    Args:
        file_path (str): Путь к файлу с результатами
    """
    
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден!")
        return
    
    print(f"📊 АНАЛИЗ РЕЗУЛЬТАТОВ КЛАССИФИКАЦИИ")
    print(f"Файл: {file_path}")
    print("="*60)
    
    # Загружаем результаты
    df = pd.read_excel(file_path)
    
    # Основная статистика
    total = len(df)
    our_subsidies = len(df[df['prediction'] == 'наш'])
    not_our_subsidies = len(df[df['prediction'] == 'нет'])
    
    print(f"\n📈 ОСНОВНАЯ СТАТИСТИКА:")
    print(f"   Всего записей: {total}")
    print(f"   ✅ Наши субсидии: {our_subsidies} ({our_subsidies/total*100:.1f}%)")
    print(f"   ❌ Не наши субсидии: {not_our_subsidies} ({not_our_subsidies/total*100:.1f}%)")
    
    # Статистика по уверенности
    avg_confidence = df['confidence'].mean()
    high_conf = len(df[df['confidence'] >= 0.8])
    medium_conf = len(df[(df['confidence'] >= 0.6) & (df['confidence'] < 0.8)])
    low_conf = len(df[df['confidence'] < 0.6])
    
    print(f"\n🎯 СТАТИСТИКА ПО УВЕРЕННОСТИ:")
    print(f"   Средняя уверенность: {avg_confidence:.3f}")
    print(f"   🔥 Высокая (≥0.8): {high_conf} ({high_conf/total*100:.1f}%)")
    print(f"   ⚡ Средняя (0.6-0.8): {medium_conf} ({medium_conf/total*100:.1f}%)")
    print(f"   ⚠️  Низкая (<0.6): {low_conf} ({low_conf/total*100:.1f}%)")
    
    # Топ организаций с "нашими" субсидиями
    our_subsidies_df = df[df['prediction'] == 'наш']
    if len(our_subsidies_df) > 0:
        print(f"\n🏢 ТОП ОРГАНИЗАЦИЙ С 'НАШИМИ' СУБСИДИЯМИ:")
        org_counts = our_subsidies_df['Организация, предоставляющая субсидию'].value_counts()
        for org, count in org_counts.head(10).items():
            print(f"   {org}: {count} субсидий")
    
    # Примеры с высокой уверенностью
    high_conf_df = df[df['confidence'] >= 0.9]
    if len(high_conf_df) > 0:
        print(f"\n🏆 ПРИМЕРЫ С ОЧЕНЬ ВЫСОКОЙ УВЕРЕННОСТЬЮ (≥0.9):")
        for idx, row in high_conf_df.head(5).iterrows():
            org = str(row['Организация, предоставляющая субсидию'])[:50] + "..." if len(str(row['Организация, предоставляющая субсидию'])) > 50 else str(row['Организация, предоставляющая субсидию'])
            selection = str(row['Полное наименование отбора'])[:50] + "..." if len(str(row['Полное наименование отбора'])) > 50 else str(row['Полное наименование отбора'])
            print(f"   {row['prediction']} (уверенность: {row['confidence']:.3f})")
            print(f"      Организация: {org}")
            print(f"      Отбор: {selection}")
            print()
    
    # Примеры с низкой уверенностью
    low_conf_df = df[df['confidence'] < 0.6]
    if len(low_conf_df) > 0:
        print(f"\n⚠️  ПРИМЕРЫ С НИЗКОЙ УВЕРЕННОСТЬЮ (<0.6):")
        for idx, row in low_conf_df.head(3).iterrows():
            org = str(row['Организация, предоставляющая субсидию'])[:50] + "..." if len(str(row['Организация, предоставляющая субсидию'])) > 50 else str(row['Организация, предоставляющая субсидию'])
            selection = str(row['Полное наименование отбора'])[:50] + "..." if len(str(row['Полное наименование отбора'])) > 50 else str(row['Полное наименование отбора'])
            print(f"   {row['prediction']} (уверенность: {row['confidence']:.3f})")
            print(f"      Организация: {org}")
            print(f"      Отбор: {selection}")
            print()
    
    # Распределение вероятностей
    print(f"\n📊 РАСПРЕДЕЛЕНИЕ ВЕРОЯТНОСТЕЙ:")
    print(f"   Средняя вероятность 'наш': {df['prob_наш'].mean():.3f}")
    print(f"   Средняя вероятность 'не наш': {df['prob_не_наш'].mean():.3f}")
    
    # Рекомендации
    print(f"\n💡 РЕКОМЕНДАЦИИ:")
    if our_subsidies > 0:
        print(f"   ✅ Найдено {our_subsidies} потенциально подходящих субсидий")
        print(f"   📋 Рекомендуется детально изучить субсидии с высокой уверенностью")
    
    if low_conf > 0:
        print(f"   ⚠️  {low_conf} записей имеют низкую уверенность - требуется ручная проверка")
    
    if high_conf > 0:
        print(f"   🎯 {high_conf} записей имеют высокую уверенность - можно доверять результатам")


def main():
    """Основная функция"""
    print("🔍 ПРОСМОТР РЕЗУЛЬТАТОВ КЛАССИФИКАЦИИ")
    print("="*60)
    
    # Ищем файл с результатами
    result_files = [
        "Реестр отборов_classified.xlsx",
        "реестр отборов_classified.xlsx",
        "registry_classified.xlsx"
    ]
    
    result_file = None
    for file in result_files:
        if os.path.exists(file):
            result_file = file
            break
    
    if result_file:
        view_classification_results(result_file)
    else:
        print("❌ Файл с результатами не найден!")
        print("Ожидаемые названия файлов:")
        for file in result_files:
            print(f"   - {file}")
        print("\nСначала запустите predict_registry.py для классификации данных.")


if __name__ == "__main__":
    main() 