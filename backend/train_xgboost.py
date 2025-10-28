"""
Training Script for XGBoost Grade Prediction Model
Trains and saves the production-ready XGBoost model
"""

import os
import sys
from xgboost_model import XGBoostGradePredictor, generate_training_data

def main():
    print("=" * 70)
    print(" XGBoost Model Training for Grade Prediction")
    print("=" * 70)
    
    # Initialize predictor
    predictor = XGBoostGradePredictor()
    
    # Generate training data (in production, replace with real data)
    print("\n[1/4] Generating training data...")
    X_train, y_train = generate_training_data(n_samples=5000)
    print(f"      ✓ Generated {len(X_train)} training samples")
    print(f"      ✓ Features: {', '.join(predictor.feature_names[:3])}... (10 total)")
    
    # Train model
    print("\n[2/4] Training XGBoost model with optimized hyperparameters...")
    print("      Parameters:")
    print("        - n_estimators: 300")
    print("        - max_depth: 6")
    print("        - learning_rate: 0.05")
    print("        - tree_method: hist (fast)")
    
    metrics = predictor.train(X_train, y_train)
    
    print(f"\n      Training Results:")
    print(f"      ✓ Accuracy: {metrics['accuracy']:.2f}%")
    print(f"      ✓ R² Score: {metrics['r2_score']:.4f}")
    print(f"      ✓ MAE: {metrics['mae']:.2f}")
    print(f"      ✓ RMSE: {metrics['rmse']:.2f}")
    print(f"      ✓ Training Time: {metrics['training_time']:.2f} seconds")
    
    # Save model
    print("\n[3/4] Saving model to disk...")
    save_path = predictor.save_model()
    file_size = os.path.getsize(save_path) / (1024 * 1024)  # MB
    print(f"      ✓ Model saved to: {save_path}")
    print(f"      ✓ File size: {file_size:.2f} MB")
    
    # Verify model works
    print("\n[4/4] Verifying model with test prediction...")
    test_student = {
        'attendance_rate': 90.0,
        'study_hours_per_week': 12.0,
        'previous_grade': 85.0,
        'assignment_completion': 92.0,
        'participation_score': 88.0,
        'quiz_average': 86.0,
        'homework_average': 89.0,
        'class_attendance': 91.0,
        'extra_credit_completed': 4.0,
        'tutoring_hours': 2.0
    }
    
    result = predictor.predict_single(test_student)
    print(f"      Test Input: attendance_rate=90%, study_hours=12h")
    print(f"      ✓ Predicted Grade: {result['predicted_grade']:.2f} ({result['grade_letter']})")
    print(f"      ✓ Confidence: {result['confidence']:.2f}%")
    print(f"      ✓ Prediction Time: {result['prediction_time_ms']:.2f}ms")
    
    # Feature importance
    print("\n[BONUS] Top 5 Most Important Features:")
    importance = predictor.get_feature_importance()
    for i, item in enumerate(importance[:5], 1):
        print(f"      {i}. {item['feature']}: {item['importance']:.2f}%")
    
    print("\n" + "=" * 70)
    print(" Model Training Complete!")
    print(" You can now use this model in your Flask API")
    print("=" * 70)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
