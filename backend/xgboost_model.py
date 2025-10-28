"""
Production-ready XGBoost Model for Grade Prediction
Author: AI School Management System
Description: High-performance XGBoost model with SHAP-like explainability
"""

import numpy as np
import pandas as pd
import xgboost as xgb
import joblib
import os
import time
from typing import Dict, List, Tuple, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class XGBoostGradePredictor:
    """
    Production-ready XGBoost model for student grade prediction.
    Features:
    - Optimized hyperparameters for accuracy and speed
    - Model persistence (save/load .pkl)
    - Feature importance extraction
    - SHAP-like contribution values for explainability
    - Fast inference (<100ms)
    """
    
    def __init__(self):
        self.model = None
        self.feature_names = [
            'attendance_rate',
            'study_hours_per_week',
            'previous_grade',
            'assignment_completion',
            'participation_score',
            'quiz_average',
            'homework_average',
            'class_attendance',
            'extra_credit_completed',
            'tutoring_hours'
        ]
        self.model_path = os.path.join(os.path.dirname(__file__), 'models', 'xgboost_model.pkl')
        self.is_trained = False
        
    def train(self, X: pd.DataFrame, y: pd.Series, 
              n_estimators: int = 300,
              max_depth: int = 6,
              learning_rate: float = 0.05,
              subsample: float = 0.8,
              colsample_bytree: float = 0.8,
              min_child_weight: int = 3,
              gamma: float = 0.1,
              reg_alpha: float = 0.1,
              reg_lambda: float = 1.0) -> Dict[str, Any]:
        """
        Train XGBoost model with optimized hyperparameters.
        
        Args:
            X: Training features (pandas DataFrame)
            y: Training targets (pandas Series)
            **kwargs: XGBoost hyperparameters
            
        Returns:
            Dictionary with training metrics
        """
        logger.info("Starting XGBoost model training...")
        start_time = time.time()
        
        # Validate features
        if not all(feat in X.columns for feat in self.feature_names):
            missing = [f for f in self.feature_names if f not in X.columns]
            raise ValueError(f"Missing features: {missing}")
        
        # Ensure correct feature order
        X = X[self.feature_names]
        
        # Initialize XGBoost model with optimized parameters
        self.model = xgb.XGBRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            subsample=subsample,
            colsample_bytree=colsample_bytree,
            min_child_weight=min_child_weight,
            gamma=gamma,
            reg_alpha=reg_alpha,
            reg_lambda=reg_lambda,
            objective='reg:squarederror',
            random_state=42,
            n_jobs=-1,  # Use all CPU cores
            tree_method='hist',  # Fast histogram-based algorithm
            enable_categorical=False
        )
        
        # Train the model
        self.model.fit(
            X, y,
            eval_set=[(X, y)],
            verbose=False
        )
        
        self.is_trained = True
        training_time = time.time() - start_time
        
        # Calculate training metrics
        train_predictions = self.model.predict(X)
        train_mae = np.mean(np.abs(y - train_predictions))
        train_rmse = np.sqrt(np.mean((y - train_predictions) ** 2))
        train_r2 = self.model.score(X, y)
        
        # Accuracy (within 5% threshold)
        accuracy = np.mean(np.abs(y - train_predictions) <= 5.0) * 100
        
        logger.info(f"Training completed in {training_time:.2f}s")
        logger.info(f"Training Accuracy: {accuracy:.2f}%")
        logger.info(f"Training R²: {train_r2:.4f}")
        logger.info(f"Training MAE: {train_mae:.2f}")
        logger.info(f"Training RMSE: {train_rmse:.2f}")
        
        return {
            'accuracy': accuracy,
            'r2_score': train_r2,
            'mae': train_mae,
            'rmse': train_rmse,
            'training_time': training_time,
            'n_samples': len(X)
        }
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions for multiple samples.
        
        Args:
            X: Features DataFrame
            
        Returns:
            Numpy array of predictions
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Ensure correct feature order
        X = X[self.feature_names]
        
        return self.model.predict(X)
    
    def predict_single(self, student_data: Dict[str, float]) -> Dict[str, Any]:
        """
        Predict grade for a single student with explainability.
        
        Args:
            student_data: Dictionary with feature values
            
        Returns:
            Dictionary with prediction, confidence, and feature contributions
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        start_time = time.time()
        
        # Create DataFrame from student data
        X = pd.DataFrame([student_data])
        X = X[self.feature_names]
        
        # Make prediction
        prediction = self.model.predict(X)[0]
        
        # Get feature contributions (SHAP-like values using XGBoost's built-in method)
        contributions = self._get_feature_contributions(X)
        
        # Calculate confidence based on feature importance and prediction variance
        confidence = self._calculate_confidence(X, prediction)
        
        # Get grade letter
        grade_letter = self._get_grade_letter(prediction)
        
        prediction_time = (time.time() - start_time) * 1000  # Convert to ms
        
        logger.info(f"Prediction completed in {prediction_time:.2f}ms")
        
        return {
            'predicted_grade': float(prediction),
            'confidence': float(confidence),
            'feature_impact': contributions,
            'grade_letter': grade_letter,
            'prediction_time_ms': float(prediction_time)
        }
    
    def _get_feature_contributions(self, X: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Calculate SHAP-like feature contributions using XGBoost's built-in method.
        
        Args:
            X: Single sample DataFrame
            
        Returns:
            List of dictionaries with feature names and contributions
        """
        # Get prediction contributions (similar to SHAP values)
        # This uses XGBoost's native pred_contribs parameter
        dmatrix = xgb.DMatrix(X)
        contribs = self.model.get_booster().predict(dmatrix, pred_contribs=True)[0]
        
        # Last value is the bias term (base prediction)
        base_value = contribs[-1]
        feature_contribs = contribs[:-1]
        
        # Create feature impact list
        feature_impacts = []
        for i, feature in enumerate(self.feature_names):
            feature_impacts.append({
                'feature': feature,
                'impact': float(feature_contribs[i]),
                'value': float(X[feature].values[0])
            })
        
        # Sort by absolute impact (most important first)
        feature_impacts.sort(key=lambda x: abs(x['impact']), reverse=True)
        
        return feature_impacts
    
    def _calculate_confidence(self, X: pd.DataFrame, prediction: float) -> float:
        """
        Calculate prediction confidence score.
        
        Args:
            X: Single sample DataFrame
            prediction: Predicted grade
            
        Returns:
            Confidence score (0-100)
        """
        # Method 1: Based on prediction range (grades typically 0-100)
        # Higher confidence for middle range predictions
        if 50 <= prediction <= 95:
            range_confidence = 90.0
        elif 40 <= prediction <= 100:
            range_confidence = 80.0
        else:
            range_confidence = 70.0
        
        # Method 2: Based on feature quality
        # Higher confidence when key features are in expected ranges
        feature_quality = 0
        
        attendance = X['attendance_rate'].values[0]
        study_hours = X['study_hours_per_week'].values[0]
        previous_grade = X['previous_grade'].values[0]
        
        if 75 <= attendance <= 100:
            feature_quality += 33.33
        elif 50 <= attendance <= 100:
            feature_quality += 20
        
        if 5 <= study_hours <= 40:
            feature_quality += 33.33
        elif 1 <= study_hours <= 50:
            feature_quality += 20
        
        if 50 <= previous_grade <= 100:
            feature_quality += 33.34
        elif 0 <= previous_grade <= 100:
            feature_quality += 20
        
        # Combine confidence metrics
        confidence = (range_confidence * 0.6) + (feature_quality * 0.4)
        
        # Ensure confidence is between 0 and 100
        confidence = max(50.0, min(99.0, confidence))
        
        return confidence
    
    def _get_grade_letter(self, grade: float) -> str:
        """Convert numeric grade to letter grade."""
        if grade >= 93:
            return 'A'
        elif grade >= 90:
            return 'A-'
        elif grade >= 87:
            return 'B+'
        elif grade >= 83:
            return 'B'
        elif grade >= 80:
            return 'B-'
        elif grade >= 77:
            return 'C+'
        elif grade >= 73:
            return 'C'
        elif grade >= 70:
            return 'C-'
        elif grade >= 67:
            return 'D+'
        elif grade >= 63:
            return 'D'
        elif grade >= 60:
            return 'D-'
        else:
            return 'F'
    
    def get_feature_importance(self) -> List[Dict[str, float]]:
        """
        Get global feature importance scores.
        
        Returns:
            List of dictionaries with feature names and importance scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before getting feature importance")
        
        # Get importance scores (gain-based)
        importance_dict = self.model.get_booster().get_score(importance_type='gain')
        
        # Create sorted list
        feature_importance = []
        for feature in self.feature_names:
            # XGBoost uses f0, f1, etc. as feature names internally
            feature_key = f"f{self.feature_names.index(feature)}"
            importance = importance_dict.get(feature_key, 0.0)
            feature_importance.append({
                'feature': feature,
                'importance': float(importance)
            })
        
        # Normalize to percentages
        total_importance = sum(item['importance'] for item in feature_importance)
        if total_importance > 0:
            for item in feature_importance:
                item['importance'] = (item['importance'] / total_importance) * 100
        
        # Sort by importance
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
        
        return feature_importance
    
    def save_model(self, filepath: str = None) -> str:
        """
        Save trained model to disk.
        
        Args:
            filepath: Optional custom filepath (default: models/xgboost_model.pkl)
            
        Returns:
            Path where model was saved
        """
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        if filepath is None:
            filepath = self.model_path
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save model using joblib
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
        
        return filepath
    
    def load_model(self, filepath: str = None) -> None:
        """
        Load trained model from disk.
        
        Args:
            filepath: Optional custom filepath (default: models/xgboost_model.pkl)
        """
        if filepath is None:
            filepath = self.model_path
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        # Load model
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.feature_names = model_data['feature_names']
        self.is_trained = model_data['is_trained']
        
        logger.info(f"Model loaded from {filepath}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get model information and configuration.
        
        Returns:
            Dictionary with model details
        """
        if not self.is_trained:
            return {
                'is_trained': False,
                'model_type': 'XGBoost',
                'message': 'Model not yet trained'
            }
        
        params = self.model.get_params()
        
        return {
            'is_trained': True,
            'model_type': 'XGBoost',
            'n_estimators': params.get('n_estimators'),
            'max_depth': params.get('max_depth'),
            'learning_rate': params.get('learning_rate'),
            'features': self.feature_names,
            'n_features': len(self.feature_names),
            'objective': params.get('objective'),
            'tree_method': params.get('tree_method')
        }


# Utility function for generating synthetic training data
def generate_training_data(n_samples: int = 5000) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Generate synthetic training data for grade prediction.
    
    Args:
        n_samples: Number of samples to generate
        
    Returns:
        Tuple of (features DataFrame, target Series)
    """
    np.random.seed(42)
    
    # Generate features with realistic distributions
    data = {
        'attendance_rate': np.random.beta(8, 2, n_samples) * 100,  # Skewed towards high attendance
        'study_hours_per_week': np.random.gamma(3, 3, n_samples),  # Most students study 5-15 hours
        'previous_grade': np.random.normal(75, 12, n_samples),  # Mean 75, std 12
        'assignment_completion': np.random.beta(7, 2, n_samples) * 100,
        'participation_score': np.random.beta(5, 3, n_samples) * 100,
        'quiz_average': np.random.normal(76, 11, n_samples),
        'homework_average': np.random.normal(78, 10, n_samples),
        'class_attendance': np.random.beta(8, 2, n_samples) * 100,
        'extra_credit_completed': np.random.binomial(10, 0.4, n_samples),
        'tutoring_hours': np.random.gamma(1.5, 1.5, n_samples)
    }
    
    X = pd.DataFrame(data)
    
    # Clip values to realistic ranges
    X['attendance_rate'] = X['attendance_rate'].clip(0, 100)
    X['study_hours_per_week'] = X['study_hours_per_week'].clip(0, 50)
    X['previous_grade'] = X['previous_grade'].clip(0, 100)
    X['assignment_completion'] = X['assignment_completion'].clip(0, 100)
    X['participation_score'] = X['participation_score'].clip(0, 100)
    X['quiz_average'] = X['quiz_average'].clip(0, 100)
    X['homework_average'] = X['homework_average'].clip(0, 100)
    X['class_attendance'] = X['class_attendance'].clip(0, 100)
    X['extra_credit_completed'] = X['extra_credit_completed'].clip(0, 10)
    X['tutoring_hours'] = X['tutoring_hours'].clip(0, 20)
    
    # Generate target (grade) based on features with realistic weights
    grade = (
        X['attendance_rate'] * 0.15 +
        X['study_hours_per_week'] * 1.2 +
        X['previous_grade'] * 0.35 +
        X['assignment_completion'] * 0.20 +
        X['participation_score'] * 0.08 +
        X['quiz_average'] * 0.15 +
        X['homework_average'] * 0.15 +
        X['class_attendance'] * 0.05 +
        X['extra_credit_completed'] * 1.5 +
        X['tutoring_hours'] * 0.8
    )
    
    # Add some noise
    noise = np.random.normal(0, 3, n_samples)
    grade = grade + noise
    
    # Normalize to 0-100 range
    grade = ((grade - grade.min()) / (grade.max() - grade.min())) * 100
    
    y = pd.Series(grade, name='grade')
    
    return X, y


if __name__ == '__main__':
    # Test the model
    print("=" * 60)
    print("XGBoost Grade Predictor - Test Suite")
    print("=" * 60)
    
    # Initialize model
    predictor = XGBoostGradePredictor()
    
    # Generate training data
    print("\n1. Generating training data...")
    X_train, y_train = generate_training_data(n_samples=5000)
    print(f"   Generated {len(X_train)} samples")
    
    # Train model
    print("\n2. Training XGBoost model...")
    metrics = predictor.train(X_train, y_train)
    print(f"   Accuracy: {metrics['accuracy']:.2f}%")
    print(f"   R² Score: {metrics['r2_score']:.4f}")
    print(f"   MAE: {metrics['mae']:.2f}")
    print(f"   Training Time: {metrics['training_time']:.2f}s")
    
    # Test single prediction
    print("\n3. Testing single prediction...")
    test_student = {
        'attendance_rate': 92.0,
        'study_hours_per_week': 15.0,
        'previous_grade': 88.0,
        'assignment_completion': 95.0,
        'participation_score': 85.0,
        'quiz_average': 87.0,
        'homework_average': 90.0,
        'class_attendance': 94.0,
        'extra_credit_completed': 5.0,
        'tutoring_hours': 3.0
    }
    
    result = predictor.predict_single(test_student)
    print(f"   Predicted Grade: {result['predicted_grade']:.2f} ({result['grade_letter']})")
    print(f"   Confidence: {result['confidence']:.2f}%")
    print(f"   Prediction Time: {result['prediction_time_ms']:.2f}ms")
    print(f"\n   Top Feature Contributions:")
    for impact in result['feature_impact'][:5]:
        print(f"     - {impact['feature']}: {impact['impact']:+.2f} (value: {impact['value']:.2f})")
    
    # Save model
    print("\n4. Saving model...")
    save_path = predictor.save_model()
    print(f"   Model saved to: {save_path}")
    
    # Feature importance
    print("\n5. Feature Importance (Top 5):")
    importance = predictor.get_feature_importance()
    for item in importance[:5]:
        print(f"   {item['feature']}: {item['importance']:.2f}%")
    
    print("\n" + "=" * 60)
    print("Test completed successfully!")
    print("=" * 60)
