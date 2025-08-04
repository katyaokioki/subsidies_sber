import pandas as pd
import numpy as np
import torch
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from classifier.improved_models import ImprovedNN, NatashaPreprocessor
from parser_pdf.parser_main import add_links_to_dataframe

class RegistryClassifier:
    def __init__(self, models_dir='models'):
        """
        Классификатор для реестра отборов
        
        Args:
            models_dir (str): Путь к папке с моделями
        """
        self.models_dir = models_dir
        self.model = None
        self.vectorizer = None
        self.label_mapping = None
        self.preprocessor = NatashaPreprocessor()
        
        # Загружаем модели
        self._load_models()
    
    def _load_models(self):
        """Загружает обученные модели и векторизаторы"""
        try:
            # Загружаем векторизатор
            vectorizer_path = os.path.join(self.models_dir, 'vectorizer1.pkl')
            self.vectorizer = joblib.load(vectorizer_path)
            print(f"✓ Векторизатор загружен из {vectorizer_path}")
            
            # Загружаем маппинг меток
            label_mapping_path = os.path.join(self.models_dir, 'label_mapping.pkl')
            self.label_mapping = joblib.load(label_mapping_path)
            print(f"✓ Маппинг меток загружен из {label_mapping_path}")
            
            # Загружаем модель
            model_path = os.path.join(self.models_dir, 'best_model1.pth')
            # Определяем размерность входа на основе векторизатора
            input_dim = self.vectorizer.get_feature_names_out().shape[0]
            self.model = ImprovedNN(input_dim=input_dim)
            self.model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
            self.model.eval()
            print(f"✓ Модель загружена из {model_path}")
            
        except Exception as e:
            print(f"❌ Ошибка при загрузке моделей: {e}")
            raise
    
    def preprocess_text(self, organization, selection_name):
        """
        Предобработка текста для классификации
        
        Args:
            organization (str): Название организации
            selection_name (str): Полное наименование отбора
            
        Returns:
            str: Обработанный текст
        """
        # Обрабатываем оба поля
        processed_org = self.preprocessor.process_text(str(organization))
        processed_name = self.preprocessor.process_text(str(selection_name))
        
        # Объединяем тексты
        combined_text = processed_org + ' ' + processed_name
        return combined_text
    
    def classify_registry(self, a, registry_file, output_file=None):
        """
        Классифицирует данные из реестра отборов
        
        Args:
            registry_file (str): Путь к файлу реестра
            output_file (str): Путь для сохранения результатов
            
        Returns:
            pd.DataFrame: DataFrame с результатами классификации
        """
        print(f"📁 Загружаем реестр из {registry_file}...")
        
        # Загружаем данные
        df = pd.read_excel(registry_file)
        print(f"✅ Загружено {len(df)} записей")
        
        # Проверяем наличие нужных колонок
        required_cols = ['Организация, предоставляющая субсидию', 'Полное наименование отбора']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Отсутствуют колонки: {missing_cols}")
            print("Доступные колонки:", list(df.columns))
            return None
        
        # Классифицируем каждую запись
        print("🤖 Начинаем классификацию...")
        results = []
        
        for idx, row in df.iterrows():
            if idx % 100 == 0:
                print(f"   Обработано {idx}/{len(df)} записей...")
            
            organization = row['Организация, предоставляющая субсидию']
            selection_name = row['Полное наименование отбора']
            
            # Предобработка текста
            processed_text = self.preprocess_text(organization, selection_name)
            
            # Векторизация
            text_vectorized = self.vectorizer.transform([processed_text]).toarray()
            
            # Предсказание
            self.model.eval()
            with torch.no_grad():
                X_tensor = torch.tensor(text_vectorized, dtype=torch.float32)
                predictions, confidence, probs = self.model.predict_with_confidence(X_tensor)
                
                # Получаем результат
                prediction = predictions.item()
                confidence_score = confidence.item()
                
                # Определяем метку
                reverse_mapping = {v: k for k, v in self.label_mapping.items()}
                label = reverse_mapping[prediction]
                
                result = {
                    'prediction': label,
                    'prediction_code': prediction,
                    'confidence': confidence_score,
                    'prob_наш': probs.numpy()[0][1],
                    'prob_не_наш': probs.numpy()[0][0]
                }
                
                results.append(result)
        
        # Создаем DataFrame с результатами
        results_df = pd.DataFrame(results)
        
        # Добавляем исходные данные
        final_df = pd.concat([df.reset_index(drop=True), results_df], axis=1)
        
        # Получаем сводку
        summary = self._get_classification_summary(final_df)
        
        # Выводим результаты
        print(f"\n📊 РЕЗУЛЬТАТЫ КЛАССИФИКАЦИИ:")
        print(f"   Всего записей: {summary['total_records']}")
        print(f"   ✅ Наши субсидии: {summary['our_subsidies']} ({summary['our_percentage']:.1f}%)")
        print(f"   ❌ Не наши субсидии: {summary['not_our_subsidies']}")
        print(f"   🎯 Средняя уверенность: {summary['avg_confidence']:.3f}")
        print(f"   🔥 Высокая уверенность (≥0.8): {summary['high_confidence_count']}")
        print(f"   ⚡ Средняя уверенность (0.6-0.8): {summary['medium_confidence_count']}")
        print(f"   ⚠️  Низкая уверенность (<0.6): {summary['low_confidence_count']}")
        
        # Сохраняем результаты
        if output_file is None:
            output_file = registry_file.replace('.xlsx', '_classified.xlsx')
        
        add_links_to_dataframe(final_df, a)
        final_df.to_excel(output_file, index=False)
        print(f"\n💾 Результаты сохранены в: {output_file}")
        
        # Показываем примеры с высокой уверенностью
        high_conf = final_df[final_df['confidence'] >= 0.8]
        if len(high_conf) > 0:
            print(f"\n🏆 Примеры с высокой уверенностью (≥0.8):")
            for idx, row in high_conf.head(5).iterrows():
                org = str(row['Организация, предоставляющая субсидию'])[:60] + "..." if len(str(row['Организация, предоставляющая субсидию'])) > 60 else str(row['Организация, предоставляющая субсидию'])
                selection = str(row['Полное наименование отбора'])[:60] + "..." if len(str(row['Полное наименование отбора'])) > 60 else str(row['Полное наименование отбора'])
                print(f"   {row['prediction']} (уверенность: {row['confidence']:.3f})")
                print(f"      Организация: {org}")
                print(f"      Отбор: {selection}")
                print()
        
        return final_df
    
    def _get_classification_summary(self, results_df):
        """
        Получает сводку по классификации
        
        Args:
            results_df (pd.DataFrame): DataFrame с результатами классификации
            
        Returns:
            dict: Сводка классификации
        """
        total = len(results_df)
        our_subsidies = len(results_df[results_df['prediction'] == 'наш'])
        not_our_subsidies = len(results_df[results_df['prediction'] == 'нет'])
        
        avg_confidence = results_df['confidence'].mean()
        
        # Распределение по уверенности
        high_confidence = len(results_df[results_df['confidence'] >= 0.8])
        medium_confidence = len(results_df[(results_df['confidence'] >= 0.6) & (results_df['confidence'] < 0.8)])
        low_confidence = len(results_df[results_df['confidence'] < 0.6])
        
        summary = {
            'total_records': total,
            'our_subsidies': our_subsidies,
            'not_our_subsidies': not_our_subsidies,
            'our_percentage': (our_subsidies / total * 100) if total > 0 else 0,
            'avg_confidence': avg_confidence,
            'high_confidence_count': high_confidence,
            'medium_confidence_count': medium_confidence,
            'low_confidence_count': low_confidence
        }
        
        return summary


def predict_main(a):
    """Основная функция для классификации реестра"""
    
    # Инициализируем классификатор
    print("🔄 Загрузка классификатора...")
    classifier = RegistryClassifier()
    print("✅ Классификатор готов к работе!")
    
    # Ищем файл реестра
    registry_files = [
        "Реестр отборов.xlsx",
        "реестр отборов.xlsx", 
        "registry.xlsx",
        "registry_selections.xlsx"
    ]
    
    registry_file = None
    for file in registry_files:
        if os.path.exists(file):
            registry_file = file
            break
    
    if registry_file:
        print(f"📁 Найден файл реестра: {registry_file}")
        
        # Классифицируем реестр
        results = classifier.classify_registry(a, registry_file)
        
        if results is not None:
            print("\n✅ Классификация завершена успешно!")
            
            # Дополнительная статистика
            print(f"\n📈 ДОПОЛНИТЕЛЬНАЯ СТАТИСТИКА:")
            
            # Топ-5 организаций с наибольшим количеством "наших" субсидий
            our_subsidies = results[results['prediction'] == 'наш']
            if len(our_subsidies) > 0:
                org_counts = our_subsidies['Организация, предоставляющая субсидию'].value_counts().head(5)
                print(f"\n🏢 Топ-5 организаций с наибольшим количеством 'наших' субсидий:")
                for org, count in org_counts.items():
                    print(f"   {org}: {count} субсидий")
            
            # Распределение по уверенности
            print(f"\n📊 Распределение по уверенности:")
            print(f"   Очень высокая (≥0.9): {len(results[results['confidence'] >= 0.9])}")
            print(f"   Высокая (0.8-0.9): {len(results[(results['confidence'] >= 0.8) & (results['confidence'] < 0.9)])}")
            print(f"   Средняя (0.6-0.8): {len(results[(results['confidence'] >= 0.6) & (results['confidence'] < 0.8)])}")
            print(f"   Низкая (<0.6): {len(results[results['confidence'] < 0.6])}")
            
    else:
        print("❌ Файл реестра не найден!")
        print("Ожидаемые названия файлов:")
        for file in registry_files:
            print(f"   - {file}")
        print("\nПожалуйста, поместите файл реестра в текущую папку или укажите правильное название файла.")


if __name__ == "__main__":
    main() 