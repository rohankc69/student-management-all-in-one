"""
AI Student Performance Prediction Engine
Commercial-Grade Implementation

This module implements the core prediction engine with hybrid ensemble approach
combining LSTM, Gradient Boosting, and Random Forest models.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import joblib
import json

# ML Framework Imports
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

import xgboost as xgb
import lightgbm as lgb
import shap


@dataclass
class StudentFeatures:
    """Data structure for student input features"""
    # Academic Performance
    previous_scores: List[float]
    assignment_grades: List[float]
    quiz_scores: List[float]
    cumulative_gpa: float
    class_rank_percentile: float
    
    # Attendance & Engagement
    attendance_percentage: float
    recent_attendance: float
    participation_score: float
    engagement_level: float
    
    # Study Behavior
    daily_study_time: float
    study_consistency: float
    homework_completion_rate: float
    
    # Psychological
    stress_level: float
    motivation_score: float
    confidence_level: float
    
    # Contextual
    subject_difficulty: float
    teacher_grading_pattern: float
    class_average: float
    learning_style: str
    
    # Metadata
    student_id: int
    subject_id: int
    timestamp: datetime


@dataclass
class PredictionResult:
    """Data structure for prediction output"""
    prediction_id: str
    student_id: int
    subject_id: int
    predicted_score: float
    confidence: float
    confidence_interval: Tuple[float, float]
    contributing_factors: Dict[str, float]
    recommendations: Dict[str, any]
    alerts: List[Dict[str, str]]
    model_version: str
    created_at: datetime


class FeatureEngineering:
    """Advanced feature engineering pipeline"""
    
    @staticmethod
    def create_temporal_features(scores: List[float]) -> Dict[str, float]:
        """Create time-series based features"""
        if len(scores) < 2:
            return {}
        
        scores_array = np.array(scores)
        
        features = {
            # Basic statistics
            'mean_score': np.mean(scores_array),
            'median_score': np.median(scores_array),
            'std_score': np.std(scores_array),
            'min_score': np.min(scores_array),
            'max_score': np.max(scores_array),
            'range_score': np.max(scores_array) - np.min(scores_array),
            
            # Rolling averages
            'rolling_avg_3': np.mean(scores_array[-3:]) if len(scores) >= 3 else np.mean(scores_array),
            'rolling_avg_5': np.mean(scores_array[-5:]) if len(scores) >= 5 else np.mean(scores_array),
            
            # Trend analysis
            'linear_trend': np.polyfit(range(len(scores)), scores, 1)[0] if len(scores) > 1 else 0,
            
            # Momentum
            'recent_momentum': (scores_array[-1] - scores_array[-3]) if len(scores) >= 3 else 0,
            'overall_momentum': (scores_array[-1] - scores_array[0]) / len(scores) if len(scores) > 1 else 0,
            
            # Volatility
            'score_volatility': np.std(np.diff(scores_array)) if len(scores) > 1 else 0,
            
            # Exponential moving average
            'ema_score': FeatureEngineering._exponential_moving_average(scores_array),
            
            # Learning velocity (rate of improvement)
            'learning_velocity': FeatureEngineering._calculate_learning_velocity(scores_array),
        }
        
        return features
    
    @staticmethod
    def _exponential_moving_average(scores: np.ndarray, alpha: float = 0.3) -> float:
        """Calculate exponential moving average"""
        ema = scores[0]
        for score in scores[1:]:
            ema = alpha * score + (1 - alpha) * ema
        return ema
    
    @staticmethod
    def _calculate_learning_velocity(scores: np.ndarray) -> float:
        """Calculate rate of learning improvement"""
        if len(scores) < 2:
            return 0.0
        
        # Fit polynomial to detect acceleration
        x = np.arange(len(scores))
        coeffs = np.polyfit(x, scores, 2)
        
        # Second derivative indicates acceleration
        acceleration = 2 * coeffs[0]
        return acceleration
    
    @staticmethod
    def create_interaction_features(features: StudentFeatures) -> Dict[str, float]:
        """Create feature interactions that capture complex relationships"""
        interactions = {
            # Study effectiveness
            'study_effectiveness': features.daily_study_time * features.study_consistency,
            
            # Engagement impact
            'engagement_x_attendance': features.engagement_level * features.attendance_percentage / 100,
            
            # Preparation quality
            'preparation_score': features.homework_completion_rate * features.daily_study_time,
            
            # Mental state impact
            'mental_readiness': (10 - features.stress_level) * features.motivation_score / 10,
            
            # Subject-adjusted performance
            'difficulty_adjusted_effort': features.daily_study_time * features.subject_difficulty,
            
            # Consistency factor
            'consistency_factor': features.study_consistency * features.homework_completion_rate / 100,
            
            # Engagement efficiency
            'engagement_efficiency': features.engagement_level * features.participation_score / 10,
        }
        
        return interactions
    
    @staticmethod
    def encode_categorical_features(learning_style: str) -> Dict[str, int]:
        """One-hot encode learning style"""
        styles = ['visual', 'auditory', 'kinesthetic', 'reading', 'mixed']
        encoding = {f'learning_style_{style}': 0 for style in styles}
        
        if learning_style.lower() in styles:
            encoding[f'learning_style_{learning_style.lower()}'] = 1
        
        return encoding


class LSTMPredictor:
    """LSTM Network for temporal sequence prediction"""
    
    def __init__(self, sequence_length: int = 10, n_features: int = 35):
        self.sequence_length = sequence_length
        self.n_features = n_features
        self.model = None
        self.scaler = MinMaxScaler()
        
    def build_model(self):
        """Build LSTM architecture"""
        model = Sequential([
            LSTM(128, return_sequences=True, input_shape=(self.sequence_length, self.n_features)),
            Dropout(0.3),
            LSTM(64, return_sequences=False),
            Dropout(0.3),
            Dense(32, activation='relu'),
            Dropout(0.2),
            Dense(1, activation='linear')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='huber',  # Robust to outliers
            metrics=['mae', 'mse']
        )
        
        self.model = model
        return model
    
    def prepare_sequences(self, data: np.ndarray, target: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare time-series sequences for LSTM"""
        X, y = [], []
        
        for i in range(len(data) - self.sequence_length):
            X.append(data[i:i + self.sequence_length])
            y.append(target[i + self.sequence_length])
        
        return np.array(X), np.array(y)
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray, y_val: np.ndarray,
              epochs: int = 100, batch_size: int = 32):
        """Train LSTM model"""
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train.reshape(-1, self.n_features))
        X_train_scaled = X_train_scaled.reshape(-1, self.sequence_length, self.n_features)
        
        X_val_scaled = self.scaler.transform(X_val.reshape(-1, self.n_features))
        X_val_scaled = X_val_scaled.reshape(-1, self.sequence_length, self.n_features)
        
        # Callbacks
        early_stopping = EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True
        )
        
        checkpoint = ModelCheckpoint(
            'models/lstm_best.h5',
            monitor='val_mae',
            save_best_only=True
        )
        
        # Train
        history = self.model.fit(
            X_train_scaled, y_train,
            validation_data=(X_val_scaled, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stopping, checkpoint],
            verbose=1
        )
        
        return history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        X_scaled = self.scaler.transform(X.reshape(-1, self.n_features))
        X_scaled = X_scaled.reshape(-1, self.sequence_length, self.n_features)
        return self.model.predict(X_scaled, verbose=0)


class GradientBoostingPredictor:
    """Gradient Boosting for feature interactions"""
    
    def __init__(self, framework: str = 'xgboost'):
        self.framework = framework
        self.model = None
        self.scaler = StandardScaler()
        
    def build_model(self):
        """Build gradient boosting model"""
        if self.framework == 'xgboost':
            self.model = xgb.XGBRegressor(
                n_estimators=1000,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                min_child_weight=3,
                gamma=0.1,
                reg_alpha=0.1,
                reg_lambda=1.0,
                random_state=42
            )
        elif self.framework == 'lightgbm':
            self.model = lgb.LGBMRegressor(
                n_estimators=1000,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                min_child_weight=3,
                random_state=42
            )
        else:
            self.model = GradientBoostingRegressor(
                n_estimators=500,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                random_state=42
            )
        
        return self.model
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray,
              X_val: np.ndarray, y_val: np.ndarray):
        """Train gradient boosting model"""
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Train with early stopping
        if self.framework in ['xgboost', 'lightgbm']:
            self.model.fit(
                X_train_scaled, y_train,
                eval_set=[(X_val_scaled, y_val)],
                early_stopping_rounds=50,
                verbose=50
            )
        else:
            self.model.fit(X_train_scaled, y_train)
        
        return self.model
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        if hasattr(self.model, 'feature_importances_'):
            return dict(enumerate(self.model.feature_importances_))
        return {}


class RandomForestPredictor:
    """Random Forest baseline model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        
    def build_model(self):
        """Build random forest model"""
        self.model = RandomForestRegressor(
            n_estimators=300,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=4,
            max_features='sqrt',
            bootstrap=True,
            random_state=42,
            n_jobs=-1
        )
        return self.model
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray):
        """Train random forest model"""
        X_train_scaled = self.scaler.fit_transform(X_train)
        self.model.fit(X_train_scaled, y_train)
        return self.model
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)


class EnsembleMetaLearner:
    """Meta-learner to combine predictions from multiple models"""
    
    def __init__(self):
        self.meta_model = None
        self.weights = None
        
    def build_model(self):
        """Build meta-learning model"""
        from sklearn.linear_model import Ridge
        self.meta_model = Ridge(alpha=1.0)
        return self.meta_model
    
    def train(self, predictions: np.ndarray, y_true: np.ndarray):
        """
        Train meta-learner on base model predictions
        predictions: shape (n_samples, n_models)
        """
        self.meta_model.fit(predictions, y_true)
        self.weights = self.meta_model.coef_
        return self.meta_model
    
    def predict(self, predictions: np.ndarray) -> np.ndarray:
        """Combine predictions using learned weights"""
        return self.meta_model.predict(predictions)
    
    def get_model_weights(self) -> Dict[str, float]:
        """Get learned weights for each base model"""
        if self.weights is not None:
            return {
                'lstm': self.weights[0],
                'gradient_boosting': self.weights[1],
                'random_forest': self.weights[2]
            }
        return {}


class PredictionEngine:
    """
    Main prediction engine combining all models
    """
    
    def __init__(self, model_version: str = "v2.1.0"):
        self.model_version = model_version
        
        # Initialize models
        self.lstm = LSTMPredictor()
        self.gbm = GradientBoostingPredictor(framework='xgboost')
        self.rf = RandomForestPredictor()
        self.ensemble = EnsembleMetaLearner()
        
        # Feature engineering
        self.feature_engineer = FeatureEngineering()
        
        # SHAP explainer
        self.explainer = None
        
        # Model loaded flag
        self.is_trained = False
    
    def prepare_features(self, student_data: StudentFeatures) -> np.ndarray:
        """Convert StudentFeatures to feature vector"""
        
        # Temporal features from scores
        temporal_features = self.feature_engineer.create_temporal_features(
            student_data.previous_scores
        )
        
        # Interaction features
        interaction_features = self.feature_engineer.create_interaction_features(
            student_data
        )
        
        # Categorical encoding
        learning_style_features = self.feature_engineer.encode_categorical_features(
            student_data.learning_style
        )
        
        # Combine all features
        feature_dict = {
            # Base features
            'cumulative_gpa': student_data.cumulative_gpa,
            'class_rank_percentile': student_data.class_rank_percentile,
            'attendance_percentage': student_data.attendance_percentage,
            'recent_attendance': student_data.recent_attendance,
            'participation_score': student_data.participation_score,
            'engagement_level': student_data.engagement_level,
            'daily_study_time': student_data.daily_study_time,
            'study_consistency': student_data.study_consistency,
            'homework_completion_rate': student_data.homework_completion_rate,
            'stress_level': student_data.stress_level,
            'motivation_score': student_data.motivation_score,
            'confidence_level': student_data.confidence_level,
            'subject_difficulty': student_data.subject_difficulty,
            'teacher_grading_pattern': student_data.teacher_grading_pattern,
            'class_average': student_data.class_average,
        }
        
        # Add engineered features
        feature_dict.update(temporal_features)
        feature_dict.update(interaction_features)
        feature_dict.update(learning_style_features)
        
        # Convert to array (maintain consistent order)
        feature_vector = np.array(list(feature_dict.values()))
        
        return feature_vector
    
    def train_models(self, X_train, y_train, X_val, y_val):
        """Train all models in the ensemble"""
        
        print("Training LSTM...")
        self.lstm.build_model()
        self.lstm.train(X_train, y_train, X_val, y_val)
        
        print("\nTraining Gradient Boosting...")
        self.gbm.build_model()
        self.gbm.train(X_train, y_train, X_val, y_val)
        
        print("\nTraining Random Forest...")
        self.rf.build_model()
        self.rf.train(X_train, y_train)
        
        # Get base model predictions on validation set
        lstm_preds = self.lstm.predict(X_val).flatten()
        gbm_preds = self.gbm.predict(X_val)
        rf_preds = self.rf.predict(X_val)
        
        # Stack predictions
        meta_features = np.column_stack([lstm_preds, gbm_preds, rf_preds])
        
        print("\nTraining Ensemble Meta-Learner...")
        self.ensemble.build_model()
        self.ensemble.train(meta_features, y_val)
        
        print("\nModel weights:")
        print(self.ensemble.get_model_weights())
        
        # Initialize SHAP explainer
        self.explainer = shap.TreeExplainer(self.gbm.model)
        
        self.is_trained = True
        print("\n✓ All models trained successfully!")
    
    def predict(self, student_data: StudentFeatures) -> PredictionResult:
        """
        Make prediction for a single student
        """
        
        if not self.is_trained:
            raise ValueError("Models not trained. Call train_models() first.")
        
        # Prepare features
        features = self.prepare_features(student_data)
        features = features.reshape(1, -1)
        
        # Get predictions from each model
        lstm_pred = self.lstm.predict(features)[0][0]
        gbm_pred = self.gbm.predict(features)[0]
        rf_pred = self.rf.predict(features)[0]
        
        # Ensemble prediction
        base_predictions = np.array([[lstm_pred, gbm_pred, rf_pred]])
        final_prediction = self.ensemble.predict(base_predictions)[0]
        
        # Calculate confidence
        predictions_array = np.array([lstm_pred, gbm_pred, rf_pred])
        ensemble_variance = np.var(predictions_array)
        max_variance = 100  # Maximum expected variance
        confidence = max(0.0, min(1.0, 1 - (ensemble_variance / max_variance)))
        
        # Calculate confidence interval
        std_error = np.std(predictions_array)
        z_score = 1.96  # 95% confidence
        ci_lower = final_prediction - z_score * std_error
        ci_upper = final_prediction + z_score * std_error
        
        # Get SHAP explanations
        shap_values = self.explainer.shap_values(features)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            student_data, final_prediction, shap_values
        )
        
        # Generate alerts
        alerts = self._generate_alerts(student_data, final_prediction)
        
        # Create result
        result = PredictionResult(
            prediction_id=f"pred_{student_data.student_id}_{int(datetime.now().timestamp())}",
            student_id=student_data.student_id,
            subject_id=student_data.subject_id,
            predicted_score=float(final_prediction),
            confidence=float(confidence),
            confidence_interval=(float(ci_lower), float(ci_upper)),
            contributing_factors=self._extract_top_factors(shap_values, features),
            recommendations=recommendations,
            alerts=alerts,
            model_version=self.model_version,
            created_at=datetime.now()
        )
        
        return result
    
    def _extract_top_factors(self, shap_values: np.ndarray, features: np.ndarray, 
                            top_n: int = 5) -> Dict[str, float]:
        """Extract top contributing factors from SHAP values"""
        
        # Get absolute SHAP values
        abs_shap = np.abs(shap_values[0])
        
        # Get top indices
        top_indices = np.argsort(abs_shap)[-top_n:][::-1]
        
        # Feature names (simplified for demo)
        feature_names = [f"feature_{i}" for i in range(len(features[0]))]
        
        factors = {}
        for idx in top_indices:
            factors[feature_names[idx]] = float(shap_values[0][idx])
        
        return factors
    
    def _generate_recommendations(self, student_data: StudentFeatures, 
                                 predicted_score: float,
                                 shap_values: np.ndarray) -> Dict[str, any]:
        """Generate personalized study recommendations"""
        
        recommendations = {
            'study_hours': 8.0,  # Base recommendation
            'focus_areas': [],
            'study_method': '',
            'priority': 'medium'
        }
        
        # Adjust based on predicted score
        if predicted_score < 70:
            recommendations['study_hours'] = 12.0
            recommendations['priority'] = 'high'
            recommendations['focus_areas'].append('Core concepts review')
            recommendations['focus_areas'].append('Additional tutoring recommended')
        elif predicted_score < 85:
            recommendations['study_hours'] = 10.0
            recommendations['priority'] = 'medium'
            recommendations['focus_areas'].append('Practice problems')
        else:
            recommendations['study_hours'] = 6.0
            recommendations['priority'] = 'low'
            recommendations['focus_areas'].append('Challenge problems')
        
        # Learning style adaptation
        if student_data.learning_style == 'visual':
            recommendations['study_method'] = 'Use diagrams, charts, and video tutorials'
        elif student_data.learning_style == 'auditory':
            recommendations['study_method'] = 'Listen to lectures, discuss with peers'
        elif student_data.learning_style == 'kinesthetic':
            recommendations['study_method'] = 'Hands-on practice, lab work'
        else:
            recommendations['study_method'] = 'Mixed approach with varied materials'
        
        # Check engagement
        if student_data.engagement_level < 5.0:
            recommendations['focus_areas'].append('Increase class participation')
        
        # Check study consistency
        if student_data.study_consistency < 6.0:
            recommendations['focus_areas'].append('Establish regular study schedule')
        
        return recommendations
    
    def _generate_alerts(self, student_data: StudentFeatures, 
                        predicted_score: float) -> List[Dict[str, str]]:
        """Generate alerts for concerning patterns"""
        
        alerts = []
        
        # Performance decline
        if len(student_data.previous_scores) >= 3:
            recent_avg = np.mean(student_data.previous_scores[-3:])
            historical_avg = np.mean(student_data.previous_scores)
            
            if recent_avg < historical_avg - 5:
                alerts.append({
                    'type': 'performance_decline',
                    'severity': 'medium',
                    'message': f'Recent scores down {historical_avg - recent_avg:.1f} points',
                    'recommendation': 'Schedule meeting with teacher'
                })
        
        # Low engagement
        if student_data.engagement_level < 4.0:
            alerts.append({
                'type': 'low_engagement',
                'severity': 'high',
                'message': 'Very low engagement detected',
                'recommendation': 'Counselor intervention recommended'
            })
        
        # Attendance issues
        if student_data.attendance_percentage < 85:
            alerts.append({
                'type': 'attendance_concern',
                'severity': 'high',
                'message': f'Attendance at {student_data.attendance_percentage:.1f}%',
                'recommendation': 'Address attendance issues immediately'
            })
        
        # High stress
        if student_data.stress_level > 7.5:
            alerts.append({
                'type': 'high_stress',
                'severity': 'medium',
                'message': 'High stress level reported',
                'recommendation': 'Consider workload reduction or counseling'
            })
        
        # Predicted failure
        if predicted_score < 60:
            alerts.append({
                'type': 'failure_risk',
                'severity': 'critical',
                'message': f'Predicted score: {predicted_score:.1f} (failing)',
                'recommendation': 'Immediate intervention required'
            })
        
        return alerts
    
    def save_models(self, path: str = 'models/'):
        """Save all trained models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        # Save LSTM
        self.lstm.model.save(f'{path}lstm_model.h5')
        joblib.dump(self.lstm.scaler, f'{path}lstm_scaler.pkl')
        
        # Save GBM
        self.gbm.model.save_model(f'{path}gbm_model.json')
        joblib.dump(self.gbm.scaler, f'{path}gbm_scaler.pkl')
        
        # Save RF
        joblib.dump(self.rf.model, f'{path}rf_model.pkl')
        joblib.dump(self.rf.scaler, f'{path}rf_scaler.pkl')
        
        # Save Ensemble
        joblib.dump(self.ensemble.meta_model, f'{path}ensemble_model.pkl')
        
        print(f"✓ Models saved to {path}")
    
    def load_models(self, path: str = 'models/'):
        """Load trained models"""
        
        # Load LSTM
        self.lstm.model = load_model(f'{path}lstm_model.h5')
        self.lstm.scaler = joblib.load(f'{path}lstm_scaler.pkl')
        
        # Load GBM
        self.gbm.model = xgb.XGBRegressor()
        self.gbm.model.load_model(f'{path}gbm_model.json')
        self.gbm.scaler = joblib.load(f'{path}gbm_scaler.pkl')
        
        # Load RF
        self.rf.model = joblib.load(f'{path}rf_model.pkl')
        self.rf.scaler = joblib.load(f'{path}rf_scaler.pkl')
        
        # Load Ensemble
        self.ensemble.meta_model = joblib.load(f'{path}ensemble_model.pkl')
        
        # Initialize SHAP
        self.explainer = shap.TreeExplainer(self.gbm.model)
        
        self.is_trained = True
        print(f"✓ Models loaded from {path}")


# Example usage
if __name__ == "__main__":
    
    # Create sample student data
    sample_student = StudentFeatures(
        previous_scores=[85, 88, 82, 90, 87, 89, 86, 91, 88, 87],
        assignment_grades=[90, 85, 88, 92],
        quiz_scores=[78, 85, 88],
        cumulative_gpa=3.45,
        class_rank_percentile=72.5,
        attendance_percentage=92.5,
        recent_attendance=95.0,
        participation_score=8.5,
        engagement_level=7.8,
        daily_study_time=3.5,
        study_consistency=8.2,
        homework_completion_rate=95.0,
        stress_level=5.5,
        motivation_score=8.0,
        confidence_level=7.5,
        subject_difficulty=7.0,
        teacher_grading_pattern=82.5,
        class_average=81.3,
        learning_style='visual',
        student_id=12345,
        subject_id=101,
        timestamp=datetime.now()
    )
    
    # Initialize prediction engine
    engine = PredictionEngine(model_version="v2.1.0")
    
    # Note: In production, you would train the models first:
    # engine.train_models(X_train, y_train, X_val, y_val)
    # engine.save_models()
    
    # For demo, we'll show the structure
    print("="*60)
    print("AI Student Performance Prediction Engine")
    print("="*60)
    print(f"\nStudent ID: {sample_student.student_id}")
    print(f"Subject ID: {sample_student.subject_id}")
    print(f"\nRecent Scores: {sample_student.previous_scores[-5:]}")
    print(f"Current GPA: {sample_student.cumulative_gpa}")
    print(f"Attendance: {sample_student.attendance_percentage}%")
    print(f"Study Time: {sample_student.daily_study_time} hrs/day")
    print(f"Engagement: {sample_student.engagement_level}/10")
    
    print("\n" + "="*60)
    print("Feature Engineering Pipeline:")
    print("="*60)
    
    # Demonstrate feature engineering
    features = engine.prepare_features(sample_student)
    print(f"\nTotal Features Generated: {len(features)}")
    print(f"Feature Vector Shape: {features.shape}")
    
    # Show temporal features
    temporal = FeatureEngineering.create_temporal_features(sample_student.previous_scores)
    print(f"\nTemporal Features:")
    for key, value in list(temporal.items())[:5]:
        print(f"  {key}: {value:.2f}")
    
    # Show interaction features
    interactions = FeatureEngineering.create_interaction_features(sample_student)
    print(f"\nInteraction Features:")
    for key, value in interactions.items():
        print(f"  {key}: {value:.2f}")
    
    print("\n" + "="*60)
    print("✓ Prediction engine initialized successfully!")
    print("="*60)
    
    print("\n📝 Next Steps:")
    print("1. Collect training data from historical student records")
    print("2. Train models using: engine.train_models(X_train, y_train, X_val, y_val)")
    print("3. Save trained models: engine.save_models()")
    print("4. Make predictions: result = engine.predict(student_data)")
    print("5. Deploy via Django REST API")
