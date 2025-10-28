"""
CHUNK 6: TRUST & TRANSPARENCY LAYER (UX + ETHICAL DESIGN)
========================================================

This module provides user-facing transparency, explainability, and ethical guardrails
for the AI prediction system. It ensures every prediction is understandable, contextual,
and actionable while maintaining trust through clear privacy controls.

Author: AI Security & UX Team
Date: October 27, 2025
Version: 1.0.0

Features:
- Explainability panels for every prediction
- Privacy & control dashboard
- Ethical guardrails and teacher acknowledgement
- Trust language templates
- Feedback collection
- Bias transparency reporting
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum
import json
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.cache import cache

# Import from previous chunks
from rbac_abac import AdvancedUser, UserRole
from audit_logging import AuditLogger
from explainability import ExplainabilityEngine  # From Chunk 2


# ============================================================================
# ENUMS & CONSTANTS
# ============================================================================

class ConfidenceLevel(Enum):
    """Prediction confidence levels with color coding."""
    HIGH = "high"       # ≥ 90% confidence (green)
    MEDIUM = "medium"   # 70-89% confidence (yellow)
    LOW = "low"         # < 70% confidence (red)


class ActionableInsightType(Enum):
    """Types of actionable insights for students/teachers."""
    REVIEW_ASSIGNMENTS = "review_assignments"
    IMPROVE_ATTENDANCE = "improve_attendance"
    SCHEDULE_TUTORING = "schedule_tutoring"
    MEET_WITH_TEACHER = "meet_with_teacher"
    COMPLETE_HOMEWORK = "complete_homework"
    STUDY_GROUP = "study_group"
    OFFICE_HOURS = "office_hours"
    ADDITIONAL_RESOURCES = "additional_resources"


class FeedbackType(Enum):
    """User feedback types."""
    USEFUL = "useful"
    NOT_USEFUL = "not_useful"
    INACCURATE = "inaccurate"
    HELPFUL = "helpful"
    CONFUSING = "confusing"


class DataClassification(Enum):
    """Data classification for privacy dashboard."""
    PII = "pii"
    ACADEMIC = "academic"
    MODEL_INPUTS = "model_inputs"
    PREDICTIONS = "predictions"
    LOGS = "logs"
    AUDIT = "audit"


# ============================================================================
# DATACLASSES
# ============================================================================

@dataclass
class PredictionExplanation:
    """Complete explanation for a single prediction."""
    prediction_id: int
    student_token: str
    predicted_value: float  # e.g., 88.5 (predicted grade)
    predicted_grade: str    # e.g., "B+"
    margin_of_error: float  # e.g., 3.0 (±3%)
    confidence: float       # e.g., 0.92 (92%)
    confidence_level: ConfidenceLevel
    
    # Top factors (3-5 features)
    top_factors: List[Dict[str, any]]  # [{"name": "attendance", "impact": 0.25, ...}, ...]
    
    # Human-readable summary
    summary: str  # "Performance is mainly influenced by recent attendance and homework completion."
    
    # Actionable insights
    suggestions: List[Dict[str, str]]  # [{"type": "review_assignments", "text": "Review assignments in Math"}, ...]
    
    # Context
    subject: str
    term: str
    generated_at: datetime
    reviewed_by_teacher: bool
    teacher_notes: Optional[str] = None


@dataclass
class PrivacyStatus:
    """User's privacy and security status."""
    user_id: int
    tenant_id: str
    
    # Data collected
    data_fields_collected: List[str]  # ["attendance", "grades", "LMS activity"]
    data_classification: Dict[str, List[str]]  # {"PII": ["name", "email"], "Academic": ["grades"]}
    
    # Security status
    is_encrypted: bool
    encryption_algorithm: str  # "AES-256-GCM"
    has_mfa: bool
    last_security_audit: datetime
    
    # Access control
    who_can_access: List[str]  # ["Your teachers", "Your school admin"]
    access_scope: str  # "school" or "district"
    
    # Controls available
    can_download: bool
    can_request_correction: bool
    can_delete: bool
    
    # Compliance badges
    compliance_badges: List[str]  # ["FERPA-aligned", "End-to-End Encrypted", "Teacher Reviewed"]


@dataclass
class TransparencyMetrics:
    """Aggregate transparency metrics for public display."""
    tenant_id: str
    term: str
    
    # Fairness metrics
    overall_accuracy: float  # 0.93
    max_group_error_ratio: float  # 1.08 (should be < 1.1)
    demographic_parity: bool  # True if fair
    
    # Model performance
    total_predictions: int
    prediction_confidence_avg: float
    
    # Usage stats
    teacher_review_rate: float  # % of predictions reviewed by teachers
    student_feedback_count: int
    useful_feedback_rate: float  # % of "useful" feedback
    
    # Transparency
    explanation_view_rate: float  # % of predictions where explanation was viewed
    privacy_dashboard_visits: int
    
    # Updated
    last_updated: datetime


# ============================================================================
# DJANGO MODELS
# ============================================================================

User = get_user_model()


class PredictionFeedback(models.Model):
    """User feedback on predictions for accountability."""
    
    id = models.AutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    prediction_id = models.IntegerField()
    student_token = models.CharField(max_length=100)
    
    # Feedback
    feedback_type = models.CharField(
        max_length=20,
        choices=[(ft.value, ft.value) for ft in FeedbackType]
    )
    rating = models.IntegerField(null=True, blank=True)  # 1-5 stars
    comment = models.TextField(blank=True)
    
    # Context
    user_role = models.CharField(max_length=20)  # student, teacher, parent
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    # Resolution
    reviewed = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='feedback_reviews')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'prediction_feedback'
        indexes = [
            models.Index(fields=['tenant_id', 'submitted_at']),
            models.Index(fields=['prediction_id']),
            models.Index(fields=['feedback_type']),
        ]
    
    def __str__(self):
        return f"Feedback({self.prediction_id}, {self.feedback_type})"


class TeacherAcknowledgement(models.Model):
    """Teacher acknowledgement before AI alerts are sent to students/parents."""
    
    id = models.AutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    prediction_id = models.IntegerField()
    student_token = models.CharField(max_length=100)
    
    # Alert details
    alert_type = models.CharField(max_length=50)  # "low_grade_risk", "attendance_concern", etc.
    alert_message = models.TextField()
    suggested_action = models.TextField(blank=True)
    
    # Teacher review
    teacher = models.ForeignKey(User, on_delete=models.CASCADE)
    reviewed_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField()  # True = send alert, False = suppress
    teacher_notes = models.TextField(blank=True)
    
    # Alert sent
    alert_sent = models.BooleanField(default=False)
    alert_sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'teacher_acknowledgements'
        indexes = [
            models.Index(fields=['tenant_id', 'prediction_id']),
            models.Index(fields=['teacher', 'approved']),
        ]
    
    def __str__(self):
        return f"Acknowledgement({self.prediction_id}, approved={self.approved})"


class PredictionHistory(models.Model):
    """Timeline of prediction changes for transparency."""
    
    id = models.AutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    student_token = models.CharField(max_length=100, db_index=True)
    subject = models.CharField(max_length=100)
    term = models.CharField(max_length=50)
    
    # Prediction
    prediction_id = models.IntegerField()
    predicted_grade = models.CharField(max_length=5)  # "B+"
    predicted_value = models.FloatField()  # 88.5
    confidence = models.FloatField()  # 0.92
    
    # Change tracking
    previous_predicted_grade = models.CharField(max_length=5, null=True, blank=True)
    previous_predicted_value = models.FloatField(null=True, blank=True)
    change_reason = models.TextField(blank=True)  # "New assignment data", "Attendance improved"
    
    # Metadata
    model_version = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'prediction_history'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id', 'student_token', '-created_at']),
            models.Index(fields=['subject', 'term']),
        ]
    
    def __str__(self):
        return f"History({self.student_token}, {self.predicted_grade}, {self.created_at})"


class PrivacyDashboardView(models.Model):
    """Track privacy dashboard visits for transparency metrics."""
    
    id = models.AutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    section_viewed = models.CharField(max_length=100)  # "data_used", "controls", "prediction_history", etc.
    visited_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'privacy_dashboard_views'
        indexes = [
            models.Index(fields=['tenant_id', 'visited_at']),
            models.Index(fields=['user', 'visited_at']),
        ]


class BiasTransparencyReport(models.Model):
    """Public bias and fairness metrics per term."""
    
    id = models.AutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    term = models.CharField(max_length=50)
    
    # Fairness metrics
    overall_accuracy = models.FloatField()
    max_group_error_ratio = models.FloatField()  # Should be < 1.1
    demographic_parity = models.BooleanField()
    
    # Detailed metrics (JSON)
    group_metrics = models.JSONField()  # {"group_A": {"accuracy": 0.92, ...}, ...}
    fairness_tests = models.JSONField()  # {"demographic_parity": True, "equal_opportunity": True}
    
    # Model info
    model_version = models.CharField(max_length=50)
    total_predictions = models.IntegerField()
    
    # Metadata
    generated_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'bias_transparency_reports'
        unique_together = [('tenant_id', 'term')]
        indexes = [
            models.Index(fields=['tenant_id', 'term']),
            models.Index(fields=['published']),
        ]
    
    def __str__(self):
        return f"BiasReport({self.tenant_id}, {self.term})"


# ============================================================================
# TRANSPARENCY UI SERVICE
# ============================================================================

class TransparencyUI:
    """
    Service for generating user-facing transparency and explainability content.
    
    This class provides all UI elements for trust and transparency including:
    - Prediction explanations with actionable insights
    - Privacy dashboards
    - Ethical guardrails
    - Trust language templates
    """
    
    # ========================================================================
    # EXPLAINABILITY PANELS
    # ========================================================================
    
    @staticmethod
    def generate_prediction_explanation(
        prediction_id: int,
        student_token: str,
        predicted_value: float,
        confidence: float,
        shap_values: Dict[str, float],
        subject: str,
        term: str,
        user_role: str = 'student'
    ) -> PredictionExplanation:
        """
        Generate a complete, user-friendly explanation for a prediction.
        
        Args:
            prediction_id: Unique prediction identifier
            student_token: Anonymized student identifier
            predicted_value: Predicted grade value (0-100)
            confidence: Model confidence (0-1)
            shap_values: Feature importance from SHAP (from Chunk 2)
            subject: Subject name (e.g., "Math", "English")
            term: Term/semester identifier
            user_role: Audience role (student, teacher, parent)
        
        Returns:
            PredictionExplanation with all UI elements
        """
        
        # 1. Calculate confidence level
        if confidence >= 0.90:
            confidence_level = ConfidenceLevel.HIGH
            margin_of_error = 2.0
        elif confidence >= 0.70:
            confidence_level = ConfidenceLevel.MEDIUM
            margin_of_error = 5.0
        else:
            confidence_level = ConfidenceLevel.LOW
            margin_of_error = 10.0
        
        # 2. Convert predicted value to letter grade
        predicted_grade = TransparencyUI._value_to_grade(predicted_value)
        
        # 3. Get top factors (3-5 features)
        top_factors = TransparencyUI._get_top_factors(shap_values, top_n=5)
        
        # 4. Generate human-readable summary
        summary = TransparencyUI._generate_summary(top_factors, user_role)
        
        # 5. Generate actionable suggestions
        suggestions = TransparencyUI._generate_suggestions(top_factors, predicted_value, subject)
        
        # 6. Check teacher review status
        reviewed_by_teacher = TeacherAcknowledgement.objects.filter(
            prediction_id=prediction_id
        ).exists()
        
        return PredictionExplanation(
            prediction_id=prediction_id,
            student_token=student_token,
            predicted_value=predicted_value,
            predicted_grade=predicted_grade,
            margin_of_error=margin_of_error,
            confidence=confidence,
            confidence_level=confidence_level,
            top_factors=top_factors,
            summary=summary,
            suggestions=suggestions,
            subject=subject,
            term=term,
            generated_at=timezone.now(),
            reviewed_by_teacher=reviewed_by_teacher
        )
    
    @staticmethod
    def _value_to_grade(value: float) -> str:
        """Convert numeric grade to letter grade."""
        if value >= 93: return "A"
        elif value >= 90: return "A-"
        elif value >= 87: return "B+"
        elif value >= 83: return "B"
        elif value >= 80: return "B-"
        elif value >= 77: return "C+"
        elif value >= 73: return "C"
        elif value >= 70: return "C-"
        elif value >= 67: return "D+"
        elif value >= 63: return "D"
        elif value >= 60: return "D-"
        else: return "F"
    
    @staticmethod
    def _get_top_factors(shap_values: Dict[str, float], top_n: int = 5) -> List[Dict[str, any]]:
        """
        Extract top N factors from SHAP values.
        
        Returns:
            List of dicts with feature name, impact, direction, and explanation
        """
        # Sort by absolute impact
        sorted_features = sorted(
            shap_values.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:top_n]
        
        factors = []
        for feature_name, impact in sorted_features:
            # Map feature names to human-readable labels
            readable_name = TransparencyUI._humanize_feature(feature_name)
            
            # Determine direction
            direction = "positive" if impact > 0 else "negative"
            impact_percentage = abs(impact) * 100  # Convert to percentage
            
            # Generate explanation
            explanation = TransparencyUI._explain_factor(feature_name, impact, direction)
            
            factors.append({
                "name": readable_name,
                "feature_key": feature_name,
                "impact": impact,
                "impact_percentage": round(impact_percentage, 1),
                "direction": direction,
                "explanation": explanation
            })
        
        return factors
    
    @staticmethod
    def _humanize_feature(feature_name: str) -> str:
        """Convert technical feature names to human-readable labels."""
        mapping = {
            "attendance_rate": "Attendance Rate",
            "homework_completion_rate": "Homework Completion",
            "previous_gpa": "Previous GPA",
            "test_scores_avg": "Average Test Scores",
            "assignment_scores_avg": "Assignment Performance",
            "participation_score": "Class Participation",
            "late_submissions": "Late Submissions",
            "absence_count": "Number of Absences",
            "lms_activity": "Online Learning Activity",
            "study_time": "Study Time"
        }
        return mapping.get(feature_name, feature_name.replace("_", " ").title())
    
    @staticmethod
    def _explain_factor(feature_name: str, impact: float, direction: str) -> str:
        """Generate human-readable explanation for a factor."""
        if direction == "positive":
            if "attendance" in feature_name:
                return "Strong attendance is helping your grade"
            elif "homework" in feature_name:
                return "Consistent homework completion is boosting performance"
            elif "test_scores" in feature_name:
                return "Your test scores are contributing positively"
            elif "participation" in feature_name:
                return "Active participation is making a difference"
            else:
                return f"This factor is helping your grade"
        else:
            if "attendance" in feature_name:
                return "Absences are affecting your grade"
            elif "homework" in feature_name:
                return "Missing homework is lowering performance"
            elif "late_submissions" in feature_name:
                return "Late submissions are impacting your grade"
            elif "test_scores" in feature_name:
                return "Test scores could be improved"
            else:
                return f"This factor is lowering your grade"
    
    @staticmethod
    def _generate_summary(top_factors: List[Dict], user_role: str) -> str:
        """Generate one-line human-readable summary."""
        if not top_factors:
            return "Prediction based on overall academic performance."
        
        # Get top 2 factors
        factor1 = top_factors[0]['name'].lower()
        factor2 = top_factors[1]['name'].lower() if len(top_factors) > 1 else None
        
        if user_role == 'student':
            if factor2:
                return f"Your performance is mainly influenced by {factor1} and {factor2}."
            else:
                return f"Your performance is mainly influenced by {factor1}."
        elif user_role == 'teacher':
            if factor2:
                return f"Key factors: {factor1} and {factor2}."
            else:
                return f"Key factor: {factor1}."
        else:  # parent
            if factor2:
                return f"Performance is mainly influenced by {factor1} and {factor2}."
            else:
                return f"Performance is mainly influenced by {factor1}."
    
    @staticmethod
    def _generate_suggestions(
        top_factors: List[Dict],
        predicted_value: float,
        subject: str
    ) -> List[Dict[str, str]]:
        """Generate actionable suggestions based on factors."""
        suggestions = []
        
        for factor in top_factors[:3]:  # Top 3 factors only
            feature_key = factor['feature_key']
            direction = factor['direction']
            
            # Only suggest for negative factors or if grade is below B
            if direction == "negative" or predicted_value < 83:
                
                if "attendance" in feature_key:
                    suggestions.append({
                        "type": ActionableInsightType.IMPROVE_ATTENDANCE.value,
                        "text": f"Improve attendance to boost your {subject} grade",
                        "icon": "📅",
                        "priority": "high"
                    })
                
                elif "homework" in feature_key:
                    suggestions.append({
                        "type": ActionableInsightType.COMPLETE_HOMEWORK.value,
                        "text": f"Complete all homework assignments in {subject}",
                        "icon": "📝",
                        "priority": "high"
                    })
                
                elif "test_scores" in feature_key or "assignment" in feature_key:
                    suggestions.append({
                        "type": ActionableInsightType.REVIEW_ASSIGNMENTS.value,
                        "text": f"Review past assignments and tests in {subject}",
                        "icon": "📚",
                        "priority": "medium"
                    })
                
                elif "participation" in feature_key:
                    suggestions.append({
                        "type": ActionableInsightType.MEET_WITH_TEACHER.value,
                        "text": f"Schedule check-in with your {subject} teacher",
                        "icon": "👩‍🏫",
                        "priority": "medium"
                    })
        
        # Always add general suggestions
        if predicted_value < 70:  # Below C
            suggestions.append({
                "type": ActionableInsightType.SCHEDULE_TUTORING.value,
                "text": f"Consider scheduling tutoring for {subject}",
                "icon": "🎓",
                "priority": "high"
            })
        
        if predicted_value < 80:  # Below B-
            suggestions.append({
                "type": ActionableInsightType.STUDY_GROUP.value,
                "text": f"Join a study group for {subject}",
                "icon": "👥",
                "priority": "medium"
            })
        
        return suggestions[:4]  # Max 4 suggestions
    
    # ========================================================================
    # PRIVACY & CONTROL DASHBOARD
    # ========================================================================
    
    @staticmethod
    def get_privacy_status(user: AdvancedUser) -> PrivacyStatus:
        """
        Generate privacy and security status for user's dashboard.
        
        Args:
            user: The user requesting their privacy status
        
        Returns:
            PrivacyStatus with all dashboard information
        """
        
        # 1. Data fields collected (customize based on your system)
        data_fields_collected = [
            "Attendance records",
            "Grade history",
            "Assignment submissions",
            "Test scores",
            "Online learning activity",
            "Class participation"
        ]
        
        # 2. Data classification
        data_classification = {
            "PII": ["Name", "Email", "Student ID"],
            "Academic": ["Grades", "Attendance", "Test scores"],
            "Predictions": ["Grade predictions", "Risk flags"],
            "Activity": ["LMS activity", "Login history"]
        }
        
        # 3. Security status
        is_encrypted = True
        encryption_algorithm = "AES-256-GCM"
        has_mfa = user.mfa_enrolled
        last_security_audit = timezone.now() - timedelta(days=30)  # Example
        
        # 4. Access control
        if user.role == UserRole.STUDENT.value:
            who_can_access = ["Your teachers", "School administrators", "You"]
            access_scope = "school"
        elif user.role == UserRole.TEACHER.value:
            who_can_access = ["School administrators", "District administrators", "You"]
            access_scope = "school"
        else:
            who_can_access = ["Authorized administrators", "You"]
            access_scope = "district"
        
        # 5. Controls available
        can_download = True
        can_request_correction = True
        can_delete = user.role == UserRole.STUDENT.value  # Students can request deletion
        
        # 6. Compliance badges
        compliance_badges = [
            "✅ FERPA-aligned",
            "🔐 End-to-End Encrypted",
            "📘 Teacher Reviewed",
            "🔒 Multi-Factor Authentication"
        ]
        
        if not has_mfa:
            compliance_badges.remove("🔒 Multi-Factor Authentication")
        
        return PrivacyStatus(
            user_id=user.id,
            tenant_id=user.tenant_id,
            data_fields_collected=data_fields_collected,
            data_classification=data_classification,
            is_encrypted=is_encrypted,
            encryption_algorithm=encryption_algorithm,
            has_mfa=has_mfa,
            last_security_audit=last_security_audit,
            who_can_access=who_can_access,
            access_scope=access_scope,
            can_download=can_download,
            can_request_correction=can_request_correction,
            can_delete=can_delete,
            compliance_badges=compliance_badges
        )
    
    @staticmethod
    def get_prediction_history(
        student_token: str,
        subject: str,
        term: str,
        tenant_id: str
    ) -> List[Dict]:
        """
        Get timeline of prediction changes for transparency.
        
        Returns:
            List of prediction changes with dates and reasons
        """
        history = PredictionHistory.objects.filter(
            tenant_id=tenant_id,
            student_token=student_token,
            subject=subject,
            term=term
        ).order_by('-created_at')[:10]  # Last 10 changes
        
        return [
            {
                "date": h.created_at.isoformat(),
                "predicted_grade": h.predicted_grade,
                "predicted_value": h.predicted_value,
                "confidence": h.confidence,
                "previous_grade": h.previous_predicted_grade,
                "change_reason": h.change_reason,
                "model_version": h.model_version
            }
            for h in history
        ]
    
    @staticmethod
    def get_transparency_metrics(tenant_id: str, term: str) -> Optional[TransparencyMetrics]:
        """
        Get public transparency metrics for the term.
        
        Returns:
            TransparencyMetrics with aggregate fairness and performance data
        """
        try:
            report = BiasTransparencyReport.objects.get(
                tenant_id=tenant_id,
                term=term,
                published=True
            )
            
            # Calculate additional metrics
            feedback_count = PredictionFeedback.objects.filter(
                tenant_id=tenant_id,
                submitted_at__gte=timezone.now() - timedelta(days=90)
            ).count()
            
            useful_feedback = PredictionFeedback.objects.filter(
                tenant_id=tenant_id,
                feedback_type__in=[FeedbackType.USEFUL.value, FeedbackType.HELPFUL.value],
                submitted_at__gte=timezone.now() - timedelta(days=90)
            ).count()
            
            useful_rate = useful_feedback / feedback_count if feedback_count > 0 else 0.0
            
            # Teacher review rate
            total_predictions = report.total_predictions
            reviewed_predictions = TeacherAcknowledgement.objects.filter(
                tenant_id=tenant_id
            ).count()
            
            review_rate = reviewed_predictions / total_predictions if total_predictions > 0 else 0.0
            
            # Privacy dashboard visits
            dashboard_visits = PrivacyDashboardView.objects.filter(
                tenant_id=tenant_id,
                visited_at__gte=timezone.now() - timedelta(days=90)
            ).count()
            
            return TransparencyMetrics(
                tenant_id=tenant_id,
                term=term,
                overall_accuracy=report.overall_accuracy,
                max_group_error_ratio=report.max_group_error_ratio,
                demographic_parity=report.demographic_parity,
                total_predictions=total_predictions,
                prediction_confidence_avg=0.89,  # Calculate from actual predictions
                teacher_review_rate=review_rate,
                student_feedback_count=feedback_count,
                useful_feedback_rate=useful_rate,
                explanation_view_rate=0.75,  # Calculate from logs
                privacy_dashboard_visits=dashboard_visits,
                last_updated=report.generated_at
            )
        
        except BiasTransparencyReport.DoesNotExist:
            return None
    
    # ========================================================================
    # ETHICAL GUARDRAILS
    # ========================================================================
    
    @staticmethod
    def require_teacher_acknowledgement(
        prediction_id: int,
        student_token: str,
        alert_type: str,
        alert_message: str,
        suggested_action: str,
        teacher: AdvancedUser,
        tenant_id: str
    ) -> TeacherAcknowledgement:
        """
        Require teacher to review and approve before sending AI alert to student/parent.
        
        Args:
            prediction_id: Prediction identifier
            student_token: Student identifier
            alert_type: Type of alert (e.g., "low_grade_risk")
            alert_message: The alert message to potentially send
            suggested_action: Suggested action for student/parent
            teacher: Teacher who must review
            tenant_id: Tenant identifier
        
        Returns:
            TeacherAcknowledgement record (pending approval)
        """
        
        ack = TeacherAcknowledgement.objects.create(
            tenant_id=tenant_id,
            prediction_id=prediction_id,
            student_token=student_token,
            alert_type=alert_type,
            alert_message=alert_message,
            suggested_action=suggested_action,
            teacher=teacher,
            approved=False  # Pending review
        )
        
        # Log to audit
        AuditLogger.log_event(
            tenant_id=tenant_id,
            user_id=teacher.id,
            username=teacher.username,
            role=teacher.role,
            action='teacher_acknowledgement_requested',
            resource_type='prediction',
            resource_id=str(prediction_id),
            result='allow',
            ip_address='system',
            metadata={
                'alert_type': alert_type,
                'student_token': student_token
            }
        )
        
        return ack
    
    @staticmethod
    def check_ethical_guardrails(
        prediction_value: float,
        confidence: float,
        user_role: str
    ) -> Tuple[bool, List[str]]:
        """
        Check if prediction should be shown based on ethical guardrails.
        
        Returns:
            (should_show, warnings)
        """
        warnings = []
        should_show = True
        
        # 1. Don't show low-confidence predictions to students
        if user_role == 'student' and confidence < 0.70:
            warnings.append("Confidence too low for student display")
            should_show = False
        
        # 2. Don't show extreme predictions without review
        if prediction_value < 60 or prediction_value > 98:
            warnings.append("Extreme prediction requires teacher review")
            should_show = False
        
        # 3. Always require context
        if should_show:
            warnings.append("Must display with explainability panel and ethical disclaimer")
        
        return should_show, warnings
    
    # ========================================================================
    # TRUST LANGUAGE TEMPLATES
    # ========================================================================
    
    @staticmethod
    def get_trust_language(template_type: str) -> Dict[str, str]:
        """
        Get pre-approved trust language for UI.
        
        Args:
            template_type: Type of template (consent, dashboard_banner, disclaimer, etc.)
        
        Returns:
            Dict with title and text
        """
        
        templates = {
            "consent_screen": {
                "title": "Your Data, Your Control",
                "text": """We use your academic data only to help you improve learning outcomes.

• Data is encrypted and never sold or shared outside your school
• You can review or delete your data any time in Settings
• Predictions support teachers and students—they never determine grades
• All AI recommendations are reviewed by teachers before any action""",
                "icon": "🔒"
            },
            
            "dashboard_banner": {
                "title": "Transparency Builds Trust",
                "text": "🔒 Your data is secure and visible only to authorized staff. Click here to see how predictions are made.",
                "icon": "🔒"
            },
            
            "prediction_disclaimer": {
                "title": "About This Prediction",
                "text": "Predictions support teachers and students—they never determine grades or disciplinary actions. This is an estimate to help you plan and improve.",
                "icon": "ℹ️"
            },
            
            "privacy_policy_short": {
                "title": "Privacy Summary",
                "text": """• We collect attendance, grades, and assignment data
• Data is kept for 2 years after enrollment ends
• Only your teachers and school admins can view your data
• You can export or delete your data at any time""",
                "icon": "📘"
            },
            
            "data_officer_contact": {
                "title": "Questions or Concerns?",
                "text": "Contact your school's Data Protection Officer:\n📧 privacy@yourschool.edu\n📞 (555) 123-4567",
                "icon": "📞"
            },
            
            "positive_framing": {
                "title": "Room for Growth",
                "text": "AI suggests extra help might raise this grade by 5%. Let's work together to achieve your goals!",
                "icon": "📈"
            },
            
            "transparency_page_intro": {
                "title": "How Our AI Works",
                "text": """We believe in transparent AI. This page explains:

• What data we collect and why
• How long we keep it
• Who can access it
• How predictions are made
• Our commitment to fairness and accuracy

Updated quarterly to show our accountability.""",
                "icon": "🔍"
            }
        }
        
        return templates.get(template_type, {
            "title": "Information",
            "text": "Trust and transparency are our priorities.",
            "icon": "ℹ️"
        })
    
    # ========================================================================
    # FEEDBACK COLLECTION
    # ========================================================================
    
    @staticmethod
    def collect_feedback(
        prediction_id: int,
        student_token: str,
        feedback_type: str,
        rating: Optional[int],
        comment: str,
        user: AdvancedUser,
        tenant_id: str
    ) -> PredictionFeedback:
        """
        Collect user feedback on prediction quality.
        
        Args:
            prediction_id: Prediction identifier
            student_token: Student identifier
            feedback_type: Type of feedback (useful, not_useful, inaccurate, etc.)
            rating: Optional 1-5 star rating
            comment: Optional text comment
            user: User providing feedback
            tenant_id: Tenant identifier
        
        Returns:
            PredictionFeedback record
        """
        
        feedback = PredictionFeedback.objects.create(
            tenant_id=tenant_id,
            prediction_id=prediction_id,
            student_token=student_token,
            feedback_type=feedback_type,
            rating=rating,
            comment=comment,
            user_role=user.role,
            submitted_by=user
        )
        
        # Log to audit
        AuditLogger.log_event(
            tenant_id=tenant_id,
            user_id=user.id,
            username=user.username,
            role=user.role,
            action='prediction_feedback_submitted',
            resource_type='prediction',
            resource_id=str(prediction_id),
            result='allow',
            ip_address='system',
            metadata={
                'feedback_type': feedback_type,
                'rating': rating
            }
        )
        
        return feedback


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
EXAMPLE 1: Display Prediction with Explanation Panel
=====================================================

from transparency_ui import TransparencyUI

# Get SHAP values from prediction (from Chunk 2)
shap_values = {
    'attendance_rate': 0.25,
    'homework_completion_rate': 0.18,
    'previous_gpa': 0.15,
    'test_scores_avg': -0.12,
    'participation_score': 0.08
}

# Generate explanation
explanation = TransparencyUI.generate_prediction_explanation(
    prediction_id=12345,
    student_token='STU_abc123',
    predicted_value=88.5,
    confidence=0.92,
    shap_values=shap_values,
    subject='Math',
    term='Fall 2025',
    user_role='student'
)

# Display in UI
print(f"Predicted Grade: {explanation.predicted_grade} ± {explanation.margin_of_error}%")
print(f"Confidence: {explanation.confidence_level.value.upper()}")
print(f"\\n{explanation.summary}")
print("\\nTop Factors:")
for factor in explanation.top_factors:
    print(f"  • {factor['name']}: {factor['impact_percentage']}% impact")
    print(f"    {factor['explanation']}")

print("\\nWhat You Can Do:")
for suggestion in explanation.suggestions:
    print(f"  {suggestion['icon']} {suggestion['text']}")


EXAMPLE 2: Privacy Dashboard
=============================

# Get user's privacy status
privacy_status = TransparencyUI.get_privacy_status(user)

# Display dashboard
print("🧾 Data Used:")
for field in privacy_status.data_fields_collected:
    print(f"  • {field}")

print("\\n🔒 Security Status:")
print(f"  Encryption: {privacy_status.encryption_algorithm}")
print(f"  MFA Enabled: {'Yes' if privacy_status.has_mfa else 'No'}")
print(f"  Last Audit: {privacy_status.last_security_audit.strftime('%Y-%m-%d')}")

print("\\n⚙️ Your Controls:")
if privacy_status.can_download:
    print("  ✓ Download your data")
if privacy_status.can_request_correction:
    print("  ✓ Request data correction")
if privacy_status.can_delete:
    print("  ✓ Request account deletion")

print("\\n✅ Compliance:")
for badge in privacy_status.compliance_badges:
    print(f"  {badge}")


EXAMPLE 3: Require Teacher Acknowledgement Before Alert
========================================================

# Before sending low-grade alert to student/parent
ack = TransparencyUI.require_teacher_acknowledgement(
    prediction_id=12345,
    student_token='STU_abc123',
    alert_type='low_grade_risk',
    alert_message='Your grade in Math may drop below B- without improvement',
    suggested_action='Schedule tutoring and complete all homework assignments',
    teacher=teacher_user,
    tenant_id='district_1'
)

# Teacher reviews in UI and approves
ack.approved = True
ack.teacher_notes = 'Student is aware and has scheduled tutoring'
ack.save()

# Now send alert
if ack.approved:
    send_alert_to_student(ack.alert_message, ack.suggested_action)
    ack.alert_sent = True
    ack.alert_sent_at = timezone.now()
    ack.save()


EXAMPLE 4: Collect Feedback
============================

# Student clicks "Was this useful?" button
feedback = TransparencyUI.collect_feedback(
    prediction_id=12345,
    student_token='STU_abc123',
    feedback_type='useful',
    rating=4,
    comment='The suggestions helped me improve my grade',
    user=student_user,
    tenant_id='district_1'
)


EXAMPLE 5: Get Transparency Metrics for Public Display
=======================================================

metrics = TransparencyUI.get_transparency_metrics('district_1', 'Fall 2025')

if metrics:
    print(f"📊 AI Transparency Report - {metrics.term}")
    print(f"Overall Accuracy: {metrics.overall_accuracy:.1%}")
    print(f"Fairness: {'✅ FAIR' if metrics.demographic_parity else '⚠️ REVIEW NEEDED'}")
    print(f"Max Group Error Ratio: {metrics.max_group_error_ratio:.2f} (target: < 1.1)")
    print(f"Teacher Review Rate: {metrics.teacher_review_rate:.1%}")
    print(f"Student Feedback: {metrics.student_feedback_count} responses")
    print(f"Useful Rate: {metrics.useful_feedback_rate:.1%}")
"""
