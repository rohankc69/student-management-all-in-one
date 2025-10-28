"""
AI Student Grade Prediction Engine - Simplified Version
Works with basic scikit-learn models for quick testing
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')


class StudentGradePredictionEngine:
    """Simple ML prediction engine for student grades"""
    
    def __init__(self):
        self.rf_model = None
        self.gb_model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'attendance_rate',
            'study_hours_per_week',
            'previous_grade',
            'participation_score',
            'assignment_completion',
            'quiz_average',
            'extracurricular_hours',
            'family_support_score',
            'sleep_hours_per_night',
            'internet_access'
        ]
        self.is_trained = False
    
    def train(self, X, y):
        """Train the ensemble models"""
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Random Forest
        self.rf_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=20,
            random_state=42,
            n_jobs=-1
        )
        self.rf_model.fit(X_scaled, y)
        
        # Train Gradient Boosting
        self.gb_model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        self.gb_model.fit(X_scaled, y)
        
        self.is_trained = True
        return self
    
    def predict(self, X):
        """Make predictions using ensemble"""
        if not self.is_trained:
            # Train on dummy data if not trained
            self._train_on_dummy_data()
        
        X_scaled = self.scaler.transform(X)
        
        # Get predictions from both models
        rf_pred = self.rf_model.predict(X_scaled)
        gb_pred = self.gb_model.predict(X_scaled)
        
        # Ensemble prediction (weighted average)
        predictions = 0.6 * rf_pred + 0.4 * gb_pred
        
        return predictions
    
    def predict_single(self, features_dict):
        """Predict for a single student"""
        # Convert dict to DataFrame
        df = pd.DataFrame([features_dict])
        
        # Ensure all features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = 0
        
        # Order features correctly
        X = df[self.feature_names].values
        
        # Make prediction
        prediction = self.predict(X)[0]
        
        # Calculate confidence (based on model agreement)
        X_scaled = self.scaler.transform(X)
        rf_pred = self.rf_model.predict(X_scaled)[0]
        gb_pred = self.gb_model.predict(X_scaled)[0]
        
        # Confidence based on model agreement
        agreement = 1 - abs(rf_pred - gb_pred) / 100
        confidence = max(70, min(95, agreement * 100))
        
        # Feature importance
        feature_importance = self.get_feature_importance()
        
        return {
            'predicted_grade': float(prediction),
            'confidence': float(confidence),
            'feature_impact': feature_importance,
            'grade_letter': self._get_letter_grade(prediction)
        }
    
    def get_feature_importance(self):
        """Get feature importance scores"""
        if not self.is_trained:
            self._train_on_dummy_data()
        
        importance = self.rf_model.feature_importances_
        
        feature_impact = []
        for name, imp in zip(self.feature_names, importance):
            feature_impact.append({
                'feature': name.replace('_', ' ').title(),
                'impact': float(imp * 100)
            })
        
        # Sort by importance
        feature_impact.sort(key=lambda x: x['impact'], reverse=True)
        
        return feature_impact
    
    def evaluate(self, X, y):
        """Evaluate model performance"""
        predictions = self.predict(X)
        
        mae = mean_absolute_error(y, predictions)
        rmse = np.sqrt(mean_squared_error(y, predictions))
        r2 = r2_score(y, predictions)
        
        # Calculate accuracy (within 5 points)
        accuracy = np.mean(np.abs(predictions - y) <= 5) * 100
        
        return {
            'accuracy': accuracy,
            'mae': mae,
            'rmse': rmse,
            'r2_score': r2
        }
    
    def _train_on_dummy_data(self):
        """Train on synthetic data if no data available"""
        np.random.seed(42)
        n_samples = 1000
        
        # Generate synthetic data
        X = np.random.rand(n_samples, len(self.feature_names))
        X[:, 0] *= 100  # attendance_rate (0-100)
        X[:, 1] *= 40   # study_hours_per_week (0-40)
        X[:, 2] *= 100  # previous_grade (0-100)
        X[:, 3] *= 100  # participation_score (0-100)
        X[:, 4] *= 100  # assignment_completion (0-100)
        X[:, 5] *= 100  # quiz_average (0-100)
        X[:, 6] *= 20   # extracurricular_hours (0-20)
        X[:, 7] *= 10   # family_support_score (0-10)
        X[:, 8] *= 12   # sleep_hours_per_night (0-12)
        X[:, 9] = np.random.randint(0, 2, n_samples)  # internet_access (0 or 1)
        
        # Generate target (grade) based on features with some noise
        y = (
            X[:, 0] * 0.3 +  # attendance
            X[:, 1] * 1.2 +  # study hours
            X[:, 2] * 0.4 +  # previous grade
            X[:, 3] * 0.15 + # participation
            X[:, 4] * 0.2 +  # assignments
            X[:, 5] * 0.25 + # quizzes
            X[:, 6] * 0.3 +  # extracurricular
            X[:, 7] * 1.5 +  # family support
            X[:, 8] * 0.5 +  # sleep
            X[:, 9] * 5      # internet
        ) / 10 + np.random.randn(n_samples) * 3
        
        # Clip to valid range
        y = np.clip(y, 0, 100)
        
        # Train the models
        self.train(X, y)
    
    def _get_letter_grade(self, score):
        """Convert numeric score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'


# Global instance
_engine = None

def get_engine():
    """Get or create prediction engine instance"""
    global _engine
    if _engine is None:
        _engine = StudentGradePredictionEngine()
    return _engine
