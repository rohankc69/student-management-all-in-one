"""
Fairness & Bias Detection Module
=================================

Implements comprehensive fairness testing and bias detection for ML models.
Ensures compliance with ethical AI principles and educational equity.

Protected Attributes:
- Sex/Gender
- Ethnicity
- Disability status
- ELL (English Language Learner) status
- Socioeconomic status

Metrics:
- Calibration error by subgroup
- MAE / Brier score by subgroup
- Disparity ratios (max 1.2x tolerance)
"""

from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, brier_score_loss, log_loss
from sklearn.calibration import calibration_curve

logger = logging.getLogger(__name__)


# ============================================================================
# PROTECTED ATTRIBUTES
# ============================================================================

class ProtectedAttribute(Enum):
    """Protected attributes that must NOT be used as model features."""
    GENDER = 'gender'
    ETHNICITY = 'ethnicity'
    DISABILITY = 'disability_status'
    ELL_STATUS = 'ell_status'
    SOCIOECONOMIC = 'socioeconomic_band'
    RACE = 'race'
    RELIGION = 'religion'
    NATIONAL_ORIGIN = 'national_origin'


# ============================================================================
# FAIRNESS METRICS
# ============================================================================

@dataclass
class SubgroupMetrics:
    """Metrics for a single subgroup."""
    subgroup_name: str
    attribute: str
    value: str
    sample_size: int
    mae: float
    calibration_error: float
    brier_score: Optional[float] = None
    accuracy: Optional[float] = None
    false_positive_rate: Optional[float] = None
    false_negative_rate: Optional[float] = None


@dataclass
class DisparityReport:
    """Report of fairness disparities across subgroups."""
    attribute: str
    reference_group: str
    max_disparity_ratio: float
    metrics_by_group: List[SubgroupMetrics]
    passes_threshold: bool
    threshold: float = 1.2
    
    def summary(self) -> Dict[str, Any]:
        """Return summary of disparity analysis."""
        return {
            'attribute': self.attribute,
            'reference_group': self.reference_group,
            'max_disparity_ratio': round(self.max_disparity_ratio, 3),
            'passes_threshold': self.passes_threshold,
            'threshold': self.threshold,
            'subgroup_count': len(self.metrics_by_group),
            'failing_groups': [
                m.subgroup_name for m in self.metrics_by_group
                if m.mae > 0 and (max(g.mae for g in self.metrics_by_group) / m.mae) > self.threshold
            ]
        }


class FairnessAnalyzer:
    """
    Analyzes model fairness across protected demographic groups.
    """
    
    def __init__(self, disparity_threshold: float = 1.2):
        """
        Initialize fairness analyzer.
        
        Args:
            disparity_threshold: Maximum acceptable disparity ratio (default: 1.2)
        """
        self.disparity_threshold = disparity_threshold
        
    def calculate_subgroup_metrics(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        group_labels: np.ndarray,
        group_name: str,
        task_type: str = 'regression'
    ) -> List[SubgroupMetrics]:
        """
        Calculate metrics for each subgroup.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            group_labels: Group membership labels
            group_name: Name of the protected attribute
            task_type: 'regression' or 'classification'
            
        Returns:
            List of SubgroupMetrics for each group
        """
        unique_groups = np.unique(group_labels)
        metrics = []
        
        for group in unique_groups:
            mask = group_labels == group
            y_true_group = y_true[mask]
            y_pred_group = y_pred[mask]
            
            if len(y_true_group) < 10:
                logger.warning(f"Group {group} has only {len(y_true_group)} samples, metrics may be unreliable")
            
            # Calculate MAE
            mae = mean_absolute_error(y_true_group, y_pred_group)
            
            # Calculate calibration error
            calibration_error = self._calculate_calibration_error(
                y_true_group, y_pred_group, task_type
            )
            
            # Brier score for probabilistic predictions
            brier = None
            if task_type == 'classification' and len(np.unique(y_true_group)) == 2:
                # Normalize predictions to [0, 1] if needed
                y_pred_proba = y_pred_group
                if y_pred_proba.max() > 1:
                    y_pred_proba = y_pred_proba / 100.0
                try:
                    brier = brier_score_loss(y_true_group, y_pred_proba)
                except:
                    brier = None
            
            # Accuracy for classification
            accuracy = None
            if task_type == 'classification':
                accuracy = np.mean(np.round(y_pred_group) == y_true_group)
            
            metrics.append(SubgroupMetrics(
                subgroup_name=f"{group_name}={group}",
                attribute=group_name,
                value=str(group),
                sample_size=len(y_true_group),
                mae=mae,
                calibration_error=calibration_error,
                brier_score=brier,
                accuracy=accuracy
            ))
        
        return metrics
    
    def _calculate_calibration_error(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        task_type: str
    ) -> float:
        """
        Calculate calibration error (ECE - Expected Calibration Error).
        
        For regression: binned absolute error
        For classification: difference between predicted probability and actual frequency
        """
        if task_type == 'regression':
            # For regression, measure how well prediction intervals match actual values
            # Simple approach: bin predictions and check if actual values fall within expected range
            n_bins = min(10, len(y_true) // 10)
            if n_bins < 2:
                return np.abs(y_pred - y_true).mean()
            
            # Sort by predictions
            sorted_indices = np.argsort(y_pred)
            y_true_sorted = y_true[sorted_indices]
            y_pred_sorted = y_pred[sorted_indices]
            
            # Calculate error in each bin
            bin_size = len(y_true) // n_bins
            errors = []
            for i in range(n_bins):
                start = i * bin_size
                end = start + bin_size if i < n_bins - 1 else len(y_true)
                bin_true = y_true_sorted[start:end]
                bin_pred = y_pred_sorted[start:end]
                errors.append(np.abs(bin_true.mean() - bin_pred.mean()))
            
            return np.mean(errors)
        
        else:
            # Classification: use standard ECE
            try:
                fraction_of_positives, mean_predicted_value = calibration_curve(
                    y_true, y_pred, n_bins=10, strategy='uniform'
                )
                return np.abs(fraction_of_positives - mean_predicted_value).mean()
            except:
                # Fallback if calibration_curve fails
                return np.abs(y_pred.mean() - y_true.mean())
    
    def calculate_disparity_ratio(
        self,
        metrics: List[SubgroupMetrics],
        metric_name: str = 'mae'
    ) -> float:
        """
        Calculate maximum disparity ratio across groups.
        
        Args:
            metrics: List of subgroup metrics
            metric_name: Which metric to compare ('mae', 'calibration_error', etc.)
            
        Returns:
            Maximum disparity ratio (max_value / min_value)
        """
        values = [getattr(m, metric_name) for m in metrics if getattr(m, metric_name) is not None]
        
        if not values or min(values) == 0:
            return float('inf')
        
        return max(values) / min(values)
    
    def analyze_fairness(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        protected_attributes: Dict[str, np.ndarray],
        task_type: str = 'regression'
    ) -> Dict[str, DisparityReport]:
        """
        Comprehensive fairness analysis across all protected attributes.
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            protected_attributes: Dict mapping attribute name to values
            task_type: 'regression' or 'classification'
            
        Returns:
            Dict mapping attribute name to DisparityReport
        """
        reports = {}
        
        for attr_name, attr_values in protected_attributes.items():
            # Calculate subgroup metrics
            subgroup_metrics = self.calculate_subgroup_metrics(
                y_true, y_pred, attr_values, attr_name, task_type
            )
            
            # Calculate disparity ratios
            mae_disparity = self.calculate_disparity_ratio(subgroup_metrics, 'mae')
            calib_disparity = self.calculate_disparity_ratio(subgroup_metrics, 'calibration_error')
            
            # Determine reference group (largest group)
            reference_group = max(subgroup_metrics, key=lambda m: m.sample_size).value
            
            # Check if passes threshold
            passes = (mae_disparity <= self.disparity_threshold and 
                     calib_disparity <= self.disparity_threshold)
            
            reports[attr_name] = DisparityReport(
                attribute=attr_name,
                reference_group=reference_group,
                max_disparity_ratio=max(mae_disparity, calib_disparity),
                metrics_by_group=subgroup_metrics,
                passes_threshold=passes,
                threshold=self.disparity_threshold
            )
        
        return reports
    
    def check_fairness_gate(
        self,
        disparity_reports: Dict[str, DisparityReport]
    ) -> Tuple[bool, List[str]]:
        """
        Check if model passes fairness gate (all disparities below threshold).
        
        Args:
            disparity_reports: Output from analyze_fairness()
            
        Returns:
            Tuple of (passes, list of failing attributes)
        """
        failing_attributes = [
            attr for attr, report in disparity_reports.items()
            if not report.passes_threshold
        ]
        
        passes = len(failing_attributes) == 0
        
        return passes, failing_attributes


# ============================================================================
# BIAS MITIGATION
# ============================================================================

class BiasMitigation:
    """
    Techniques for mitigating bias in training data and models.
    """
    
    @staticmethod
    def reweight_samples(
        X: pd.DataFrame,
        y: np.ndarray,
        protected_attr: np.ndarray
    ) -> np.ndarray:
        """
        Calculate sample weights to balance protected groups.
        
        Args:
            X: Feature matrix
            y: Target variable
            protected_attr: Protected attribute values
            
        Returns:
            Sample weights array
        """
        weights = np.ones(len(y))
        unique_groups = np.unique(protected_attr)
        
        # Calculate ideal weight for each group (inverse of group size)
        for group in unique_groups:
            mask = protected_attr == group
            group_size = mask.sum()
            # Weight inversely proportional to group size
            weights[mask] = len(y) / (len(unique_groups) * group_size)
        
        return weights
    
    @staticmethod
    def oversample_minority(
        X: pd.DataFrame,
        y: np.ndarray,
        protected_attr: np.ndarray,
        target_ratio: float = 1.0
    ) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray]:
        """
        Oversample minority groups to achieve target ratio.
        
        Args:
            X: Feature matrix
            y: Target variable
            protected_attr: Protected attribute values
            target_ratio: Desired ratio of minority to majority
            
        Returns:
            Tuple of (X_resampled, y_resampled, protected_attr_resampled)
        """
        unique_groups = np.unique(protected_attr)
        group_sizes = {group: (protected_attr == group).sum() for group in unique_groups}
        majority_size = max(group_sizes.values())
        
        X_resampled = []
        y_resampled = []
        attr_resampled = []
        
        for group in unique_groups:
            mask = protected_attr == group
            X_group = X[mask]
            y_group = y[mask]
            attr_group = protected_attr[mask]
            
            # Calculate how many samples to add
            current_size = len(y_group)
            target_size = int(majority_size * target_ratio)
            
            if current_size < target_size:
                # Oversample
                indices = np.random.choice(
                    current_size,
                    size=target_size - current_size,
                    replace=True
                )
                X_resampled.append(X_group)
                X_resampled.append(X_group.iloc[indices])
                y_resampled.append(y_group)
                y_resampled.append(y_group[indices])
                attr_resampled.append(attr_group)
                attr_resampled.append(attr_group[indices])
            else:
                X_resampled.append(X_group)
                y_resampled.append(y_group)
                attr_resampled.append(attr_group)
        
        X_final = pd.concat(X_resampled, axis=0).reset_index(drop=True)
        y_final = np.concatenate(y_resampled)
        attr_final = np.concatenate(attr_resampled)
        
        return X_final, y_final, attr_final
    
    @staticmethod
    def adversarial_debiasing_loss(
        main_loss: float,
        adversary_loss: float,
        lambda_param: float = 1.0
    ) -> float:
        """
        Combined loss for adversarial debiasing.
        
        Args:
            main_loss: Loss of main prediction task
            adversary_loss: Loss of protected attribute prediction
            lambda_param: Weight for adversary loss
            
        Returns:
            Combined loss
        """
        # Main model should perform well, but adversary should fail
        return main_loss - lambda_param * adversary_loss


# ============================================================================
# FEATURE IMPORTANCE & PROTECTED ATTRIBUTE CHECK
# ============================================================================

class ProtectedAttributeGuard:
    """
    Ensures protected attributes are not used as features.
    """
    
    PROTECTED_ATTRS = [attr.value for attr in ProtectedAttribute]
    
    @classmethod
    def check_features(cls, feature_names: List[str]) -> Tuple[bool, List[str]]:
        """
        Check if any protected attributes are in features.
        
        Args:
            feature_names: List of feature names
            
        Returns:
            Tuple of (is_valid, list of protected attrs found)
        """
        found_protected = []
        feature_names_lower = [f.lower() for f in feature_names]
        
        for protected_attr in cls.PROTECTED_ATTRS:
            if protected_attr.lower() in feature_names_lower:
                found_protected.append(protected_attr)
        
        is_valid = len(found_protected) == 0
        
        if not is_valid:
            logger.error(f"Protected attributes found in features: {found_protected}")
        
        return is_valid, found_protected
    
    @classmethod
    def validate_training_data(cls, X: pd.DataFrame) -> bool:
        """
        Validate that training data doesn't contain protected attributes.
        
        Args:
            X: Training feature matrix
            
        Returns:
            True if valid, raises ValueError otherwise
        """
        is_valid, found_protected = cls.check_features(X.columns.tolist())
        
        if not is_valid:
            raise ValueError(
                f"Protected attributes found in training data: {found_protected}. "
                f"These must be removed before training."
            )
        
        return True


# ============================================================================
# FAIRNESS DASHBOARD
# ============================================================================

class FairnessDashboard:
    """
    Generates fairness reports and visualizations.
    """
    
    @staticmethod
    def generate_report(
        disparity_reports: Dict[str, DisparityReport],
        model_version: str
    ) -> str:
        """
        Generate human-readable fairness report.
        
        Args:
            disparity_reports: Fairness analysis results
            model_version: Model version identifier
            
        Returns:
            Markdown-formatted report
        """
        report = f"# Fairness Report - Model {model_version}\n\n"
        report += f"Generated: {pd.Timestamp.now()}\n\n"
        
        # Overall summary
        passing = sum(1 for r in disparity_reports.values() if r.passes_threshold)
        total = len(disparity_reports)
        report += f"## Summary\n\n"
        report += f"- **Protected Attributes Analyzed**: {total}\n"
        report += f"- **Passing Fairness Threshold**: {passing}/{total}\n"
        report += f"- **Disparity Threshold**: {list(disparity_reports.values())[0].threshold if disparity_reports else 1.2}\n\n"
        
        # Detailed results
        report += "## Detailed Results\n\n"
        for attr_name, disparity_report in disparity_reports.items():
            status = "✅ PASS" if disparity_report.passes_threshold else "❌ FAIL"
            report += f"### {attr_name.upper()} {status}\n\n"
            report += f"- **Max Disparity Ratio**: {disparity_report.max_disparity_ratio:.3f}\n"
            report += f"- **Reference Group**: {disparity_report.reference_group}\n\n"
            
            report += "| Subgroup | Sample Size | MAE | Calibration Error | Brier Score |\n"
            report += "|----------|-------------|-----|-------------------|-------------|\n"
            
            for metric in disparity_report.metrics_by_group:
                brier = f"{metric.brier_score:.4f}" if metric.brier_score else "N/A"
                report += f"| {metric.value} | {metric.sample_size} | {metric.mae:.4f} | {metric.calibration_error:.4f} | {brier} |\n"
            
            report += "\n"
        
        return report
    
    @staticmethod
    def create_summary_dict(
        disparity_reports: Dict[str, DisparityReport]
    ) -> Dict[str, Any]:
        """
        Create summary dictionary for API responses.
        
        Args:
            disparity_reports: Fairness analysis results
            
        Returns:
            Summary dictionary
        """
        return {
            'overall_pass': all(r.passes_threshold for r in disparity_reports.values()),
            'attributes_analyzed': len(disparity_reports),
            'attributes_passing': sum(1 for r in disparity_reports.values() if r.passes_threshold),
            'max_disparity_ratio': max(r.max_disparity_ratio for r in disparity_reports.values()),
            'reports': {
                attr: report.summary()
                for attr, report in disparity_reports.items()
            }
        }


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == '__main__':
    """
    Example fairness analysis.
    """
    
    # Generate sample data
    np.random.seed(42)
    n_samples = 1000
    
    # True grades
    y_true = np.random.normal(75, 10, n_samples)
    
    # Predictions (slightly biased)
    y_pred = y_true + np.random.normal(0, 5, n_samples)
    
    # Protected attributes
    gender = np.random.choice(['Male', 'Female', 'Non-binary'], n_samples)
    ell_status = np.random.choice(['ELL', 'Non-ELL'], n_samples, p=[0.3, 0.7])
    socioeconomic = np.random.choice(['Low', 'Medium', 'High'], n_samples, p=[0.3, 0.5, 0.2])
    
    # Add artificial bias (ELL students get slightly worse predictions)
    ell_mask = ell_status == 'ELL'
    y_pred[ell_mask] += 3  # 3 point bias
    
    # Analyze fairness
    analyzer = FairnessAnalyzer(disparity_threshold=1.2)
    
    disparity_reports = analyzer.analyze_fairness(
        y_true=y_true,
        y_pred=y_pred,
        protected_attributes={
            'gender': gender,
            'ell_status': ell_status,
            'socioeconomic': socioeconomic
        },
        task_type='regression'
    )
    
    # Check fairness gate
    passes, failing = analyzer.check_fairness_gate(disparity_reports)
    
    print(f"Fairness Gate: {'PASS' if passes else 'FAIL'}")
    if not passes:
        print(f"Failing attributes: {failing}")
    
    # Generate report
    dashboard = FairnessDashboard()
    report = dashboard.generate_report(disparity_reports, 'v1')
    print("\n" + report)
