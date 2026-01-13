# ml_hybrid.py
import pickle
import os
from typing import Dict, Any
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB


class MLClassifier:
    """
    Минимальный ML классификатор
    """

    def __init__(self):
        self.pipeline = Pipeline([
            ('vectorizer', CountVectorizer(
                ngram_range=(1, 2),
                max_features=50
            )),
            ('classifier', MultinomialNB())
        ])

        self.X_train = []
        self.y_train = []
        self._init_base_data()

        if self.X_train:
            self.pipeline.fit(self.X_train, self.y_train)

    def _init_base_data(self):
        """Базовые примеры для старта"""
        # Продуктивные
        self.X_train.extend([
            'chrome github com',
            'vscode python',
            'pycharm debug',
            'figma design',
            'word document'
        ])
        self.y_train.extend(['productive'] * 5)

        # Непродуктивные
        self.X_train.extend([
            'chrome youtube com',
            'game play',
            'telegram chat'
        ])
        self.y_train.extend(['unproductive'] * 3)

        # Нейтральные
        self.X_train.extend([
            'slack message',
            'notepad text',
            'explorer files'
        ])
        self.y_train.extend(['neutral'] * 3)

    def predict(self, app_name: str, window_title: str = None) -> tuple:
        """
        Предсказание ML моделью

        Returns:
            (предсказание, уверенность)
        """
        if not self.X_train:
            return 'unknown', 0.0

        # Подготовка текста
        text = self._prepare_text(app_name, window_title)

        try:
            prediction = self.pipeline.predict([text])[0]
            probabilities = self.pipeline.predict_proba([text])[0]
            confidence = probabilities.max()
            return prediction, confidence
        except:
            return 'unknown', 0.0

    def _prepare_text(self, app_name: str, window_title: str = None) -> str:
        """Подготовка текста"""
        text = f"{app_name} {window_title or ''}"
        for char in ['.', '/', ':', '-', '_']:
            text = text.replace(char, ' ')
        return text.lower()

    def learn(self, app_name: str, window_title: str, correct_label: str):
        """
        Дообучение на одном примере
        """
        text = self._prepare_text(app_name, window_title)
        self.X_train.append(text)
        self.y_train.append(correct_label)

        # Переобучаем
        try:
            self.pipeline.fit(self.X_train, self.y_train)
        except:
            pass  # Молча игнорируем ошибки в MVP

    def save(self, filepath='ml_model.pkl'):
        """Сохраняем модель"""
        try:
            with open(filepath, 'wb') as f:
                pickle.dump({
                    'X_train': self.X_train,
                    'y_train': self.y_train,
                    'pipeline': self.pipeline
                }, f)
        except:
            pass

    def load(self, filepath='ml_model.pkl'):
        """Загружаем модель"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'rb') as f:
                    data = pickle.load(f)
                    self.X_train = data['X_train']
                    self.y_train = data['y_train']
                    self.pipeline = data['pipeline']
                return True
        except:
            pass
        return False


class HybridClassifier:
    """
    Гибридный классификатор (правила + ML)
    """

    def __init__(self):
        self.ml = MLClassifier()
        self.ml.load()

    def classify(self, app_name: str, window_title: str = None) -> Dict[str, Any]:
        """
        Классификация: сначала правила (ваш существующий код),
        потом ML если правила не сработали
        """

        # ML классификация
        prediction, confidence = self.ml.predict(app_name, window_title)

        return {
            'activity_type': prediction,
            'confidence': confidence,
            'source': 'ml' if prediction != 'unknown' else 'none'
        }

    def train_on_feedback(self, app_name: str, window_title: str, correct_label: str):
        """
        Дообучение на обратной связи
        """
        self.ml.learn(app_name, window_title, correct_label)
        self.ml.save()

    def save_model(self):
        """Сохранение модели"""
        self.ml.save()


# Глобальный экземпляр
hybrid_classifier = HybridClassifier()
