import pandas as pd
import numpy as np
import torch
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from improved_models import NatashaPreprocessor, train_improved_model
import os
# from preprocessing import main_processing

def train_and_save_models():
    """Обучает и сохраняет обе модели с векторизаторами"""
    
    # --- ДОБАВЛЕНО: создаём папку models ---
    models_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(models_dir, exist_ok=True)
    
    print("Loading data...")
    df = pd.read_excel('подготовка обучающей выборки.xlsx')
    
    # Подготовка меток
    df['label'] = df['наш/ не наш'].map({'нет': 0, 'наш': 1})
    target_encoded = df['label']
    
    # Сохраняем маппинг меток
    label_mapping = {'нет': 0, 'наш': 1}
    joblib.dump(label_mapping, os.path.join(models_dir, 'label_mapping.pkl'))
    print(f"Label mapping saved as '{os.path.join('models', 'label_mapping.pkl')}'")
    
    # МОДЕЛЬ 1: Простая предобработка
    print("\n=== Training Model 1 (Simple preprocessing) ===")
    preprocessor = NatashaPreprocessor()
    df['processed_text'] = df['Организация, предоставляющая субсидию'].apply(preprocessor.process_text) + ' ' + df['Полное наименование отбора'].apply(preprocessor.process_text)
    
    
    # Данные для первой модели
    texts1 = df['processed_text']
    X_train1, X_test1, y_train1, y_test1 = train_test_split(
        texts1, target_encoded.values, test_size=0.3, random_state=42, stratify=target_encoded
    )
    
    # Векторизация
    vectorizer1 = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_bow1 = vectorizer1.fit_transform(X_train1).toarray()
    X_test_bow1 = vectorizer1.transform(X_test1).toarray()
    
    # Обучение модели
    model1 = train_improved_model(X_train_bow1, y_train1, X_test_bow1, y_test1, "model1")
    
    # Сохранение векторизатора
    joblib.dump(vectorizer1, os.path.join(models_dir, 'vectorizer1.pkl'))
    print(f"Model 1 vectorizer saved as '{os.path.join('models', 'vectorizer1.pkl')}'")
    
    # # МОДЕЛЬ 2: Сложная предобработка с Natasha
    # print("\n=== Training Model 2 (Natasha preprocessing) ===")
    
    # df['processed_text_org'] = df['Организация, предоставляющая субсидию'].apply(preprocessor.process_text) 
    # # Предобработка с Natasha
    # texts2 = df['processed_text_org']
    
    # # Данные для второй модели
    # X_train2, X_test2, y_train2, y_test2 = train_test_split(
    #     texts2, target_encoded.values, test_size=0.3, random_state=42, stratify=target_encoded
    # )
    
    # # Векторизация
    # vectorizer2 = TfidfVectorizer(max_features=3000, ngram_range=(1, 3))
    # X_train_bow2 = vectorizer2.fit_transform(X_train2).toarray()
    # X_test_bow2 = vectorizer2.transform(X_test2).toarray()
    
    # # Обучение модели
    # model2 = train_improved_model(X_train_bow2, y_train2, X_test_bow2, y_test2, "model2")
    
    # # Сохранение векторизатора
    # joblib.dump(vectorizer2, os.path.join(models_dir, 'vectorizer2.pkl'))
    # print(f"Model 2 vectorizer saved as '{os.path.join('models', 'vectorizer2.pkl')}'")
    


    # # МОДЕЛЬ 3: Простая предобработка
    # print("\n=== Training Model 3 (Simple preprocessing) ===")
    # preprocessor = NatashaPreprocessor()
    # df['processed_text_name'] = df['Полное наименование отбора'].apply(preprocessor.process_text)
    
    
    # # Данные для первой модели
    # texts3 = df['processed_text_name']
    # X_train3, X_test3, y_train3, y_test3 = train_test_split(
    #     texts3, target_encoded.values, test_size=0.3, random_state=42, stratify=target_encoded
    # )
    
    # # Векторизация
    # vectorizer3 = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    # X_train_bow3 = vectorizer3.fit_transform(X_train3).toarray()
    # X_test_bow3 = vectorizer3.transform(X_test3).toarray()
    
    # # Обучение модели
    # model3 = train_improved_model(X_train_bow3, y_train3, X_test_bow3, y_test3, "model3")
    
    # # Сохранение векторизатора
    # joblib.dump(vectorizer3, os.path.join(models_dir, 'vectorizer3.pkl'))
    # print(f"Model 3 vectorizer saved as '{os.path.join('models', 'vectorizer3.pkl')}'")
    

    # Оценка моделей
    print("\n=== Model Evaluation ===")
    
    # Оценка модели 1
    model1.eval()
    with torch.no_grad():
        X_test_tensor1 = torch.tensor(X_test_bow1, dtype=torch.float32)
        pred1, conf1, probs1 = model1.predict_with_confidence(X_test_tensor1)
        
        accuracy1 = (pred1 == torch.tensor(y_test1)).float().mean().item()
        avg_conf1 = conf1.mean()
        
        print(f"Model 1 - Accuracy: {accuracy1:.4f}, Avg Confidence: {avg_conf1:.4f}")
    
    # # Оценка модели 2
    # model2.eval()
    # with torch.no_grad():
    #     X_test_tensor2 = torch.tensor(X_test_bow2, dtype=torch.float32)
    #     pred2, conf2, probs2 = model2.predict_with_confidence(X_test_tensor2)
        
    #     accuracy2 = (pred2 == torch.tensor(y_test2)).float().mean().item()
    #     avg_conf2 = conf2.mean()
        
    #     print(f"Model 2 - Accuracy: {accuracy2:.4f}, Avg Confidence: {avg_conf2:.4f}")


    # # Оценка модели 3
    # model3.eval()
    # with torch.no_grad():
    #     X_test_tensor3 = torch.tensor(X_test_bow3, dtype=torch.float32)
    #     pred3, conf3, probs3 = model3.predict_with_confidence(X_test_tensor3)
        
    #     accuracy3 = (pred3 == torch.tensor(y_test3)).float().mean().item()
    #     avg_conf3 = conf3.mean()
        
    #     print(f"Model 3 - Accuracy: {accuracy3:.4f}, Avg Confidence: {avg_conf3:.4f}")
    
    print("\n=== Training completed! ===")
    print("Saved files:")
    print(f"- {os.path.join('models', 'best_model1.pth')} (Model 1)")
    # print(f"- {os.path.join('models', 'best_model2.pth')} (Model 2)")
    print(f"- {os.path.join('models', 'vectorizer1.pkl')} (Vectorizer 1)")
    # print(f"- {os.path.join('models', 'vectorizer2.pkl')} (Vectorizer 2)")
    print(f"- {os.path.join('models', 'label_mapping.pkl')} (Label Mapping)")
    
    return model1, vectorizer1


if __name__ == "__main__":
    # Обучаем и сохраняем модели
    train_and_save_models()
    
    # Тестируем мета-классификатор