"""
Production Monitoring & Model Registry
======================================

Monitors ML models in production for:
- Data drift detection
- Performance drift detection  
- Fairness monitoring
- Model versioning and approval workflow

Includes automated alerting when drift or fairness violations detected.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import logging
import json
from pathlib import Path

import pandas as pd
import numpy as np
from scipy import stats

# Django imports
from django.core.mail import send_mail
from django.conf import settings
from django.db import models

logger = logging.getLogger(__name__)


# ============================================================================
# MODEL REGISTRY
# ============================================================================

class ModelStatus(Enum):
    """Model approval status."""
    DEVELOPMENT = 'development'
    TESTING = 'testing'
    APPROVED = 'approved'
    PRODUCTION = 'production'
    DEPRECATED = 'deprecated'
    REJECTED = 'rejected'


@dataclass
class ModelMetrics:
    """Metrics for model performance."""
    overall_mae: float
    overall_brier: Optional[float]
    overall_calibration_error: float
    subgroup_metrics: Dict[str, Dict[str, float]]
    max_disparity_ratio: float
    training_date: datetime
    evaluation_date: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'overall_mae': round(self.overall_mae, 4),
            'overall_brier': round(self.overall_brier, 4) if self.overall_brier else None,
            'overall_calibration_error': round(self.overall_calibration_error, 4),
            'subgroup_metrics': self.subgroup_metrics,
            'max_disparity_ratio': round(self.max_disparity_ratio, 3),
            'training_date': self.training_date.isoformat(),
            'evaluation_date': self.evaluation_date.isoformat()
        }


@dataclass
class ModelRecord:
    """Complete record for a model version."""
    version: str
    status: ModelStatus
    model_path: str
    training_data_hash: str
    metrics: ModelMetrics
    feature_list: List[str]
    owner: str
    created_at: datetime
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    deployment_date: Optional[datetime] = None
    deprecation_date: Optional[datetime] = None
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'version': self.version,
            'status': self.status.value,
            'model_path': self.model_path,
            'training_data_hash': self.training_data_hash,
            'metrics': self.metrics.to_dict(),
            'feature_list': self.feature_list,
            'owner': self.owner,
            'created_at': self.created_at.isoformat(),
            'approved_by': self.approved_by,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
            'deployment_date': self.deployment_date.isoformat() if self.deployment_date else None,
            'deprecation_date': self.deprecation_date.isoformat() if self.deprecation_date else None,
            'notes': self.notes
        }


class ModelRegistry:
    """
    Central registry for all model versions.
    """
    
    def __init__(self, registry_path: Optional[Path] = None):
        """
        Initialize model registry.
        
        Args:
            registry_path: Path to registry file (default: secure_data/model_registry.json)
        """
        self.registry_path = registry_path or \
            Path(settings.BASE_DIR) / 'secure_data' / 'model_registry.json'
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        
    def register_model(self, model_record: ModelRecord) -> bool:
        """
        Register a new model version.
        
        Args:
            model_record: Model record to register
            
        Returns:
            True if successful
        """
        registry = self._load_registry()
        
        # Check if version already exists
        if model_record.version in registry:
            logger.error(f"Model version {model_record.version} already exists")
            return False
        
        # Add to registry
        registry[model_record.version] = model_record.to_dict()
        
        # Save
        self._save_registry(registry)
        
        logger.info(f"Registered model {model_record.version}")
        return True
    
    def update_status(
        self,
        version: str,
        new_status: ModelStatus,
        approved_by: Optional[str] = None
    ) -> bool:
        """
        Update model status (e.g., approve for production).
        
        Args:
            version: Model version
            new_status: New status
            approved_by: Who approved (if applicable)
            
        Returns:
            True if successful
        """
        registry = self._load_registry()
        
        if version not in registry:
            logger.error(f"Model version {version} not found")
            return False
        
        registry[version]['status'] = new_status.value
        
        if new_status == ModelStatus.APPROVED and approved_by:
            registry[version]['approved_by'] = approved_by
            registry[version]['approved_at'] = datetime.utcnow().isoformat()
        
        if new_status == ModelStatus.PRODUCTION:
            registry[version]['deployment_date'] = datetime.utcnow().isoformat()
        
        if new_status == ModelStatus.DEPRECATED:
            registry[version]['deprecation_date'] = datetime.utcnow().isoformat()
        
        self._save_registry(registry)
        
        logger.info(f"Updated model {version} status to {new_status.value}")
        return True
    
    def get_model(self, version: str) -> Optional[Dict[str, Any]]:
        """Get model record by version."""
        registry = self._load_registry()
        return registry.get(version)
    
    def get_production_model(self) -> Optional[Dict[str, Any]]:
        """Get currently deployed production model."""
        registry = self._load_registry()
        
        production_models = [
            (version, record) for version, record in registry.items()
            if record['status'] == ModelStatus.PRODUCTION.value
        ]
        
        if not production_models:
            return None
        
        # Return most recent
        production_models.sort(key=lambda x: x[1].get('deployment_date', ''), reverse=True)
        return production_models[0][1]
    
    def list_models(
        self,
        status: Optional[ModelStatus] = None
    ) -> List[Dict[str, Any]]:
        """
        List all models, optionally filtered by status.
        
        Args:
            status: Filter by status (optional)
            
        Returns:
            List of model records
        """
        registry = self._load_registry()
        
        if status:
            return [
                record for record in registry.values()
                if record['status'] == status.value
            ]
        
        return list(registry.values())
    
    def _load_registry(self) -> Dict[str, Dict]:
        """Load registry from file."""
        if not self.registry_path.exists():
            return {}
        
        try:
            return json.loads(self.registry_path.read_text())
        except Exception as e:
            logger.error(f"Failed to load registry: {e}")
            return {}
    
    def _save_registry(self, registry: Dict[str, Dict]):
        """Save registry to file."""
        self.registry_path.write_text(json.dumps(registry, indent=2))


# ============================================================================
# DATA DRIFT DETECTION
# ============================================================================

class DriftDetector:
    """
    Detects data drift using Population Stability Index (PSI).
    """
    
    @staticmethod
    def calculate_psi(
        reference: np.ndarray,
        current: np.ndarray,
        n_bins: int = 10
    ) -> float:
        """
        Calculate Population Stability Index (PSI).
        
        PSI < 0.1: No significant drift
        0.1 <= PSI < 0.2: Moderate drift (monitor)
        PSI >= 0.2: Significant drift (alert!)
        
        Args:
            reference: Reference distribution (training data)
            current: Current distribution (production data)
            n_bins: Number of bins for discretization
            
        Returns:
            PSI value
        """
        # Create bins based on reference distribution
        bins = np.linspace(reference.min(), reference.max(), n_bins + 1)
        bins[0] = -np.inf
        bins[-1] = np.inf
        
        # Calculate proportions
        ref_counts = np.histogram(reference, bins=bins)[0]
        cur_counts = np.histogram(current, bins=bins)[0]
        
        ref_props = ref_counts / len(reference)
        cur_props = cur_counts / len(current)
        
        # Avoid division by zero
        ref_props = np.where(ref_props == 0, 0.0001, ref_props)
        cur_props = np.where(cur_props == 0, 0.0001, cur_props)
        
        # Calculate PSI
        psi = np.sum((cur_props - ref_props) * np.log(cur_props / ref_props))
        
        return psi
    
    @staticmethod
    def calculate_feature_drift(
        reference_data: pd.DataFrame,
        current_data: pd.DataFrame
    ) -> Dict[str, float]:
        """
        Calculate PSI for each feature.
        
        Args:
            reference_data: Reference dataset
            current_data: Current dataset
            
        Returns:
            Dict mapping feature names to PSI values
        """
        drift_scores = {}
        
        for col in reference_data.columns:
            if col in current_data.columns:
                # Skip non-numeric columns
                if not np.issubdtype(reference_data[col].dtype, np.number):
                    continue
                
                try:
                    psi = DriftDetector.calculate_psi(
                        reference_data[col].dropna().values,
                        current_data[col].dropna().values
                    )
                    drift_scores[col] = psi
                except Exception as e:
                    logger.error(f"Failed to calculate PSI for {col}: {e}")
                    continue
        
        return drift_scores
    
    @staticmethod
    def detect_drift_alert(
        drift_scores: Dict[str, float],
        threshold: float = 0.2
    ) -> Tuple[bool, List[str]]:
        """
        Check if any features exceed drift threshold.
        
        Args:
            drift_scores: Dict of PSI values per feature
            threshold: PSI threshold for alerting
            
        Returns:
            Tuple of (has_drift, list of drifted features)
        """
        drifted = [
            feature for feature, psi in drift_scores.items()
            if psi >= threshold
        ]
        
        return len(drifted) > 0, drifted


# ============================================================================
# PERFORMANCE DRIFT DETECTION
# ============================================================================

class PerformanceMonitor:
    """
    Monitors model performance over time using rolling windows.
    """
    
    def __init__(
        self,
        window_size: int = 1000,
        control_limits_std: float = 3.0
    ):
        """
        Initialize performance monitor.
        
        Args:
            window_size: Size of rolling window
            control_limits_std: Number of standard deviations for control limits
        """
        self.window_size = window_size
        self.control_limits_std = control_limits_std
        self.history: List[Dict[str, float]] = []
        
    def record_prediction(
        self,
        y_true: float,
        y_pred: float,
        timestamp: Optional[datetime] = None
    ):
        """
        Record a single prediction result.
        
        Args:
            y_true: True value
            y_pred: Predicted value
            timestamp: Timestamp (default: now)
        """
        self.history.append({
            'y_true': y_true,
            'y_pred': y_pred,
            'error': abs(y_true - y_pred),
            'timestamp': timestamp or datetime.utcnow()
        })
        
        # Keep only recent history
        if len(self.history) > self.window_size * 2:
            self.history = self.history[-self.window_size:]
    
    def calculate_rolling_metrics(self) -> Dict[str, float]:
        """
        Calculate rolling window metrics.
        
        Returns:
            Dict with MAE, RMSE, and bias
        """
        if len(self.history) < 10:
            return {'mae': 0, 'rmse': 0, 'bias': 0}
        
        recent = self.history[-self.window_size:]
        errors = [r['error'] for r in recent]
        predictions = [r['y_pred'] for r in recent]
        actuals = [r['y_true'] for r in recent]
        
        mae = np.mean(errors)
        rmse = np.sqrt(np.mean([(a - p) ** 2 for a, p in zip(actuals, predictions)]))
        bias = np.mean([p - a for a, p in zip(actuals, predictions)])
        
        return {
            'mae': mae,
            'rmse': rmse,
            'bias': bias
        }
    
    def check_performance_drift(
        self,
        baseline_mae: float,
        current_mae: Optional[float] = None
    ) -> Tuple[bool, str]:
        """
        Check if current performance has drifted from baseline.
        
        Args:
            baseline_mae: Expected MAE from training
            current_mae: Current MAE (if None, calculated from history)
            
        Returns:
            Tuple of (has_drifted, reason)
        """
        if current_mae is None:
            metrics = self.calculate_rolling_metrics()
            current_mae = metrics['mae']
        
        # Calculate acceptable range (baseline ± 3 std)
        # Estimate std as 20% of baseline (heuristic)
        std_estimate = baseline_mae * 0.2
        upper_limit = baseline_mae + (self.control_limits_std * std_estimate)
        lower_limit = max(0, baseline_mae - (self.control_limits_std * std_estimate))
        
        if current_mae > upper_limit:
            return True, f"MAE {current_mae:.3f} exceeds upper limit {upper_limit:.3f}"
        
        # Note: Lower MAE is good, but extremely low might indicate data issue
        if current_mae < lower_limit * 0.5:
            return True, f"MAE {current_mae:.3f} is suspiciously low (possible data issue)"
        
        return False, "Performance within acceptable range"


# ============================================================================
# FAIRNESS MONITORING
# ============================================================================

class FairnessMonitor:
    """
    Continuously monitors fairness metrics in production.
    """
    
    def __init__(self, disparity_threshold: float = 1.2):
        """
        Initialize fairness monitor.
        
        Args:
            disparity_threshold: Maximum acceptable disparity ratio
        """
        self.disparity_threshold = disparity_threshold
        self.weekly_data: Dict[str, List] = {
            'predictions': [],
            'actuals': [],
            'protected_attrs': []
        }
        
    def record_prediction(
        self,
        y_true: float,
        y_pred: float,
        protected_attrs: Dict[str, str]
    ):
        """
        Record prediction with protected attributes.
        
        Args:
            y_true: True value
            y_pred: Predicted value
            protected_attrs: Dict of protected attribute values
        """
        self.weekly_data['predictions'].append(y_pred)
        self.weekly_data['actuals'].append(y_true)
        self.weekly_data['protected_attrs'].append(protected_attrs)
    
    def calculate_weekly_fairness(self) -> Dict[str, float]:
        """
        Calculate fairness metrics for the week.
        
        Returns:
            Dict mapping protected attributes to disparity ratios
        """
        if len(self.weekly_data['predictions']) < 50:
            logger.warning("Insufficient data for weekly fairness check")
            return {}
        
        y_true = np.array(self.weekly_data['actuals'])
        y_pred = np.array(self.weekly_data['predictions'])
        
        disparity_ratios = {}
        
        # Get all protected attribute names
        if not self.weekly_data['protected_attrs']:
            return {}
        
        attr_names = self.weekly_data['protected_attrs'][0].keys()
        
        for attr_name in attr_names:
            # Get values for this attribute
            attr_values = np.array([
                attrs.get(attr_name, 'unknown')
                for attrs in self.weekly_data['protected_attrs']
            ])
            
            # Calculate MAE for each group
            unique_groups = np.unique(attr_values)
            group_maes = []
            
            for group in unique_groups:
                mask = attr_values == group
                if mask.sum() < 10:  # Need minimum samples
                    continue
                
                group_mae = np.mean(np.abs(y_true[mask] - y_pred[mask]))
                group_maes.append(group_mae)
            
            if len(group_maes) >= 2:
                disparity_ratio = max(group_maes) / min(group_maes)
                disparity_ratios[attr_name] = disparity_ratio
        
        return disparity_ratios
    
    def check_fairness_alert(
        self,
        consecutive_weeks: int = 2
    ) -> Tuple[bool, List[str]]:
        """
        Check if fairness violations persist.
        
        Args:
            consecutive_weeks: Number of weeks threshold
            
        Returns:
            Tuple of (alert, list of failing attributes)
        """
        fairness = self.calculate_weekly_fairness()
        
        failing = [
            attr for attr, ratio in fairness.items()
            if ratio > self.disparity_threshold
        ]
        
        # In production, track history across weeks
        # Simplified here: alert if any violations
        return len(failing) > 0, failing
    
    def reset_weekly_data(self):
        """Reset weekly tracking data."""
        self.weekly_data = {
            'predictions': [],
            'actuals': [],
            'protected_attrs': []
        }


# ============================================================================
# ALERTING SYSTEM
# ============================================================================

class AlertManager:
    """
    Manages alerts for drift and fairness violations.
    """
    
    @staticmethod
    def send_drift_alert(
        feature: str,
        psi_value: float,
        recipients: List[str]
    ):
        """
        Send alert for data drift.
        
        Args:
            feature: Feature with drift
            psi_value: PSI value
            recipients: Email addresses
        """
        subject = f"[ML Alert] Data Drift Detected: {feature}"
        message = f"""
Data drift detected in production model.

Feature: {feature}
PSI Value: {psi_value:.3f}
Threshold: 0.2

Action Required:
1. Review recent data quality
2. Check for data pipeline issues
3. Consider model retraining

Timestamp: {datetime.utcnow().isoformat()}
        """
        
        AlertManager._send_email(subject, message, recipients)
        logger.warning(f"Data drift alert sent for {feature} (PSI={psi_value:.3f})")
    
    @staticmethod
    def send_performance_alert(
        current_mae: float,
        baseline_mae: float,
        recipients: List[str]
    ):
        """
        Send alert for performance degradation.
        
        Args:
            current_mae: Current MAE
            baseline_mae: Baseline MAE
            recipients: Email addresses
        """
        subject = "[ML Alert] Model Performance Degradation"
        message = f"""
Model performance has degraded significantly.

Current MAE: {current_mae:.3f}
Baseline MAE: {baseline_mae:.3f}
Degradation: {((current_mae - baseline_mae) / baseline_mae * 100):.1f}%

Action Required:
1. Investigate recent data changes
2. Review model predictions
3. Consider model retraining

Timestamp: {datetime.utcnow().isoformat()}
        """
        
        AlertManager._send_email(subject, message, recipients)
        logger.warning(f"Performance alert sent (MAE={current_mae:.3f})")
    
    @staticmethod
    def send_fairness_alert(
        failing_attributes: List[str],
        disparity_ratios: Dict[str, float],
        recipients: List[str]
    ):
        """
        Send alert for fairness violations.
        
        Args:
            failing_attributes: Attributes with violations
            disparity_ratios: Disparity ratios by attribute
            recipients: Email addresses
        """
        subject = "[ML Alert] Fairness Violation Detected"
        message = f"""
Fairness violations detected in production model.

Failing Attributes: {', '.join(failing_attributes)}
Threshold: 1.2

Disparity Ratios:
{chr(10).join(f"  {attr}: {ratio:.3f}" for attr, ratio in disparity_ratios.items())}

Action Required:
1. Review model predictions by subgroup
2. Analyze for systematic bias
3. Consider model retraining with bias mitigation

Timestamp: {datetime.utcnow().isoformat()}
        """
        
        AlertManager._send_email(subject, message, recipients)
        logger.warning(f"Fairness alert sent for {failing_attributes}")
    
    @staticmethod
    def _send_email(subject: str, message: str, recipients: List[str]):
        """Send email alert."""
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False
            )
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")


# ============================================================================
# COMPLETE MONITORING PIPELINE
# ============================================================================

class MonitoringPipeline:
    """
    Complete monitoring pipeline for production models.
    """
    
    def __init__(
        self,
        model_registry: ModelRegistry,
        reference_data: pd.DataFrame,
        alert_recipients: List[str]
    ):
        """
        Initialize monitoring pipeline.
        
        Args:
            model_registry: Model registry instance
            reference_data: Reference dataset for drift detection
            alert_recipients: Email addresses for alerts
        """
        self.model_registry = model_registry
        self.reference_data = reference_data
        self.alert_recipients = alert_recipients
        
        self.drift_detector = DriftDetector()
        self.performance_monitor = PerformanceMonitor()
        self.fairness_monitor = FairnessMonitor()
        self.alert_manager = AlertManager()
    
    def check_all(self, current_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Run all monitoring checks.
        
        Args:
            current_data: Current production data
            
        Returns:
            Summary of all checks
        """
        results = {}
        
        # 1. Data drift
        drift_scores = self.drift_detector.calculate_feature_drift(
            self.reference_data,
            current_data
        )
        has_drift, drifted_features = self.drift_detector.detect_drift_alert(drift_scores)
        results['data_drift'] = {
            'has_drift': has_drift,
            'drifted_features': drifted_features,
            'drift_scores': drift_scores
        }
        
        if has_drift:
            for feature in drifted_features:
                self.alert_manager.send_drift_alert(
                    feature,
                    drift_scores[feature],
                    self.alert_recipients
                )
        
        # 2. Performance drift
        prod_model = self.model_registry.get_production_model()
        if prod_model:
            baseline_mae = prod_model['metrics']['overall_mae']
            current_metrics = self.performance_monitor.calculate_rolling_metrics()
            has_perf_drift, reason = self.performance_monitor.check_performance_drift(
                baseline_mae,
                current_metrics['mae']
            )
            results['performance_drift'] = {
                'has_drift': has_perf_drift,
                'reason': reason,
                'current_mae': current_metrics['mae'],
                'baseline_mae': baseline_mae
            }
            
            if has_perf_drift:
                self.alert_manager.send_performance_alert(
                    current_metrics['mae'],
                    baseline_mae,
                    self.alert_recipients
                )
        
        # 3. Fairness monitoring
        disparity_ratios = self.fairness_monitor.calculate_weekly_fairness()
        has_fairness_issue, failing_attrs = self.fairness_monitor.check_fairness_alert()
        results['fairness'] = {
            'has_violations': has_fairness_issue,
            'failing_attributes': failing_attrs,
            'disparity_ratios': disparity_ratios
        }
        
        if has_fairness_issue:
            self.alert_manager.send_fairness_alert(
                failing_attrs,
                disparity_ratios,
                self.alert_recipients
            )
        
        return results


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == '__main__':
    """
    Example monitoring pipeline usage.
    """
    
    # Create sample registry
    registry = ModelRegistry()
    
    # Register a model
    model_record = ModelRecord(
        version='v12',
        status=ModelStatus.PRODUCTION,
        model_path='/models/v12.enc',
        training_data_hash='abc123',
        metrics=ModelMetrics(
            overall_mae=4.5,
            overall_brier=0.15,
            overall_calibration_error=0.08,
            subgroup_metrics={},
            max_disparity_ratio=1.15,
            training_date=datetime.utcnow(),
            evaluation_date=datetime.utcnow()
        ),
        feature_list=['attendance_rate', 'quiz_avg_60d'],
        owner='ml-team@school.edu',
        created_at=datetime.utcnow()
    )
    
    registry.register_model(model_record)
    
    # Check drift
    reference_data = pd.DataFrame({
        'attendance_rate': np.random.normal(0.9, 0.1, 1000),
        'quiz_avg_60d': np.random.normal(80, 10, 1000)
    })
    
    current_data = pd.DataFrame({
        'attendance_rate': np.random.normal(0.85, 0.1, 100),  # Slight drift
        'quiz_avg_60d': np.random.normal(78, 10, 100)  # Slight drift
    })
    
    drift_detector = DriftDetector()
    drift_scores = drift_detector.calculate_feature_drift(reference_data, current_data)
    
    print("Drift Scores:")
    for feature, psi in drift_scores.items():
        status = "OK" if psi < 0.1 else "MONITOR" if psi < 0.2 else "ALERT"
        print(f"  {feature}: PSI={psi:.3f} [{status}]")
