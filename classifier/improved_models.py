import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from natasha import Doc, NewsEmbedding, NewsNERTagger, MorphVocab, NewsMorphTagger, Segmenter
import warnings
warnings.filterwarnings('ignore')
import os

class ImprovedTextDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)
    
    def __len__(self):
        return len(self.y)
    
    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]

class ImprovedNN(nn.Module):
    def __init__(self, input_dim, hidden_dims=[128, 64, 32], output_dim=2, dropout_p=0.5):
        super(ImprovedNN, self).__init__()
        layers = []
        prev_dim = input_dim
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout_p)
            ])
            prev_dim = hidden_dim
        
        layers.append(nn.Linear(prev_dim, output_dim))
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)
    
    def predict_with_confidence(self, x):
        """Возвращает предсказания и уверенность"""
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probs = F.softmax(logits, dim=1)
            predictions = torch.argmax(probs, dim=1)
            confidence = torch.max(probs, dim=1)[0]
            return predictions, confidence, probs

class NatashaPreprocessor:
    def __init__(self):
        self.emb = NewsEmbedding()
        self.ner_tagger = NewsNERTagger(self.emb)
        self.morph_vocab = MorphVocab()
        self.morph_tagger = NewsMorphTagger(self.emb)
        self.segmenter = Segmenter()
        
        # Список республик и регионов для удаления
        self.republics_rf = [
            "адыгея", "алтай", "башкортостан", "бурятия", "дагестан",
            "ингушетия", "кабардино-балкарская", "калмыкия", "карачаево-черкесская",
            "карелия", "коми", "крым", "марий эл", "мордовия", "северная осетия",
            "татарстан", "тыва", "удмуртская", "хакасия", "республика",
            "чувашская", "чувашия", "донецкая", "донецк", "луганская", "луганск"
        ]
    
    def remove_location_names(self, text):
        """Удаляет названия локаций из текста"""
        doc = Doc(text)
        doc.segment(self.segmenter)
        doc.tag_ner(self.ner_tagger)
        
        spans_to_remove = [span for span in doc.spans if span.type == 'LOC']
        spans_to_remove.sort(key=lambda span: span.start, reverse=True)
        
        cleaned_text = text
        for span in spans_to_remove:
            cleaned_text = cleaned_text[:span.start] + cleaned_text[span.stop:]
        
        return cleaned_text
    
    def lemmatize_text(self, text):
        """Лемматизация текста"""
        doc = Doc(text)
        doc.segment(self.segmenter)
        doc.tag_morph(self.morph_tagger)
        for token in doc.tokens:
            token.lemmatize(self.morph_vocab)
        return " ".join(token.lemma or token.text for token in doc.tokens)
    
    def remove_function_words(self, text):
        """
        Удаляет служебные части речи из текста
        
        Args:
            text: текст для обработки
            
        Returns:
            текст без служебных частей речи
        """
        doc = Doc(text)
        doc.segment(self.segmenter)
        doc.tag_morph(self.morph_tagger)
        
        # Список служебных частей речи для удаления
        function_pos = {
            'PREP',    # Предлоги
            'CONJ',    # Союзы
            'PART',    # Частицы
            'INTJ',    # Междометия
            'PRCL',    # Частицы
            'ADVB',    # Наречия (некоторые служебные)
        }
        
        # Список конкретных служебных слов для удаления
        function_words = {
            'и', 'а', 'но', 'или', 'либо', 'ни', 'да', 'же', 'ли', 'бы', 'то',
            'в', 'на', 'с', 'по', 'для', 'от', 'до', 'из', 'к', 'у', 'о', 'об',
            'за', 'под', 'над', 'между', 'через', 'без', 'при', 'про', 'со',
            'не', 'ни', 'же', 'ли', 'бы', 'то', 'вот', 'вон', 'даже', 'только',
            'лишь', 'просто', 'именно', 'как', 'так', 'все', 'всего', 'всех',
            'это', 'то', 'тот', 'та', 'те', 'такие', 'такая', 'такое', 'такие',
            'какой', 'какая', 'какое', 'какие', 'чей', 'чья', 'чьё', 'чьи',
            'где', 'куда', 'откуда', 'когда', 'как', 'почему', 'зачем', 'отчего',
            'что', 'кто', 'какой', 'который', 'чей', 'где', 'куда', 'откуда',
            'когда', 'как', 'почему', 'зачем', 'отчего', 'сколько', 'насколько',
            'столько', 'такой', 'такая', 'такое', 'такие', 'этот', 'эта', 'это',
            'эти', 'тот', 'та', 'то', 'те', 'сам', 'сама', 'само', 'сами',
            'самый', 'самая', 'самое', 'самые', 'весь', 'вся', 'всё', 'все',
            'каждый', 'каждая', 'каждое', 'каждые', 'любой', 'любая', 'любое',
            'любые', 'никакой', 'никакая', 'никакое', 'никакие', 'некий',
            'некая', 'некое', 'некие', 'некоторый', 'некоторая', 'некоторое',
            'некоторые', 'какой-то', 'какая-то', 'какое-то', 'какие-то',
            'чей-то', 'чья-то', 'чьё-то', 'чьи-то', 'где-то', 'куда-то',
            'откуда-то', 'когда-то', 'как-то', 'почему-то', 'зачем-то',
            'отчего-то', 'что-то', 'кто-то', 'какой-то', 'который-то',
            'чей-то', 'где-то', 'куда-то', 'откуда-то', 'когда-то', 'как-то',
            'почему-то', 'зачем-то', 'отчего-то', 'сколько-то', 'насколько-то',
            'столько-то', 'такой-то', 'такая-то', 'такое-то', 'такие-то',
            'этот-то', 'эта-то', 'это-то', 'эти-то', 'тот-то', 'та-то',
            'то-то', 'те-то', 'сам-то', 'сама-то', 'само-то', 'сами-то',
            'самый-то', 'самая-то', 'самое-то', 'самые-то', 'весь-то',
            'вся-то', 'всё-то', 'все-то', 'каждый-то', 'каждая-то',
            'каждое-то', 'каждые-то', 'любой-то', 'любая-то', 'любое-то',
            'любые-то', 'никакой-то', 'никакая-то', 'никакое-то',
            'никакие-то', 'некий-то', 'некая-то', 'некое-то', 'некие-то',
            'некоторый-то', 'некоторая-то', 'некоторое-то', 'некоторые-то'
        }
        
        filtered_tokens = []
        
        for token in doc.tokens:
            # Проверяем часть речи
            pos_tag = None
            if token.pos:
                pos_tag = token.pos
            
            # Проверяем, является ли слово служебным
            is_function_word = False
            
            # Проверяем по части речи
            if pos_tag in function_pos:
                is_function_word = True
            
            # Проверяем по конкретным словам
            if token.text.lower() in function_words:
                is_function_word = True
            
            # Проверяем лемму
            if token.lemma and token.lemma.lower() in function_words:
                is_function_word = True
            
            # Добавляем только знаменательные слова
            if not is_function_word:
                filtered_tokens.append(token.lemma or token.text)
        
        result = " ".join(filtered_tokens)
        
        return result
    
    
    def process_text(self, text):
        """Полная обработка текста"""
        # Удаляем локации
        text = self.remove_location_names(text)
        
        # Лемматизируем
        text = self.lemmatize_text(text)
        text = text.lower()
        
        # Удаляем служебные части речи
        text = self.remove_function_words(text)
        
        # Удаляем географические слова
        words = text.split()
        to_remove = set()
        
        i = 0
        while i < len(words):
            w = words[i]
            
            if w in ("область", "край"):
                if i - 1 >= 0:
                    to_remove.update({i - 1, i})
                else:
                    to_remove.add(i)
                i += 1
            elif w == "город":
                to_remove.add(i)
                if i + 1 < len(words):
                    to_remove.add(i + 1)
                i += 1
            elif w == "республика":
                removed_indices = {i}
                if i - 1 >= 0 and words[i - 1] in self.republics_rf:
                    removed_indices.add(i - 1)
                if i + 1 < len(words) and words[i + 1] in self.republics_rf:
                    removed_indices.add(i + 1)
                if len(removed_indices) > 1:
                    to_remove.update(removed_indices)
                i += 1
            else:
                i += 1
        
        filtered_words = [word for idx, word in enumerate(words) if idx not in to_remove]
        
        
        
        return " ".join(filtered_words)

class ModelEnsemble:
    def __init__(self, model1, model2, confidence_threshold=0.7):
        self.model1 = model1
        self.model2 = model2
        self.confidence_threshold = confidence_threshold
    
    def predict_with_ensemble_confidence(self, X1, X2):
        """Предсказание с использованием обеих моделей"""
        # Получаем предсказания и уверенность от обеих моделей
        pred1, conf1, probs1 = self.model1.predict_with_confidence(X1)
        pred2, conf2, probs2 = self.model2.predict_with_confidence(X2)
        
        # Средняя уверенность
        avg_confidence = (conf1 + conf2) / 2
        
        # Если обе модели уверены - используем их предсказания
        # Если одна уверена, а другая нет - используем уверенную
        # Если обе не уверены - отклоняем сэмпл
        
        ensemble_pred = []
        ensemble_confidence = []
        
        for i in range(len(pred1)):
            conf1_val = conf1[i].item()
            conf2_val = conf2[i].item()
            pred1_val = pred1[i].item()
            pred2_val = pred2[i].item()
            
            # Если обе модели уверены
            if conf1_val >= self.confidence_threshold and conf2_val >= self.confidence_threshold:
                # Если предсказания совпадают
                if pred1_val == pred2_val:
                    ensemble_pred.append(pred1_val)
                    ensemble_confidence.append((conf1_val + conf2_val) / 2)
                else:
                    # Если не совпадают - используем более уверенную
                    if conf1_val > conf2_val:
                        ensemble_pred.append(pred1_val)
                        ensemble_confidence.append(conf1_val)
                    else:
                        ensemble_pred.append(pred2_val)
                        ensemble_confidence.append(conf2_val)
            
            # Если только одна модель уверена
            elif conf1_val >= self.confidence_threshold:
                ensemble_pred.append(pred1_val)
                ensemble_confidence.append(conf1_val)
            elif conf2_val >= self.confidence_threshold:
                ensemble_pred.append(pred2_val)
                ensemble_confidence.append(conf2_val)
            
            # Если обе модели не уверены
            else:
                ensemble_pred.append(-1)  # Отклоняем сэмпл
                ensemble_confidence.append(0.0)
        
        return np.array(ensemble_pred), np.array(ensemble_confidence)

def train_improved_model(X_train, y_train, X_test, y_test, model_name="model"):
    """Обучение улучшенной модели"""
    # Создаем датасеты
    train_ds = ImprovedTextDataset(X_train, y_train)
    test_ds = ImprovedTextDataset(X_test, y_test)
    
    train_loader = DataLoader(train_ds, batch_size=16, shuffle=True)
    test_loader = DataLoader(test_ds, batch_size=16)
    
    # Создаем модель
    model = ImprovedNN(input_dim=X_train.shape[1])
    
    # Оптимизатор и функция потерь
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.0001, weight_decay=0.01)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=5)
    
    # --- ДОБАВЛЕНО: путь для сохранения весов ---
    models_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(models_dir, exist_ok=True)
    model_save_path = os.path.join(models_dir, f'best_{model_name}.pth')
    
    # Обучение
    best_test_loss = float('inf')
    patience = 10
    epochs_no_improve = 0
    
    for epoch in range(50):
        # Обучение
        model.train()
        train_loss = 0
        train_correct = 0
        
        for X_batch, y_batch in train_loader:
            optimizer.zero_grad()
            outputs = model(X_batch)
            loss = criterion(outputs, y_batch)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * X_batch.size(0)
            preds = outputs.argmax(dim=1)
            train_correct += (preds == y_batch).sum().item()
        
        # Оценка
        model.eval()
        test_loss = 0
        test_correct = 0
        
        with torch.no_grad():
            for X_batch, y_batch in test_loader:
                outputs = model(X_batch)
                loss = criterion(outputs, y_batch)
                test_loss += loss.item() * X_batch.size(0)
                preds = outputs.argmax(dim=1)
                test_correct += (preds == y_batch).sum().item()
        
        train_loss /= len(train_loader.dataset)
        test_loss /= len(test_loader.dataset)
        train_acc = train_correct / len(train_loader.dataset)
        test_acc = test_correct / len(test_loader.dataset)
        
        scheduler.step(test_loss)
        
        print(f"Epoch {epoch+1}: Train loss={train_loss:.4f}, acc={train_acc:.4f} | Test loss={test_loss:.4f}, acc={test_acc:.4f}")
        
        # Сохранение лучшей модели
        if test_loss < best_test_loss:
            best_test_loss = test_loss
            epochs_no_improve = 0
            torch.save(model.state_dict(), model_save_path)
            print(f"  --> Saved best model with Test Loss: {best_test_loss:.4f}")
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience:
                print(f"Early stopping triggered after {epoch+1} epochs.")
                model.load_state_dict(torch.load(model_save_path))
                break
    
    return model

def evaluate_model_performance(model, X_test, y_test, model_name="Model"):
    """Оценка производительности модели"""
    model.eval()
    with torch.no_grad():
        X_tensor = torch.tensor(X_test, dtype=torch.float32)
        predictions, confidence, probs = model.predict_with_confidence(X_tensor)
        
        # Метрики
        accuracy = (predictions == y_test).mean()
        
        print(f"\n{model_name} Performance:")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Average Confidence: {confidence.mean():.4f}")
        print(f"Confidence Std: {confidence.std():.4f}")
        
        # Детальный отчет
        print("\nClassification Report:")
        print(classification_report(y_test, predictions))
        
        return predictions, confidence, probs

def plot_confidence_distribution(confidence1, confidence2, model1_name="Model 1", model2_name="Model 2"):
    """Визуализация распределения уверенности"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    ax1.hist(confidence1, bins=20, alpha=0.7, label=model1_name)
    ax1.set_title(f'Confidence Distribution - {model1_name}')
    ax1.set_xlabel('Confidence')
    ax1.set_ylabel('Frequency')
    ax1.legend()
    
    ax2.hist(confidence2, bins=20, alpha=0.7, label=model2_name, color='orange')
    ax2.set_title(f'Confidence Distribution - {model2_name}')
    ax2.set_xlabel('Confidence')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('confidence_distribution.png', dpi=300, bbox_inches='tight')
    plt.show()

def main():
    """Основная функция для обучения и оценки моделей"""
    print("Loading data...")
    
    # Загружаем данные
    df = pd.read_excel('подготовка обучающей выборки.xlsx')
    
    # Подготовка данных для первой модели (простая)
    print("Preparing data for Model 1...")

    preprocessor = NatashaPreprocessor()
    # texts1 = df['combo']  # Используем исходные тексты
    df['processed_text'] = df['combo'].apply(preprocessor.process_text)
    texts1 = df['processed_text']
    # label = df['наш/ не наш']
    # le = LabelEncoder()
    # target_encoded = le.fit_transform(label)

    df['label'] = df['наш/ не наш'].map({'не наш': 0, 'наш': 1})
    target_encoded = df['label']
    
    # Разделение данных
    X_train1, X_test1, y_train1, y_test1 = train_test_split(
        texts1, target_encoded, test_size=0.3, random_state=42, stratify=target_encoded
    )
    
    # Векторизация для первой модели
    # vectorizer1 = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    vectorizer1 = CountVectorizer()

    X_train_bow1 = vectorizer1.fit_transform(X_train1).toarray()
    X_test_bow1 = vectorizer1.transform(X_test1).toarray()
    
    # # Подготовка данных для второй модели (с Natasha)
    # print("Preparing data for Model 2...")
    # preprocessor = NatashaPreprocessor()
    
    # # Обрабатываем тексты с Natasha
    # df['processed_text'] = df['Организация, предоставляющая субсидию'].apply(preprocessor.process_text)
    # texts2 = df['processed_text']
    
    # # Разделение данных для второй модели
    # X_train2, X_test2, y_train2, y_test2 = train_test_split(
    #     texts2, target_encoded, test_size=0.3, random_state=42, stratify=target_encoded
    # )
    
    # # Векторизация для второй модели
    # # vectorizer2 = TfidfVectorizer(max_features=3000, ngram_range=(1, 3))
    # vectorizer2 = CountVectorizer()
    # X_train_bow2 = vectorizer2.fit_transform(X_train2).toarray()
    # X_test_bow2 = vectorizer2.transform(X_test2).toarray()
    
    # Обучение первой модели
    print("\nTraining Model 1...")
    model1 = train_improved_model(X_train_bow1, y_train1, X_test_bow1, y_test1, "model1")
    
    # # Обучение второй модели
    # print("\nTraining Model 2...")
    # model2 = train_improved_model(X_train_bow2, y_train2, X_test_bow2, y_test2, "model2")
    
    # Оценка моделей
    print("\nEvaluating models...")
    pred1, conf1, probs1 = evaluate_model_performance(model1, X_test_bow1, y_test1, "Model 1")
    # pred2, conf2, probs2 = evaluate_model_performance(model2, X_test_bow2, y_test2, "Model 2")
    
    # # Создание ансамбля
    # ensemble = ModelEnsemble(model1, model2, confidence_threshold=0.7)
    
    # # Предсказания ансамбля
    # ensemble_pred, ensemble_conf = ensemble.predict_with_ensemble_confidence(
    #     torch.tensor(X_test_bow1, dtype=torch.float32),
    #     torch.tensor(X_test_bow2, dtype=torch.float32)
    # )
    
    # # Оценка ансамбля
    # valid_mask = ensemble_pred != -1
    # if valid_mask.sum() > 0:
    #     ensemble_accuracy = (ensemble_pred[valid_mask] == y_test1[valid_mask]).mean()
    #     print(f"\nEnsemble Performance:")
    #     print(f"Accuracy (valid samples): {ensemble_accuracy:.4f}")
    #     print(f"Valid samples: {valid_mask.sum()}/{len(ensemble_pred)} ({valid_mask.sum()/len(ensemble_pred)*100:.1f}%)")
    #     print(f"Average confidence: {ensemble_conf[valid_mask].mean():.4f}")
    
    # Визуализация
    plot_confidence_distribution(conf1, conf2)
    
    print("\nTraining completed! Models saved as 'best_model1.pth'")

if __name__ == "__main__":
    main() 