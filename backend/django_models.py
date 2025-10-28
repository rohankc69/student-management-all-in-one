"""
AI Prediction System - Django Models
====================================

This module extends the EduManage database schema with AI-specific models
for student performance prediction, personalized learning, and alerts.

Author: AI Education Systems Team
Version: 2.1.0
Last Updated: October 27, 2025

Models Included:
    1. StudentProfile - Extended student behavioral/psychological data
    2. StudySession - Track individual study sessions
    3. PredictionHistory - Store all AI predictions
    4. PersonalizedPlan - AI-generated study plans
    5. AlertNotification - Performance alerts and interventions
    6. ModelPerformanceMetric - Track model accuracy over time
    7. CounterfactualExplanation - "What-if" scenario analysis

Integration Notes:
    - Links to existing Student, Teacher, Subject models via ForeignKey
    - All models use proper indexing for query performance
    - Includes helpful properties for common calculations
    - Verbose names for better Django admin interface
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
from typing import Optional, List, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser

# Get the User model (works with custom user models)
User = get_user_model()

# NOTE: Import your existing models - adjust paths as needed
# from admin_api.models import Student, Teacher, Subject, Class


# ============================================================================
# CONSTANTS & CHOICES
# These define the valid options for various choice fields in our models
# ============================================================================

class LearningStyle(models.TextChoices):
    """
    Learning style preferences for students.
    
    Based on VARK model (Visual, Auditory, Reading/Writing, Kinesthetic).
    Used to personalize study recommendations and teaching approaches.
    """
    VISUAL = 'visual', 'Visual Learner'           # Learns best with images, diagrams, charts
    AUDITORY = 'auditory', 'Auditory Learner'     # Learns best by listening, discussions
    KINESTHETIC = 'kinesthetic', 'Kinesthetic Learner'  # Learns best through hands-on
    READING = 'reading', 'Reading/Writing Learner'      # Learns best through text
    MIXED = 'mixed', 'Mixed Learning Style'       # Combination of multiple styles


class PredictionType(models.TextChoices):
    """
    Types of predictions the AI system can make.
    
    Each type has different input requirements and output formats.
    """
    NEXT_SCORE = 'next_score', 'Next Test Score'              # Upcoming test prediction
    FINAL_GPA = 'final_gpa', 'Final GPA'                      # End of semester/year GPA
    SEMESTER_GPA = 'semester_gpa', 'Semester GPA'             # Current semester GPA
    GRADUATION = 'graduation', 'Graduation Performance'        # Overall graduation outlook
    SUBJECT_PERFORMANCE = 'subject_performance', 'Subject Performance'  # Subject-specific


class AlertType(models.TextChoices):
    """
    Categories of alerts the system can generate.
    
    Used to classify and route alerts to appropriate staff.
    """
    PERFORMANCE_DECLINE = 'performance_decline', 'Performance Decline'      # Grades dropping
    LOW_ENGAGEMENT = 'low_engagement', 'Low Engagement'                     # Not participating
    ATTENDANCE_CONCERN = 'attendance_concern', 'Attendance Concern'         # Missing classes
    HIGH_STRESS = 'high_stress', 'High Stress'                              # Stressed student
    FAILURE_RISK = 'failure_risk', 'Failure Risk'                           # At risk of failing
    IMPROVEMENT_OPPORTUNITY = 'improvement_opportunity', 'Improvement Opportunity'  # Can do better
    POSITIVE_TREND = 'positive_trend', 'Positive Trend'                     # Improving performance


class SeverityLevel(models.TextChoices):
    """
    Alert severity levels for prioritization.
    
    Determines urgency of intervention needed.
    """
    LOW = 'low', 'Low'                # Minor concern, monitor
    MEDIUM = 'medium', 'Medium'       # Attention needed soon
    HIGH = 'high', 'High'             # Urgent attention required
    CRITICAL = 'critical', 'Critical' # Immediate intervention needed


class StudyActivityType(models.TextChoices):
    """
    Types of study activities students can engage in.
    
    Used to track study patterns and effectiveness.
    """
    READING = 'reading', 'Reading/Note-taking'
    PRACTICE = 'practice', 'Practice Problems'
    VIDEO = 'video', 'Video Lessons'
    GROUP = 'group', 'Group Study'
    REVIEW = 'review', 'Review/Revision'
    PROJECT = 'project', 'Project Work'
    OTHER = 'other', 'Other'


class PreferredStudyTime(models.TextChoices):
    """
    Time of day when student prefers to study.
    
    Used to optimize study schedule recommendations.
    """
    MORNING = 'morning', 'Morning (6am-12pm)'
    AFTERNOON = 'afternoon', 'Afternoon (12pm-6pm)'
    EVENING = 'evening', 'Evening (6pm-12am)'
    NIGHT = 'night', 'Night (12am-6am)'


# ============================================================================
# MODEL: StudentProfile
# Extended student profile with AI-relevant data
# ============================================================================


# ============================================================================
# MODEL: StudentProfile
# Extended student profile with AI-relevant behavioral and psychological data
# ============================================================================

class StudentProfile(models.Model):
    """
    Extended student profile for AI prediction system.
    
    Stores behavioral, psychological, and preference data used by ML models
    to generate personalized predictions and recommendations.
    
    Relationships:
        - OneToOne with Student (from admin_api.models)
    
    Usage:
        profile = student.ai_profile
        print(f"Learning style: {profile.get_learning_style_display()}")
        print(f"Stress level: {profile.stress_level}/10")
    
    Note:
        - All psychological scores are on 1-10 scale
        - Data should be updated regularly via surveys or app tracking
        - Privacy: Handle with care, encrypted at rest
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    student = models.OneToOneField(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='ai_profile',
        help_text="The student this AI profile belongs to"
    )
    
    # ========================================
    # LEARNING PREFERENCES
    # ========================================
    
    learning_style = models.CharField(
        max_length=20,
        choices=LearningStyle.choices,
        default=LearningStyle.MIXED,
        help_text="Primary learning style (VARK model)",
        db_index=True  # Index for filtering by learning style
    )
    
    preferred_study_time = models.CharField(
        max_length=20,
        choices=PreferredStudyTime.choices,
        default=PreferredStudyTime.EVENING,
        help_text="Time of day when student studies best"
    )
    
    # ========================================
    # PSYCHOLOGICAL FACTORS (1-10 scale)
    # These are self-reported or calculated from behavior
    # ========================================
    
    stress_level = models.FloatField(
        default=5.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(10.0)],
        help_text="Current stress level (1=low, 10=high) - affects performance"
    )
    
    motivation_score = models.FloatField(
        default=7.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(10.0)],
        help_text="Self-reported motivation (1=low, 10=high) - key predictor"
    )
    
    confidence_level = models.FloatField(
        default=7.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(10.0)],
        help_text="Academic confidence (1=low, 10=high) - self-efficacy"
    )
    
    # ========================================
    # HEALTH FACTORS
    # Impact learning capacity and performance
    # ========================================
    
    sleep_hours_avg = models.FloatField(
        default=7.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(24.0)],
        help_text="Average sleep hours per night (affects cognitive function)"
    )
    
    mental_fatigue = models.FloatField(
        default=5.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(10.0)],
        help_text="Mental fatigue/burnout level (1=low, 10=high)"
    )
    
    # ========================================
    # ACTIVITY LEVELS
    # ========================================
    
    extracurricular_hours = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0)],
        help_text="Hours per week in extracurricular activities (affects available study time)"
    )
    
    # ========================================
    # METADATA & TRACKING
    # ========================================
    
    last_survey_date = models.DateField(
        null=True,
        blank=True,
        help_text="Last time student updated their profile data"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this profile was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last time any field was updated"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Student AI Profile"
        verbose_name_plural = "Student AI Profiles"
        db_table = "ai_student_profile"
        ordering = ['student__user__last_name', 'student__user__first_name']
        indexes = [
            models.Index(fields=['student'], name='idx_ai_profile_student'),
            models.Index(fields=['learning_style'], name='idx_ai_profile_learning'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        return f"AI Profile: {self.student.user.get_full_name()}"
    
    # ========================================
    # CUSTOM METHODS
    # ========================================
    
    def is_high_stress(self) -> bool:
        """Check if student is experiencing high stress"""
        return self.stress_level >= 7.5
    
    def is_highly_motivated(self) -> bool:
        """Check if student has high motivation"""
        return self.motivation_score >= 8.0
    
    def needs_survey_update(self) -> bool:
        """Check if profile data is stale (>30 days)"""
        if not self.last_survey_date:
            return True
        from datetime import timedelta
        return (timezone.now().date() - self.last_survey_date) > timedelta(days=30)
    
    def get_wellness_score(self) -> float:
        """
        Calculate overall wellness score (0-10).
        
        Combines stress, sleep, and fatigue into single metric.
        Higher is better.
        """
        # Invert stress and fatigue (lower is better)
        stress_factor = 10 - self.stress_level
        fatigue_factor = 10 - self.mental_fatigue
        
        # Normalize sleep (7-8 hours is optimal)
        sleep_factor = 10 if 7 <= self.sleep_hours_avg <= 8 else max(0, 10 - abs(7.5 - self.sleep_hours_avg))
        
        # Weighted average
        wellness = (stress_factor * 0.4 + sleep_factor * 0.3 + fatigue_factor * 0.3)
        return round(wellness, 2)


# ============================================================================
# MODEL: StudySession
# Track individual study sessions for behavioral analysis
# ============================================================================


# ============================================================================
# MODEL: StudySession
# Track individual study sessions for behavioral analysis
# ============================================================================

class StudySession(models.Model):
    """
    Individual study session tracking.
    
    Records when, what, and how students study. This data is crucial
    for understanding study patterns and predicting performance.
    
    Relationships:
        - ManyToOne with Student
        - ManyToOne with Subject (optional)
    
    Usage:
        # Create a study session
        session = StudySession.objects.create(
            student=student,
            subject=math_subject,
            date=today,
            duration_minutes=60,
            focus_score=8.0
        )
        
        # Calculate effective time
        effective_time = session.effective_study_time
    
    Data Sources:
        - Student app tracking (automatic)
        - Manual student input (self-reported)
        - Teacher observations
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='study_sessions',
        help_text="The student who studied"
    )
    
    subject = models.ForeignKey(
        'admin_api.Subject',
        on_delete=models.CASCADE,
        related_name='study_sessions',
        null=True,
        blank=True,
        help_text="Subject studied (optional - for general study)"
    )
    
    # ========================================
    # SESSION DETAILS
    # ========================================
    
    date = models.DateField(
        help_text="Date of study session",
        db_index=True  # Index for date-based queries
    )
    
    start_time = models.TimeField(
        null=True,
        blank=True,
        help_text="When study session started (24-hour format)"
    )
    
    end_time = models.TimeField(
        null=True,
        blank=True,
        help_text="When study session ended (24-hour format)"
    )
    
    duration_minutes = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Total study duration in minutes (required)"
    )
    
    # ========================================
    # STUDY QUALITY METRICS
    # ========================================
    
    focus_score = models.FloatField(
        default=5.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Self-assessed focus level (0=very distracted, 10=fully focused)"
    )
    
    distraction_time = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Estimated distraction time in minutes (breaks, phone, etc.)"
    )
    
    # ========================================
    # STUDY METHOD & ACTIVITY
    # ========================================
    
    activity_type = models.CharField(
        max_length=50,
        choices=StudyActivityType.choices,
        default=StudyActivityType.READING,
        help_text="Type of study activity performed"
    )
    
    # ========================================
    # ADDITIONAL CONTEXT
    # ========================================
    
    topics = models.TextField(
        blank=True,
        help_text="Comma-separated list of topics studied (e.g., 'calculus, integrals, derivatives')"
    )
    
    notes = models.TextField(
        blank=True,
        help_text="Optional notes about the session (challenges, insights, etc.)"
    )
    
    # ========================================
    # METADATA
    # ========================================
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this record was created"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Study Session"
        verbose_name_plural = "Study Sessions"
        db_table = "ai_study_session"
        ordering = ['-date', '-start_time']
        indexes = [
            models.Index(fields=['student', 'date'], name='idx_study_student_date'),
            models.Index(fields=['subject', 'date'], name='idx_study_subject_date'),
            models.Index(fields=['-date'], name='idx_study_date_desc'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        subject_name = self.subject.name if self.subject else "General Study"
        return f"{self.student.user.get_full_name()} - {subject_name} - {self.date}"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def effective_study_time(self) -> int:
        """
        Calculate effective study time (minutes).
        
        Subtracts distraction time from total duration.
        Returns minimum of 0 if distractions exceed duration.
        """
        return max(0, self.duration_minutes - self.distraction_time)
    
    @property
    def efficiency_percentage(self) -> float:
        """
        Calculate study efficiency percentage.
        
        Returns: Percentage of time actually spent studying (0-100)
        """
        if self.duration_minutes == 0:
            return 0.0
        return round((self.effective_study_time / self.duration_minutes) * 100, 2)
    
    @property
    def is_productive(self) -> bool:
        """
        Determine if session was productive.
        
        Considers both duration and focus score.
        """
        return self.effective_study_time >= 25 and self.focus_score >= 6.0
    
    # ========================================
    # CUSTOM METHODS
    # ========================================
    
    def get_topics_list(self) -> list:
        """Parse comma-separated topics into a list"""
        if not self.topics:
            return []
        return [topic.strip() for topic in self.topics.split(',') if topic.strip()]


# ============================================================================
# MODEL: PredictionHistory
# Store all predictions for tracking, evaluation, and retraining
# ============================================================================


# ============================================================================
# MODEL: PredictionHistory
# Store all predictions for tracking, evaluation, and retraining
# ============================================================================

class PredictionHistory(models.Model):
    """
    Historical record of all AI predictions.
    
    Stores predictions and their outcomes for:
    - Model performance evaluation
    - Accuracy tracking
    - Model retraining
    - Audit trail
    
    Relationships:
        - ManyToOne with Student
        - ManyToOne with Subject (optional)
    
    Lifecycle:
        1. Prediction made → actual_value is NULL
        2. Test/semester ends → actual_value filled in
        3. Error calculated automatically via property
        4. Used for retraining data
    
    Usage:
        # Create prediction
        pred = PredictionHistory.objects.create(
            student=student,
            prediction_id=f"pred_{student.id}_{timestamp}",
            predicted_value=87.5,
            confidence_score=0.93
        )
        
        # Later, update with actual
        pred.actual_value = 89.0
        pred.save()
        
        # Check accuracy
        if pred.is_accurate:
            print(f"Good prediction! Error: {pred.prediction_error}")
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='predictions',
        help_text="Student this prediction is for",
        db_index=True
    )
    
    subject = models.ForeignKey(
        'admin_api.Subject',
        on_delete=models.CASCADE,
        related_name='predictions',
        null=True,
        blank=True,
        help_text="Subject (NULL for overall GPA predictions)"
    )
    
    # ========================================
    # IDENTIFICATION
    # ========================================
    
    prediction_id = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique identifier for this prediction (e.g., pred_12345_1635789012)",
        db_index=True
    )
    
    prediction_type = models.CharField(
        max_length=30,
        choices=PredictionType.choices,
        default=PredictionType.NEXT_SCORE,
        help_text="What is being predicted",
        db_index=True
    )
    
    # ========================================
    # PREDICTION VALUES
    # ========================================
    
    predicted_value = models.FloatField(
        help_text="The AI's predicted score/GPA (e.g., 87.5 for test, 3.45 for GPA)"
    )
    
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Model confidence (0.0-1.0) - higher means more certain"
    )
    
    confidence_interval_lower = models.FloatField(
        null=True,
        blank=True,
        help_text="Lower bound of 95% confidence interval"
    )
    
    confidence_interval_upper = models.FloatField(
        null=True,
        blank=True,
        help_text="Upper bound of 95% confidence interval"
    )
    
    # ========================================
    # ACTUAL OUTCOME (filled later)
    # ========================================
    
    actual_value = models.FloatField(
        null=True,
        blank=True,
        help_text="Actual score after test (NULL until test happens)"
    )
    
    # ========================================
    # MODEL INFORMATION
    # ========================================
    
    model_version = models.CharField(
        max_length=50,
        help_text="Version of ML model used (e.g., 'v2.1.0')",
        db_index=True
    )
    
    ensemble_weights = models.JSONField(
        null=True,
        blank=True,
        help_text="Weights of individual models: {'lstm': 0.4, 'gbm': 0.35, 'rf': 0.25}"
    )
    
    # ========================================
    # EXPLAINABILITY DATA
    # ========================================
    
    contributing_factors = models.JSONField(
        null=True,
        blank=True,
        help_text="""
        SHAP values and feature importance:
        {
            'recent_trend': 5.2,
            'study_time': 3.8,
            'attendance': -2.1
        }
        """
    )
    
    # ========================================
    # TIMESTAMPS
    # ========================================
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When prediction was made",
        db_index=True
    )
    
    prediction_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date prediction is for (e.g., test date)"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Prediction History"
        verbose_name_plural = "Prediction Histories"
        db_table = "ai_prediction_history"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'prediction_type'], name='idx_pred_student_type'),
            models.Index(fields=['-created_at'], name='idx_pred_created_desc'),
            models.Index(fields=['model_version'], name='idx_pred_model_version'),
            models.Index(fields=['actual_value'], name='idx_pred_actual'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        type_display = self.get_prediction_type_display()
        return f"{self.student.user.get_full_name()} - {type_display} - {self.predicted_value:.1f}"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def prediction_error(self) -> Optional[float]:
        """
        Calculate absolute prediction error.
        
        Returns:
            Absolute difference between predicted and actual
            None if actual value not yet available
        """
        if self.actual_value is not None:
            return abs(self.predicted_value - self.actual_value)
        return None
    
    @property
    def percentage_error(self) -> Optional[float]:
        """
        Calculate percentage error.
        
        Returns:
            Error as percentage of actual value
            None if actual value not available
        """
        if self.actual_value and self.actual_value != 0:
            error = self.prediction_error
            if error is not None:
                return round((error / self.actual_value) * 100, 2)
        return None
    
    def is_accurate(self, threshold: float = 10.0) -> Optional[bool]:
        """
        Check if prediction is accurate within threshold.
        
        Args:
            threshold: Maximum acceptable error (default: 10 points)
        
        Returns:
            True if error <= threshold
            False if error > threshold
            None if actual value not yet available
        """
        error = self.prediction_error
        if error is not None:
            return error <= threshold
        return None
    
    @property
    def is_complete(self) -> bool:
        """Check if prediction has been validated with actual result"""
        return self.actual_value is not None
    
    @property
    def days_until_prediction(self) -> Optional[int]:
        """
        Calculate days until predicted event.
        
        Returns:
            Number of days (negative if in past)
            None if prediction_date not set
        """
        if self.prediction_date:
            delta = self.prediction_date - timezone.now().date()
            return delta.days
        return None


# ============================================================================
# MODEL: PersonalizedPlan
# AI-generated personalized study plans
# ============================================================================


# ============================================================================
# MODEL: PersonalizedPlan
# AI-generated weekly study plans
# ============================================================================

class PersonalizedPlan(models.Model):
    """
    AI-generated personalized weekly study plan for a student.
    
    Contains:
    - Weekly schedule with time slots
    - Subject allocation by hours
    - Focus areas and priorities
    - Recommended resources
    - Adherence tracking
    
    Relationships:
        - ManyToOne with Student
    
    Generation Process:
        1. AI analyzes student profile and performance
        2. Determines optimal subject time allocation
        3. Creates day-by-day schedule
        4. Recommends focus areas and resources
        5. Tracks adherence and effectiveness
    
    Usage:
        # Create weekly plan
        plan = PersonalizedPlan.objects.create(
            student=student,
            week_start_date=datetime.date(2024, 1, 1),
            week_end_date=datetime.date(2024, 1, 7),
            plan_json={...},
            total_hours=20.0
        )
        
        # Check adherence
        plan.adherence_score = 8.5
        plan.completed = True
        plan.save()
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='study_plans',
        help_text="Student this plan is for",
        db_index=True
    )
    
    # ========================================
    # TIME PERIOD
    # ========================================
    
    week_start_date = models.DateField(
        help_text="Start of week (typically Monday)",
        db_index=True
    )
    
    week_end_date = models.DateField(
        help_text="End of week (typically Sunday)"
    )
    
    # ========================================
    # PLAN STRUCTURE
    # ========================================
    
    plan_json = models.JSONField(
        help_text="""
        Complete weekly plan structure:
        {
            'total_weekly_hours': 20.5,
            'subjects': {
                'Mathematics': {
                    'hours': 6.0,
                    'focus_areas': ['Quadratic Equations', 'Logarithms'],
                    'resources': ['Khan Academy', 'Textbook Ch. 5'],
                    'study_method': 'Problem-solving practice',
                    'priority': 'high'
                },
                'Physics': {
                    'hours': 5.0,
                    'focus_areas': ['Kinematics', 'Forces'],
                    'resources': ['Video lectures', 'Lab manual'],
                    'study_method': 'Concept review + practice',
                    'priority': 'medium'
                }
            },
            'daily_schedule': [
                {
                    'day': 'Monday',
                    'time_slot': '16:00-17:30',
                    'subject': 'Mathematics',
                    'activity': 'Problem solving - Quadratic equations'
                },
                {
                    'day': 'Monday',
                    'time_slot': '19:00-20:00',
                    'subject': 'Physics',
                    'activity': 'Review kinematics concepts'
                }
            ]
        }
        """
    )
    
    # ========================================
    # PLAN METRICS
    # ========================================
    
    total_hours = models.FloatField(
        validators=[MinValueValidator(0.0)],
        help_text="Total study hours recommended for the week"
    )
    
    adherence_score = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="How well student followed plan (0-10 scale, filled after week ends)"
    )
    
    # ========================================
    # STATUS TRACKING
    # ========================================
    
    is_active = models.BooleanField(
        default=True,
        help_text="Is this the current active plan?",
        db_index=True
    )
    
    completed = models.BooleanField(
        default=False,
        help_text="Has this week been completed and evaluated?",
        db_index=True
    )
    
    # ========================================
    # STUDENT FEEDBACK
    # ========================================
    
    student_feedback = models.TextField(
        blank=True,
        help_text="Optional feedback from student about the plan"
    )
    
    effectiveness_rating = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, str(i)) for i in range(1, 11)],
        help_text="Student's rating of plan effectiveness (1-10 scale)"
    )
    
    # ========================================
    # TIMESTAMPS
    # ========================================
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When plan was generated"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last modification time"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Personalized Study Plan"
        verbose_name_plural = "Personalized Study Plans"
        db_table = "ai_personalized_plan"
        ordering = ['-week_start_date']
        indexes = [
            models.Index(fields=['student', 'is_active'], name='idx_plan_student_active'),
            models.Index(fields=['-week_start_date'], name='idx_plan_week_desc'),
            models.Index(fields=['completed'], name='idx_plan_completed'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        status = "Active" if self.is_active else "Completed" if self.completed else "Inactive"
        return f"{self.student.user.get_full_name()} - Week of {self.week_start_date} ({status})"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def week_number(self) -> int:
        """Get ISO week number of this plan"""
        return self.week_start_date.isocalendar()[1]
    
    @property
    def is_current_week(self) -> bool:
        """Check if this plan is for the current week"""
        today = timezone.now().date()
        return self.week_start_date <= today <= self.week_end_date
    
    @property
    def days_into_week(self) -> int:
        """Calculate how many days into the week we are"""
        today = timezone.now().date()
        if today < self.week_start_date:
            return 0
        elif today > self.week_end_date:
            return 7
        else:
            return (today - self.week_start_date).days + 1
    
    @property
    def is_highly_effective(self) -> bool:
        """Check if plan was rated highly effective (8+ rating)"""
        return self.effectiveness_rating is not None and self.effectiveness_rating >= 8
    
    @property
    def has_good_adherence(self) -> bool:
        """Check if student followed plan well (7+ adherence)"""
        return self.adherence_score is not None and self.adherence_score >= 7.0
    
    # ========================================
    # HELPER METHODS
    # ========================================
    
    def get_subject_hours(self, subject_name: str) -> Optional[float]:
        """
        Get planned hours for a specific subject.
        
        Args:
            subject_name: Name of the subject
        
        Returns:
            Hours allocated to that subject
            None if subject not in plan
        """
        if isinstance(self.plan_json, dict):
            subjects = self.plan_json.get('subjects', {})
            if subject_name in subjects:
                return subjects[subject_name].get('hours', 0.0)
        return None
    
    def get_daily_schedule_for_day(self, day_name: str) -> List[Dict]:
        """
        Get all scheduled activities for a specific day.
        
        Args:
            day_name: Name of day (e.g., 'Monday', 'Tuesday')
        
        Returns:
            List of activity dictionaries for that day
        """
        if isinstance(self.plan_json, dict):
            daily_schedule = self.plan_json.get('daily_schedule', [])
            return [item for item in daily_schedule if item.get('day') == day_name]
        return []
    
    def get_all_subjects(self) -> List[str]:
        """
        Get list of all subjects in this plan.
        
        Returns:
            List of subject names
        """
        if isinstance(self.plan_json, dict):
            subjects = self.plan_json.get('subjects', {})
            return list(subjects.keys())
        return []


# ============================================================================
# CHOICE CLASSES FOR ALERTS
# (Note: These were defined earlier but repeated here for context)
# ============================================================================

# AlertType already defined above
# SeverityLevel already defined above


# ============================================================================
# MODEL: AlertNotification
# Performance alerts and intervention triggers
# ============================================================================

class AlertNotification(models.Model):
    """
    Performance alert notifications for students at risk or showing significant changes.
    
    Triggers automated alerts when:
    - Performance declines significantly
    - Student shows low engagement
    - Attendance becomes concerning
    - Stress levels are high
    - Failure risk detected
    - Positive improvements worth celebrating
    
    Relationships:
        - ManyToOne with Student
        - ManyToOne with Subject (optional)
        - ManyToOne with PredictionHistory (optional)
        - ManyToOne with User (acknowledger)
    
    Alert Workflow:
        1. System detects issue/opportunity
        2. Alert created with severity and recommendations
        3. Notifications sent to selected parties
        4. Teacher/counselor acknowledges alert
        5. Intervention action taken
        6. Alert marked as resolved
    
    Usage:
        # Create alert
        alert = AlertNotification.objects.create(
            student=student,
            alert_type=AlertType.PERFORMANCE_DECLINE,
            severity=SeverityLevel.HIGH,
            title="Math Performance Declining",
            message="Student score dropped 15 points",
            recommendation="Schedule tutoring session",
            notify_teacher=True
        )
        
        # Acknowledge
        alert.acknowledge(teacher_user)
        
        # Resolve
        alert.resolve(action="Met with student, created study plan")
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='alerts',
        help_text="Student this alert is about",
        db_index=True
    )
    
    subject = models.ForeignKey(
        'admin_api.Subject',
        on_delete=models.CASCADE,
        related_name='alerts',
        null=True,
        blank=True,
        help_text="Subject (NULL for general alerts)"
    )
    
    prediction = models.ForeignKey(
        PredictionHistory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='alerts',
        help_text="Related prediction that triggered this alert"
    )
    
    # ========================================
    # ALERT CLASSIFICATION
    # ========================================
    
    alert_type = models.CharField(
        max_length=30,
        choices=AlertType.choices,
        help_text="Type of alert (performance_decline, high_stress, etc.)",
        db_index=True
    )
    
    severity = models.CharField(
        max_length=20,
        choices=SeverityLevel.choices,
        default=SeverityLevel.MEDIUM,
        help_text="Urgency level (low, medium, high, critical)",
        db_index=True
    )
    
    # ========================================
    # ALERT CONTENT
    # ========================================
    
    title = models.CharField(
        max_length=200,
        help_text="Short alert title (e.g., 'Math Performance Declining')"
    )
    
    message = models.TextField(
        help_text="Detailed description of the issue or opportunity"
    )
    
    recommendation = models.TextField(
        help_text="Recommended action or intervention (e.g., 'Schedule tutoring')"
    )
    
    # ========================================
    # ACKNOWLEDGMENT TRACKING
    # ========================================
    
    is_acknowledged = models.BooleanField(
        default=False,
        help_text="Has a teacher/counselor reviewed this alert?",
        db_index=True
    )
    
    acknowledged_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When alert was acknowledged"
    )
    
    acknowledged_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='acknowledged_alerts',
        help_text="Teacher/counselor who acknowledged alert"
    )
    
    # ========================================
    # RESOLUTION TRACKING
    # ========================================
    
    action_taken = models.TextField(
        blank=True,
        help_text="Description of intervention or action taken"
    )
    
    is_resolved = models.BooleanField(
        default=False,
        help_text="Has this alert been addressed and resolved?",
        db_index=True
    )
    
    resolved_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When alert was marked as resolved"
    )
    
    # ========================================
    # NOTIFICATION FLAGS
    # ========================================
    
    notify_student = models.BooleanField(
        default=True,
        help_text="Send notification to student?"
    )
    
    notify_teacher = models.BooleanField(
        default=True,
        help_text="Send notification to subject teacher?"
    )
    
    notify_parent = models.BooleanField(
        default=False,
        help_text="Send notification to parent?"
    )
    
    notify_admin = models.BooleanField(
        default=False,
        help_text="Send notification to school admin?"
    )
    
    # ========================================
    # TIMESTAMPS
    # ========================================
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When alert was created",
        db_index=True
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Last modification time"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Alert Notification"
        verbose_name_plural = "Alert Notifications"
        db_table = "ai_alert_notification"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'is_resolved'], name='idx_alert_student_resolved'),
            models.Index(fields=['severity', 'is_acknowledged'], name='idx_alert_sev_ack'),
            models.Index(fields=['alert_type'], name='idx_alert_type'),
            models.Index(fields=['-created_at'], name='idx_alert_created_desc'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        severity_display = self.get_severity_display()
        student_name = self.student.user.get_full_name()
        return f"[{severity_display}] {student_name} - {self.title}"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def is_critical(self) -> bool:
        """Check if alert is critical severity"""
        return self.severity == SeverityLevel.CRITICAL
    
    @property
    def is_pending(self) -> bool:
        """Check if alert needs attention (not acknowledged or resolved)"""
        return not self.is_acknowledged and not self.is_resolved
    
    @property
    def response_time_hours(self) -> Optional[float]:
        """
        Calculate how long it took to acknowledge alert.
        
        Returns:
            Hours between creation and acknowledgment
            None if not yet acknowledged
        """
        if self.acknowledged_at:
            delta = self.acknowledged_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None
    
    @property
    def resolution_time_hours(self) -> Optional[float]:
        """
        Calculate how long it took to resolve alert.
        
        Returns:
            Hours between creation and resolution
            None if not yet resolved
        """
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None
    
    @property
    def age_hours(self) -> float:
        """Calculate how old this alert is in hours"""
        delta = timezone.now() - self.created_at
        return round(delta.total_seconds() / 3600, 1)
    
    # ========================================
    # HELPER METHODS
    # ========================================
    
    def acknowledge(self, user) -> None:
        """
        Mark alert as acknowledged by a user.
        
        Args:
            user: Teacher/counselor acknowledging the alert (User model instance)
        """
        self.is_acknowledged = True
        self.acknowledged_at = timezone.now()
        self.acknowledged_by = user
        self.save()
    
    def resolve(self, action: str = "") -> None:
        """
        Mark alert as resolved.
        
        Args:
            action: Description of what was done to resolve the alert
        """
        self.is_resolved = True
        self.resolved_at = timezone.now()
        if action:
            self.action_taken = action
        self.save()
    
    def requires_immediate_action(self) -> bool:
        """
        Check if alert requires immediate attention.
        
        Critical unacknowledged alerts require immediate action.
        """
        return self.is_critical and not self.is_acknowledged


# ============================================================================
# MODEL: ModelPerformanceMetric
# ML model performance tracking
# ============================================================================

class ModelPerformanceMetric(models.Model):
    """
    Track AI model performance metrics over time.
    
    Used for:
    - Monitoring model accuracy
    - Detecting model drift
    - Triggering retraining
    - A/B testing model versions
    - Performance reporting
    
    Relationships:
        - None (aggregated statistics)
    
    Metrics Tracked:
        - MAE (Mean Absolute Error): Average prediction error
        - RMSE (Root Mean Square Error): Penalizes large errors more
        - R² Score: Variance explained by model (0-1, higher better)
        - Accuracy within ±10%: Percentage of "good enough" predictions
    
    Usage:
        # Calculate metrics for a period
        metric = ModelPerformanceMetric.objects.create(
            model_version="v2.1.0",
            mae=7.5,
            rmse=9.2,
            r2_score=0.89,
            accuracy_within_10_percent=87.3,
            n_predictions=450,
            n_actuals=380,
            start_date=datetime.date(2024, 1, 1),
            end_date=datetime.date(2024, 1, 31)
        )
        
        # Check if retraining needed
        if metric.needs_retraining:
            print("Model performance degrading - retrain")
    """
    
    # ========================================
    # MODEL IDENTIFICATION
    # ========================================
    
    model_version = models.CharField(
        max_length=50,
        help_text="Version identifier (e.g., 'v2.1.0')",
        db_index=True
    )
    
    # ========================================
    # ACCURACY METRICS
    # ========================================
    
    mae = models.FloatField(
        validators=[MinValueValidator(0.0)],
        help_text="Mean Absolute Error - average prediction error in points"
    )
    
    rmse = models.FloatField(
        validators=[MinValueValidator(0.0)],
        help_text="Root Mean Square Error - emphasizes larger errors"
    )
    
    r2_score = models.FloatField(
        validators=[MinValueValidator(-1.0), MaxValueValidator(1.0)],
        help_text="R² Score - proportion of variance explained (0-1, higher better)"
    )
    
    accuracy_within_10_percent = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text="Percentage of predictions within ±10% of actual value"
    )
    
    # ========================================
    # SAMPLE SIZE
    # ========================================
    
    n_predictions = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Total number of predictions made in this period"
    )
    
    n_actuals = models.IntegerField(
        validators=[MinValueValidator(0)],
        help_text="Number of predictions with actual outcomes (for evaluation)"
    )
    
    # ========================================
    # TIME PERIOD
    # ========================================
    
    start_date = models.DateField(
        help_text="Start of evaluation period",
        db_index=True
    )
    
    end_date = models.DateField(
        help_text="End of evaluation period"
    )
    
    # ========================================
    # ENSEMBLE WEIGHTS
    # ========================================
    
    lstm_weight = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Weight of LSTM model in ensemble (0-1)"
    )
    
    gbm_weight = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Weight of Gradient Boosting model in ensemble (0-1)"
    )
    
    rf_weight = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Weight of Random Forest model in ensemble (0-1)"
    )
    
    # ========================================
    # METADATA
    # ========================================
    
    calculated_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When these metrics were calculated",
        db_index=True
    )
    
    notes = models.TextField(
        blank=True,
        help_text="Optional notes about this evaluation (e.g., 'post-retraining metrics')"
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Model Performance Metric"
        verbose_name_plural = "Model Performance Metrics"
        db_table = "ai_model_performance"
        ordering = ['-calculated_at']
        indexes = [
            models.Index(fields=['model_version', '-calculated_at'], name='idx_perf_version_calc'),
            models.Index(fields=['-start_date'], name='idx_perf_start_desc'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        return f"{self.model_version} - MAE: {self.mae:.2f} - R²: {self.r2_score:.3f}"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def evaluation_coverage(self) -> float:
        """
        Calculate what percentage of predictions have been evaluated.
        
        Returns:
            Percentage (0-100) of predictions with actual outcomes
        """
        if self.n_predictions > 0:
            return round((self.n_actuals / self.n_predictions) * 100, 1)
        return 0.0
    
    @property
    def is_high_accuracy(self) -> bool:
        """Check if model meets high accuracy threshold (R² >= 0.85)"""
        return self.r2_score >= 0.85
    
    @property
    def needs_retraining(self) -> bool:
        """
        Check if model performance has degraded enough to warrant retraining.
        
        Triggers retraining if:
        - MAE > 12 points (too inaccurate)
        - R² < 0.75 (poor fit)
        - Accuracy within 10% < 75% (too many bad predictions)
        """
        return (
            self.mae > 12.0 or
            self.r2_score < 0.75 or
            self.accuracy_within_10_percent < 75.0
        )
    
    @property
    def ensemble_weights_sum(self) -> Optional[float]:
        """
        Calculate sum of ensemble weights (should be ~1.0).
        
        Returns:
            Sum of weights
            None if weights not set
        """
        if all([self.lstm_weight is not None, self.gbm_weight is not None, self.rf_weight is not None]):
            return round(self.lstm_weight + self.gbm_weight + self.rf_weight, 3)
        return None
    
    @property
    def period_days(self) -> int:
        """Calculate length of evaluation period in days"""
        return (self.end_date - self.start_date).days + 1
    
    def get_performance_grade(self) -> str:
        """
        Get letter grade for model performance.
        
        Returns:
            Letter grade A-F based on R² score
        """
        if self.r2_score >= 0.90:
            return "A"
        elif self.r2_score >= 0.85:
            return "B"
        elif self.r2_score >= 0.75:
            return "C"
        elif self.r2_score >= 0.65:
            return "D"
        else:
            return "F"


# ============================================================================
# MODEL: CounterfactualExplanation
# "What-if" scenario analysis
# ============================================================================

class CounterfactualExplanation(models.Model):
    """
    Counterfactual explanation: "What would need to change to improve the score?"
    
    Provides actionable insights by showing:
    - Current situation
    - Desired outcome
    - Specific changes needed
    - Feasibility of each change
    - Expected impact
    
    Relationships:
        - ManyToOne with PredictionHistory
    
    Purpose:
        Answer questions like:
        - "What if I studied 2 more hours per week?"
        - "How much would my grade improve if attendance was 95%?"
        - "What's the minimum effort needed to reach 85%?"
    
    Usage:
        # Create counterfactual
        cf = CounterfactualExplanation.objects.create(
            prediction=prediction_obj,
            current_score=75.0,
            target_score=85.0,
            improvement_needed=10.0,
            required_changes=[
                {
                    'feature': 'weekly_study_hours',
                    'current_value': 5.0,
                    'target_value': 8.0,
                    'change_amount': 3.0,
                    'feasibility': 'moderate',
                    'impact': 6.5
                }
            ],
            summary_text="Increase study time by 3 hours/week",
            achievability_score=7.5
        )
        
        # Check if feasible
        if cf.is_achievable:
            print("Student can realistically achieve this")
    """
    
    # ========================================
    # RELATIONSHIPS
    # ========================================
    
    prediction = models.ForeignKey(
        PredictionHistory,
        on_delete=models.CASCADE,
        related_name='counterfactuals',
        help_text="Original prediction this counterfactual is based on",
        db_index=True
    )
    
    # ========================================
    # SCORE TARGETS
    # ========================================
    
    target_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text="Desired target score (what student wants to achieve)"
    )
    
    current_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text="Current predicted score (baseline)"
    )
    
    improvement_needed = models.FloatField(
        help_text="Points needed to reach target (target - current)"
    )
    
    # ========================================
    # REQUIRED CHANGES
    # ========================================
    
    required_changes = models.JSONField(
        help_text="""
        Array of specific changes needed to reach target:
        [
            {
                'feature': 'weekly_study_hours',
                'feature_display': 'Weekly Study Hours',
                'current_value': 5.0,
                'target_value': 8.0,
                'change_amount': 3.0,
                'change_direction': 'increase',
                'feasibility': 'moderate',  // easy, moderate, hard, very_hard
                'impact': 6.5,  // expected score improvement from this change alone
                'priority': 1  // ranking (1=highest)
            },
            {
                'feature': 'attendance_rate',
                'feature_display': 'Attendance Rate',
                'current_value': 85.0,
                'target_value': 95.0,
                'change_amount': 10.0,
                'change_direction': 'increase',
                'feasibility': 'easy',
                'impact': 3.5,
                'priority': 2
            }
        ]
        """
    )
    
    # ========================================
    # SUMMARY & ASSESSMENT
    # ========================================
    
    summary_text = models.TextField(
        help_text="""
        Human-readable summary of changes needed.
        Example: "To improve from 75 to 85 points, increase study time by 3 hours/week
        and improve attendance from 85% to 95%. This is moderately achievable."
        """
    )
    
    achievability_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Overall achievability rating (0-10, higher = more realistic)"
    )
    
    # ========================================
    # METADATA
    # ========================================
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this counterfactual was generated",
        db_index=True
    )
    
    # ========================================
    # META OPTIONS
    # ========================================
    
    class Meta:
        verbose_name = "Counterfactual Explanation"
        verbose_name_plural = "Counterfactual Explanations"
        db_table = "ai_counterfactual"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['prediction'], name='idx_cf_prediction'),
            models.Index(fields=['-created_at'], name='idx_cf_created_desc'),
        ]
    
    # ========================================
    # STRING REPRESENTATION
    # ========================================
    
    def __str__(self) -> str:
        """Human-readable representation"""
        return f"Counterfactual: {self.current_score:.1f} → {self.target_score:.1f} ({self.improvement_needed:+.1f})"
    
    # ========================================
    # PROPERTIES & CALCULATED FIELDS
    # ========================================
    
    @property
    def is_achievable(self) -> bool:
        """Check if changes are reasonably achievable (score >= 6.0)"""
        return self.achievability_score >= 6.0
    
    @property
    def is_ambitious(self) -> bool:
        """Check if improvement goal is ambitious (>15 points)"""
        return self.improvement_needed > 15.0
    
    @property
    def change_count(self) -> int:
        """Get number of changes required"""
        if isinstance(self.required_changes, list):
            return len(self.required_changes)
        return 0
    
    @property
    def has_easy_changes(self) -> bool:
        """Check if any changes are marked as 'easy' feasibility"""
        if isinstance(self.required_changes, list):
            return any(
                change.get('feasibility') == 'easy'
                for change in self.required_changes
                if isinstance(change, dict)
            )
        return False
    
    # ========================================
    # HELPER METHODS
    # ========================================
    
    def get_highest_impact_change(self) -> Optional[dict]:
        """
        Get the change with highest expected impact.
        
        Returns:
            Dictionary containing change details
            None if no changes
        """
        if isinstance(self.required_changes, list) and len(self.required_changes) > 0:
            return max(
                self.required_changes,
                key=lambda x: x.get('impact', 0) if isinstance(x, dict) else 0
            )
        return None
    
    def get_easiest_change(self) -> Optional[dict]:
        """
        Get the easiest change to implement.
        
        Returns:
            Dictionary containing change details
            None if no changes
        """
        feasibility_order = {'easy': 0, 'moderate': 1, 'hard': 2, 'very_hard': 3}
        
        if isinstance(self.required_changes, list) and len(self.required_changes) > 0:
            valid_changes = [c for c in self.required_changes if isinstance(c, dict)]
            if valid_changes:
                return min(
                    valid_changes,
                    key=lambda x: feasibility_order.get(x.get('feasibility', 'very_hard'), 99)
                )
        return None
    
    def get_changes_by_priority(self) -> list:
        """
        Get all changes sorted by priority.
        
        Returns:
            List of change dictionaries sorted by priority (1=highest)
        """
        if isinstance(self.required_changes, list):
            valid_changes = [c for c in self.required_changes if isinstance(c, dict)]
            return sorted(valid_changes, key=lambda x: x.get('priority', 999))
        return []


# ============================================================================
# END OF FILE
# ============================================================================
