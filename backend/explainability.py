"""
Model Explainability & Teacher Trust Module
============================================

Provides interpretable explanations for ML predictions to build trust
with teachers, students, and parents.

Features:
- SHAP (SHapley Additive exPlanations) for local explanations
- Plain-language explanations
- Confidence bands
- Actionable recommendations
- No automatic decisions (human-in-the-loop)

Compliance: FERPA (Right to Explanation), GDPR (Right to Explanation)
"""

from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import logging

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


# ============================================================================
# CONFIDENCE LEVELS
# ============================================================================

class ConfidenceLevel(Enum):
    """Confidence levels for predictions."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class ConfidenceBand:
    """Confidence band for a prediction."""
    level: ConfidenceLevel
    lower_bound: float
    upper_bound: float
    uncertainty: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'level': self.level.value,
            'lower_bound': round(self.lower_bound, 2),
            'upper_bound': round(self.upper_bound, 2),
            'uncertainty': round(self.uncertainty, 2)
        }


# ============================================================================
# SHAP-BASED EXPLANATIONS
# ============================================================================

class SHAPExplainer:
    """
    Generate local explanations using SHAP values.
    """
    
    def __init__(self, model: Any, background_data: Optional[pd.DataFrame] = None):
        """
        Initialize SHAP explainer.
        
        Args:
            model: Trained ML model
            background_data: Background dataset for SHAP (optional)
        """
        self.model = model
        self.background_data = background_data
        self._explainer = None
        
    def _initialize_explainer(self):
        """Lazy initialization of SHAP explainer."""
        if self._explainer is not None:
            return
        
        try:
            import shap
            
            # Choose appropriate explainer based on model type
            model_type = type(self.model).__name__
            
            if 'XGB' in model_type or 'LightGBM' in model_type:
                # Tree explainer for gradient boosting
                self._explainer = shap.TreeExplainer(self.model)
            elif hasattr(self.model, 'predict_proba'):
                # Kernel explainer for other models
                if self.background_data is not None:
                    background = shap.sample(self.background_data, 100)
                    self._explainer = shap.KernelExplainer(
                        self.model.predict_proba,
                        background
                    )
                else:
                    logger.warning("No background data provided for KernelExplainer")
                    self._explainer = None
            else:
                # Linear explainer for linear models
                self._explainer = shap.LinearExplainer(
                    self.model,
                    self.background_data
                )
                
        except ImportError:
            logger.error("SHAP not installed. Run: pip install shap")
            self._explainer = None
        except Exception as e:
            logger.error(f"Failed to initialize SHAP explainer: {e}")
            self._explainer = None
    
    def explain_prediction(
        self,
        features: pd.DataFrame,
        feature_names: Optional[List[str]] = None,
        top_k: int = 3
    ) -> Dict[str, float]:
        """
        Generate SHAP-based explanation for a single prediction.
        
        Args:
            features: Feature values for the instance
            feature_names: Names of features (optional)
            top_k: Number of top features to return
            
        Returns:
            Dict mapping feature names to importance scores
        """
        self._initialize_explainer()
        
        if self._explainer is None:
            # Fallback to feature importances if SHAP unavailable
            return self._fallback_explanation(features, feature_names, top_k)
        
        try:
            import shap
            
            # Calculate SHAP values
            shap_values = self._explainer.shap_values(features)
            
            # Handle multi-output models
            if isinstance(shap_values, list):
                shap_values = shap_values[0]
            
            # Get feature names
            if feature_names is None:
                feature_names = features.columns.tolist() if isinstance(features, pd.DataFrame) else \
                               [f"feature_{i}" for i in range(len(shap_values[0]))]
            
            # Get absolute importance and sort
            if len(shap_values.shape) == 1:
                importances = np.abs(shap_values)
            else:
                importances = np.abs(shap_values[0])
            
            top_indices = np.argsort(importances)[-top_k:][::-1]
            
            explanation = {
                feature_names[i]: float(shap_values[0][i] if len(shap_values.shape) > 1 else shap_values[i])
                for i in top_indices
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"SHAP explanation failed: {e}")
            return self._fallback_explanation(features, feature_names, top_k)
    
    def _fallback_explanation(
        self,
        features: pd.DataFrame,
        feature_names: Optional[List[str]] = None,
        top_k: int = 3
    ) -> Dict[str, float]:
        """Fallback explanation using feature importances."""
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            if feature_names is None:
                feature_names = features.columns.tolist() if isinstance(features, pd.DataFrame) else \
                               [f"feature_{i}" for i in range(len(importances))]
            
            top_indices = np.argsort(importances)[-top_k:][::-1]
            return {feature_names[i]: float(importances[i]) for i in top_indices}
        else:
            logger.warning("No explanation method available")
            return {}


# ============================================================================
# PLAIN-LANGUAGE EXPLANATIONS
# ============================================================================

class PlainLanguageExplainer:
    """
    Converts technical explanations into plain language for educators and parents.
    """
    
    # Feature name mappings
    FEATURE_LABELS = {
        'attendance_rate': 'Attendance Rate',
        'missing_hw_30d': 'Missing Homework (Last 30 Days)',
        'quiz_avg_60d': 'Quiz Average (Last 60 Days)',
        'lms_minutes_14d': 'Online Learning Time (Last 14 Days)',
        'prior_grade_avg': 'Previous Grade Average',
        'class_size': 'Class Size',
        'subject': 'Subject',
        'term': 'Term',
        'participation_score': 'Class Participation',
        'late_submissions': 'Late Submissions',
        'peer_interaction': 'Peer Interaction Score'
    }
    
    # Impact descriptions
    IMPACT_POSITIVE = [
        "is helping improve the prediction",
        "has a positive effect on the forecast",
        "is contributing to a higher predicted grade",
        "shows strong positive influence"
    ]
    
    IMPACT_NEGATIVE = [
        "is bringing down the prediction",
        "has a negative effect on the forecast",
        "is contributing to a lower predicted grade",
        "shows concerning influence"
    ]
    
    @classmethod
    def explain_to_teacher(
        cls,
        prediction: float,
        confidence: ConfidenceBand,
        top_factors: Dict[str, float],
        student_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate teacher-facing explanation.
        
        Args:
            prediction: Predicted grade
            confidence: Confidence band
            top_factors: Top contributing factors with SHAP values
            student_name: Student name (optional, for personalization)
            
        Returns:
            Structured explanation for teachers
        """
        student_ref = student_name if student_name else "This student"
        
        # Main prediction text
        prediction_text = (
            f"{student_ref} is predicted to score approximately "
            f"{round(prediction, 1)}% (range: {confidence.lower_bound:.1f}% - {confidence.upper_bound:.1f}%)."
        )
        
        # Confidence description
        confidence_text = cls._describe_confidence(confidence.level)
        
        # Factor explanations
        factors = []
        for i, (feature, importance) in enumerate(top_factors.items()):
            factor_label = cls.FEATURE_LABELS.get(feature, feature.replace('_', ' ').title())
            impact_dir = "positive" if importance > 0 else "negative"
            impact_desc = np.random.choice(cls.IMPACT_POSITIVE if importance > 0 else cls.IMPACT_NEGATIVE)
            
            factors.append({
                'rank': i + 1,
                'factor': factor_label,
                'impact': impact_dir,
                'description': f"{factor_label} {impact_desc}",
                'importance_score': abs(importance)
            })
        
        # Suggested actions
        actions = cls._suggest_actions(top_factors)
        
        return {
            'summary': prediction_text,
            'confidence': confidence_text,
            'confidence_level': confidence.level.value,
            'top_factors': factors,
            'suggested_actions': actions,
            'important_note': "This is a prediction, not a guarantee. Please use your professional judgment."
        }
    
    @classmethod
    def explain_to_student(
        cls,
        prediction: float,
        confidence: ConfidenceBand,
        top_factors: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Generate student-facing explanation (age-appropriate).
        
        Args:
            prediction: Predicted grade
            confidence: Confidence band
            top_factors: Top contributing factors
            
        Returns:
            Student-friendly explanation
        """
        # Simplified language
        prediction_text = (
            f"Based on your current performance, you're on track to score around "
            f"{round(prediction, 1)}% in this course."
        )
        
        # Confidence in student terms
        if confidence.level == ConfidenceLevel.HIGH:
            confidence_text = "We're pretty confident about this prediction."
        elif confidence.level == ConfidenceLevel.MEDIUM:
            confidence_text = "This prediction has moderate confidence - there's room for change!"
        else:
            confidence_text = "This is a rough estimate - your grade could vary quite a bit."
        
        # Simplify factors
        factors = []
        for feature, importance in top_factors.items():
            factor_label = cls.FEATURE_LABELS.get(feature, feature.replace('_', ' ').title())
            if importance > 0:
                desc = f"Your {factor_label.lower()} is helping your grade"
            else:
                desc = f"Your {factor_label.lower()} could use improvement"
            
            factors.append({
                'factor': factor_label,
                'description': desc
            })
        
        # Student-focused actions
        actions = cls._suggest_student_actions(top_factors)
        
        return {
            'summary': prediction_text,
            'confidence': confidence_text,
            'what_matters_most': factors,
            'what_you_can_do': actions,
            'remember': "This is just a prediction. You have the power to improve your grade!"
        }
    
    @classmethod
    def explain_to_parent(
        cls,
        prediction: float,
        confidence: ConfidenceBand,
        top_factors: Dict[str, float],
        student_name: str
    ) -> Dict[str, Any]:
        """
        Generate parent-facing explanation.
        
        Args:
            prediction: Predicted grade
            confidence: Confidence band
            top_factors: Top contributing factors
            student_name: Student name
            
        Returns:
            Parent-friendly explanation
        """
        prediction_text = (
            f"{student_name} is currently predicted to achieve approximately "
            f"{round(prediction, 1)}% in this course. The expected range is "
            f"{confidence.lower_bound:.1f}% to {confidence.upper_bound:.1f}%."
        )
        
        confidence_text = cls._describe_confidence(confidence.level)
        
        # Parent-focused factors
        factors = []
        for feature, importance in top_factors.items():
            factor_label = cls.FEATURE_LABELS.get(feature, feature.replace('_', ' ').title())
            if importance > 0:
                desc = f"{factor_label} is positively influencing {student_name}'s predicted grade"
            else:
                desc = f"{factor_label} may need attention to improve {student_name}'s outcome"
            
            factors.append({
                'area': factor_label,
                'description': desc,
                'impact': 'positive' if importance > 0 else 'needs_attention'
            })
        
        # Parent actions
        actions = cls._suggest_parent_actions(top_factors, student_name)
        
        return {
            'overview': prediction_text,
            'confidence': confidence_text,
            'key_factors': factors,
            'how_you_can_help': actions,
            'disclaimer': (
                "This prediction is based on current data and trends. "
                "Student performance can change with effort and support."
            )
        }
    
    @classmethod
    def _describe_confidence(cls, level: ConfidenceLevel) -> str:
        """Describe confidence level in plain language."""
        descriptions = {
            ConfidenceLevel.HIGH: (
                "This prediction has high confidence based on strong, consistent data patterns."
            ),
            ConfidenceLevel.MEDIUM: (
                "This prediction has moderate confidence. While based on solid data, "
                "there's room for variation."
            ),
            ConfidenceLevel.LOW: (
                "This prediction has lower confidence due to limited or inconsistent data. "
                "Take it as a rough guide rather than a definite forecast."
            )
        }
        return descriptions.get(level, "Confidence level unknown")
    
    @classmethod
    def _suggest_actions(cls, top_factors: Dict[str, float]) -> List[str]:
        """Suggest actions for teachers based on factors."""
        actions = []
        
        for feature, importance in top_factors.items():
            if importance < 0:  # Negative impact
                if 'attendance' in feature:
                    actions.append("Schedule a check-in to discuss attendance patterns")
                elif 'missing_hw' in feature or 'homework' in feature:
                    actions.append("Provide additional support for homework completion")
                elif 'quiz' in feature or 'test' in feature:
                    actions.append("Offer practice materials or tutoring for assessments")
                elif 'lms_minutes' in feature or 'online' in feature:
                    actions.append("Encourage more engagement with online learning materials")
                elif 'participation' in feature:
                    actions.append("Find opportunities to increase class participation")
        
        if not actions:
            actions.append("Continue current support strategies - student is on track")
        
        return actions[:3]  # Limit to top 3 actions
    
    @classmethod
    def _suggest_student_actions(cls, top_factors: Dict[str, float]) -> List[str]:
        """Suggest actions for students."""
        actions = []
        
        for feature, importance in top_factors.items():
            if importance < 0:
                if 'attendance' in feature:
                    actions.append("Try to attend all your classes")
                elif 'missing_hw' in feature or 'homework' in feature:
                    actions.append("Complete your homework on time")
                elif 'quiz' in feature:
                    actions.append("Review quiz topics and practice more")
                elif 'lms_minutes' in feature:
                    actions.append("Spend more time on the online learning materials")
                elif 'participation' in feature:
                    actions.append("Participate more in class discussions")
        
        if not actions:
            actions.append("Keep up the great work!")
        
        return actions[:3]
    
    @classmethod
    def _suggest_parent_actions(cls, top_factors: Dict[str, float], student_name: str) -> List[str]:
        """Suggest actions for parents."""
        actions = []
        
        for feature, importance in top_factors.items():
            if importance < 0:
                if 'attendance' in feature:
                    actions.append(f"Ensure {student_name} attends classes regularly")
                elif 'missing_hw' in feature or 'homework' in feature:
                    actions.append(f"Check in with {student_name} about homework completion")
                elif 'quiz' in feature:
                    actions.append(f"Help {student_name} prepare for quizzes and tests")
                elif 'lms_minutes' in feature:
                    actions.append(f"Encourage {student_name} to use online learning resources")
        
        if not actions:
            actions.append(f"Continue supporting {student_name}'s learning - they're doing well!")
        
        return actions[:3]


# ============================================================================
# CONFIDENCE ESTIMATION
# ============================================================================

class ConfidenceEstimator:
    """
    Estimates confidence bands for predictions.
    """
    
    @staticmethod
    def estimate_confidence(
        prediction: float,
        model: Any,
        features: pd.DataFrame,
        train_std: Optional[float] = None
    ) -> ConfidenceBand:
        """
        Estimate confidence band for a prediction.
        
        Args:
            prediction: Model prediction
            model: Trained model
            features: Feature values
            train_std: Training data standard deviation
            
        Returns:
            ConfidenceBand object
        """
        # Try ensemble-based uncertainty
        if hasattr(model, 'estimators_'):
            predictions = np.array([
                estimator.predict(features)[0]
                for estimator in model.estimators_
            ])
            uncertainty = predictions.std()
        else:
            # Fallback to training std
            uncertainty = train_std if train_std is not None else 5.0
        
        # Calculate bounds (95% confidence interval ≈ 2 * std)
        lower_bound = max(0, prediction - 2 * uncertainty)
        upper_bound = min(100, prediction + 2 * uncertainty)
        
        # Determine confidence level
        if uncertainty < 3:
            level = ConfidenceLevel.HIGH
        elif uncertainty < 7:
            level = ConfidenceLevel.MEDIUM
        else:
            level = ConfidenceLevel.LOW
        
        return ConfidenceBand(
            level=level,
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            uncertainty=uncertainty
        )


# ============================================================================
# COMPLETE EXPLANATION PIPELINE
# ============================================================================

class ExplanationPipeline:
    """
    Complete pipeline for generating explanations.
    """
    
    def __init__(
        self,
        model: Any,
        background_data: Optional[pd.DataFrame] = None,
        train_std: Optional[float] = None
    ):
        """
        Initialize explanation pipeline.
        
        Args:
            model: Trained ML model
            background_data: Background data for SHAP
            train_std: Training data standard deviation
        """
        self.model = model
        self.shap_explainer = SHAPExplainer(model, background_data)
        self.confidence_estimator = ConfidenceEstimator()
        self.train_std = train_std
    
    def explain(
        self,
        features: pd.DataFrame,
        audience: str = 'teacher',
        student_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate complete explanation for a prediction.
        
        Args:
            features: Feature values
            audience: Target audience ('teacher', 'student', or 'parent')
            student_name: Student name (for personalization)
            
        Returns:
            Complete explanation
        """
        # Get prediction
        prediction = self.model.predict(features)[0]
        
        # Get confidence band
        confidence = self.confidence_estimator.estimate_confidence(
            prediction, self.model, features, self.train_std
        )
        
        # Get SHAP explanation
        top_factors = self.shap_explainer.explain_prediction(features, top_k=3)
        
        # Generate plain-language explanation
        if audience == 'teacher':
            explanation = PlainLanguageExplainer.explain_to_teacher(
                prediction, confidence, top_factors, student_name
            )
        elif audience == 'student':
            explanation = PlainLanguageExplainer.explain_to_student(
                prediction, confidence, top_factors
            )
        elif audience == 'parent':
            if not student_name:
                student_name = "Your child"
            explanation = PlainLanguageExplainer.explain_to_parent(
                prediction, confidence, top_factors, student_name
            )
        else:
            raise ValueError(f"Unknown audience: {audience}")
        
        # Add technical details
        explanation['technical'] = {
            'prediction': round(prediction, 2),
            'confidence_band': confidence.to_dict(),
            'shap_values': top_factors
        }
        
        return explanation


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == '__main__':
    """
    Example usage of explanation pipeline.
    """
    from sklearn.ensemble import RandomForestRegressor
    
    # Create sample model
    model = RandomForestRegressor(n_estimators=10, random_state=42)
    X_train = pd.DataFrame({
        'attendance_rate': [0.95, 0.85, 0.90],
        'quiz_avg_60d': [85, 75, 80],
        'missing_hw_30d': [0, 5, 2]
    })
    y_train = np.array([88, 73, 82])
    model.fit(X_train, y_train)
    
    # Create pipeline
    pipeline = ExplanationPipeline(model, X_train, train_std=5.0)
    
    # Explain for a student
    features = pd.DataFrame({
        'attendance_rate': [0.92],
        'quiz_avg_60d': [82],
        'missing_hw_30d': [1]
    })
    
    # Teacher explanation
    teacher_exp = pipeline.explain(features, audience='teacher', student_name='Alex')
    print("Teacher Explanation:")
    print(teacher_exp['summary'])
    print(f"Confidence: {teacher_exp['confidence']}")
    print("Top Factors:")
    for factor in teacher_exp['top_factors']:
        print(f"  - {factor['description']}")
    print()
    
    # Student explanation
    student_exp = pipeline.explain(features, audience='student')
    print("Student Explanation:")
    print(student_exp['summary'])
    print("What You Can Do:")
    for action in student_exp['what_you_can_do']:
        print(f"  - {action}")
