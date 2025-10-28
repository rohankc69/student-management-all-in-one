"""
Consent Management & Data Retention System
==========================================

Implements:
- Age-appropriate consent flows
- Parental consent for minors (COPPA <13, FERPA)
- Data retention policies
- Right to export/delete
- Privacy transparency
"""

from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta, date
from typing import Dict, Any, List
import logging
import json

logger = logging.getLogger(__name__)


# ============================================================================
# CONSENT MODELS
# ============================================================================

class ConsentType:
    """Types of consent required."""
    
    DATA_COLLECTION = 'data_collection'
    PREDICTION_ANALYTICS = 'prediction_analytics'
    THIRD_PARTY_SHARING = 'third_party_sharing'
    MARKETING = 'marketing'
    
    CHOICES = [
        (DATA_COLLECTION, 'Data Collection for Academic Records'),
        (PREDICTION_ANALYTICS, 'Predictive Analytics for Academic Support'),
        (THIRD_PARTY_SHARING, 'Third-Party Data Sharing'),
        (MARKETING, 'Marketing Communications'),
    ]


class ConsentRecord(models.Model):
    """
    Tracks consent given by users.
    
    Compliance: GDPR Article 7, COPPA, FERPA
    """
    
    user = models.ForeignKey(
        'access_control.SecureUser',
        on_delete=models.CASCADE,
        related_name='consent_records',
        help_text="User who gave consent"
    )
    consent_type = models.CharField(
        max_length=50,
        choices=ConsentType.CHOICES,
        help_text="Type of consent"
    )
    granted = models.BooleanField(
        default=False,
        help_text="Whether consent was granted or denied"
    )
    granted_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When consent was given"
    )
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When consent expires (if applicable)"
    )
    
    # For minors (COPPA compliance)
    is_minor = models.BooleanField(
        default=False,
        help_text="Whether user is under 13"
    )
    parent_guardian = models.ForeignKey(
        'access_control.SecureUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_consents',
        help_text="Parent/guardian who gave consent for minor"
    )
    
    # Audit trail
    ip_address = models.GenericIPAddressField(
        help_text="IP address when consent was given"
    )
    user_agent = models.TextField(
        blank=True,
        help_text="Browser/device information"
    )
    consent_text_shown = models.TextField(
        help_text="Exact text shown to user"
    )
    consent_version = models.CharField(
        max_length=20,
        default='1.0',
        help_text="Version of consent form"
    )
    
    # Revocation
    revoked = models.BooleanField(
        default=False,
        help_text="Whether consent was revoked"
    )
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When consent was revoked"
    )
    
    class Meta:
        db_table = 'consent_record'
        ordering = ['-granted_at']
        indexes = [
            models.Index(fields=['user', 'consent_type', 'granted']),
            models.Index(fields=['granted_at']),
        ]
    
    def is_valid(self) -> bool:
        """Check if consent is currently valid."""
        if self.revoked:
            return False
        
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        
        return self.granted
    
    def revoke(self):
        """Revoke this consent."""
        self.revoked = True
        self.revoked_at = timezone.now()
        self.save()
        
        logger.info(f"Consent revoked: {self.user.username} - {self.consent_type}")
        
        # Trigger data cleanup if necessary
        if self.consent_type == ConsentType.DATA_COLLECTION:
            self._trigger_data_deletion()
    
    def _trigger_data_deletion(self):
        """Trigger deletion of data when consent is revoked."""
        from .data_retention import DataRetentionService
        
        service = DataRetentionService()
        service.delete_user_data(self.user)


class ConsentManager:
    """
    Manages consent collection and validation.
    
    Age-Appropriate Consent:
    - Under 13: Requires parental consent (COPPA)
    - 13-17: Can give consent but parent notified (FERPA)
    - 18+: Can give own consent
    """
    
    @staticmethod
    def calculate_age(birth_date: date) -> int:
        """Calculate age from birth date."""
        today = date.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    
    @staticmethod
    def requires_parental_consent(user) -> bool:
        """Check if user requires parental consent."""
        if hasattr(user, 'studentprofile'):
            age = ConsentManager.calculate_age(user.studentprofile.date_of_birth)
            return age < 13
        return False
    
    @staticmethod
    def request_consent(
        user,
        consent_type: str,
        ip_address: str,
        user_agent: str = '',
        parent_guardian = None
    ) -> ConsentRecord:
        """
        Request consent from user.
        
        Args:
            user: User object
            consent_type: Type of consent
            ip_address: IP address
            user_agent: Browser info
            parent_guardian: Parent/guardian for minors
            
        Returns:
            ConsentRecord instance
        """
        # Check age
        is_minor = ConsentManager.requires_parental_consent(user)
        
        if is_minor and not parent_guardian:
            raise ValidationError("Parental consent required for users under 13")
        
        # Get consent text
        consent_text = ConsentManager.get_consent_text(consent_type, is_minor)
        
        # Create consent record
        consent = ConsentRecord.objects.create(
            user=user,
            consent_type=consent_type,
            granted=False,  # Will be set to True when user confirms
            is_minor=is_minor,
            parent_guardian=parent_guardian,
            ip_address=ip_address,
            user_agent=user_agent,
            consent_text_shown=consent_text,
            consent_version='1.0'
        )
        
        return consent
    
    @staticmethod
    def grant_consent(consent_record: ConsentRecord) -> bool:
        """
        Grant consent (user clicked "I Agree").
        
        Args:
            consent_record: ConsentRecord instance
            
        Returns:
            True if successful
        """
        consent_record.granted = True
        consent_record.granted_at = timezone.now()
        
        # Set expiration (1 year for minors, no expiration for adults)
        if consent_record.is_minor:
            consent_record.expires_at = timezone.now() + timedelta(days=365)
        
        consent_record.save()
        
        logger.info(f"Consent granted: {consent_record.user.username} - {consent_record.consent_type}")
        
        return True
    
    @staticmethod
    def check_consent(user, consent_type: str) -> bool:
        """
        Check if user has valid consent.
        
        Args:
            user: User object
            consent_type: Type of consent
            
        Returns:
            True if valid consent exists
        """
        consent = ConsentRecord.objects.filter(
            user=user,
            consent_type=consent_type,
            granted=True,
            revoked=False
        ).order_by('-granted_at').first()
        
        if not consent:
            return False
        
        return consent.is_valid()
    
    @staticmethod
    def get_consent_text(consent_type: str, is_minor: bool = False) -> str:
        """Get age-appropriate consent text."""
        
        texts = {
            ConsentType.DATA_COLLECTION: {
                'adult': """
                We collect and use your academic data (grades, attendance, coursework) to:
                • Track your academic progress
                • Provide personalized learning recommendations
                • Help teachers support your learning
                
                Your data is encrypted and kept secure. You can withdraw consent anytime.
                """,
                'minor': """
                Dear Parent/Guardian,
                
                We'd like to collect and use your child's academic data (grades, attendance, coursework) to:
                • Track their academic progress
                • Provide personalized learning support
                • Help teachers identify when extra help is needed
                
                Your child's data is encrypted and kept secure. You can withdraw consent anytime.
                """
            },
            ConsentType.PREDICTION_ANALYTICS: {
                'adult': """
                We use AI to predict your academic performance to:
                • Identify early if you might struggle in a course
                • Suggest study resources and support
                • Help you stay on track to meet your goals
                
                Predictions are private - only you, your teachers, and school counselors can see them.
                These predictions support, not replace, your teachers' judgment.
                """,
                'minor': """
                Dear Parent/Guardian,
                
                We use AI to predict your child's academic performance to:
                • Identify early if they might struggle in a course
                • Suggest study resources and support
                • Help teachers provide timely assistance
                
                Predictions are private and used only to support learning.
                You'll be notified if concerns arise.
                """
            },
            ConsentType.THIRD_PARTY_SHARING: {
                'adult': """
                We may share limited data with:
                • Learning management systems (Google Classroom, Canvas)
                • Educational assessment tools
                • College application services (with your explicit permission)
                
                We never sell your data. Third parties must sign agreements to protect your privacy.
                """,
                'minor': """
                Dear Parent/Guardian,
                
                We may share limited data with trusted educational partners to improve learning.
                All partners must sign agreements to protect your child's privacy.
                We never sell student data.
                """
            }
        }
        
        key = 'minor' if is_minor else 'adult'
        return texts.get(consent_type, {}).get(key, 'Default consent text')


# ============================================================================
# DATA RETENTION
# ============================================================================

class RetentionPolicy(models.Model):
    """
    Defines data retention policies.
    
    Compliance: FERPA (5 years), GDPR (data minimization)
    """
    
    data_category = models.CharField(
        max_length=100,
        unique=True,
        help_text="Category of data (e.g., 'student_grades', 'predictions')"
    )
    retention_period_days = models.IntegerField(
        help_text="Number of days to retain data"
    )
    legal_requirement = models.TextField(
        blank=True,
        help_text="Legal basis for retention period (e.g., 'FERPA requires 5 years')"
    )
    auto_delete = models.BooleanField(
        default=True,
        help_text="Whether to automatically delete after retention period"
    )
    anonymize_instead = models.BooleanField(
        default=False,
        help_text="Anonymize instead of delete (for research)"
    )
    
    class Meta:
        db_table = 'retention_policy'
        verbose_name_plural = 'Retention Policies'


class DataRetentionService:
    """
    Handles data retention and deletion.
    
    Features:
    - Automatic deletion after retention period
    - Export user data (GDPR Right to Data Portability)
    - Delete user data (GDPR Right to Erasure)
    - Anonymization for research
    """
    
    # Default retention periods (days)
    RETENTION_PERIODS = {
        'student_profile': 365 * 5,  # 5 years (FERPA)
        'grades': 365 * 5,  # 5 years
        'attendance': 365 * 3,  # 3 years
        'predictions': 365 * 1,  # 1 year
        'study_sessions': 365 * 1,  # 1 year
        'fetched_data': 90,  # 90 days
        'access_logs': 365 * 2,  # 2 years
        'alerts': 180,  # 6 months
    }
    
    def cleanup_expired_data(self):
        """
        Clean up data past retention period.
        
        Run daily via Celery Beat.
        """
        from .external_integration_models import FetchedData
        from .django_models import PredictionHistory, StudySession, AlertNotification
        
        # Clean up fetched data (90 days)
        cutoff = timezone.now() - timedelta(days=self.RETENTION_PERIODS['fetched_data'])
        deleted = FetchedData.objects.filter(fetched_at__lt=cutoff).delete()
        logger.info(f"Deleted {deleted[0]} expired fetched data records")
        
        # Clean up old predictions (1 year)
        cutoff = timezone.now() - timedelta(days=self.RETENTION_PERIODS['predictions'])
        deleted = PredictionHistory.objects.filter(prediction_date__lt=cutoff).delete()
        logger.info(f"Deleted {deleted[0]} expired prediction records")
        
        # Clean up old alerts (6 months)
        cutoff = timezone.now() - timedelta(days=self.RETENTION_PERIODS['alerts'])
        deleted = AlertNotification.objects.filter(created_at__lt=cutoff).delete()
        logger.info(f"Deleted {deleted[0]} expired alert records")
    
    def export_user_data(self, user) -> Dict[str, Any]:
        """
        Export all user data (GDPR Right to Data Portability).
        
        Args:
            user: User object
            
        Returns:
            Dictionary with all user data
        """
        from .django_models import StudentProfile, PredictionHistory, StudySession
        from .access_control import AccessLog
        
        export_data = {
            'user_info': {
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'date_joined': str(user.date_joined),
            },
            'consent_records': [],
            'predictions': [],
            'study_sessions': [],
            'access_logs': [],
        }
        
        # Get student profile
        if hasattr(user, 'studentprofile'):
            student = user.studentprofile
            export_data['student_profile'] = {
                'grade_level': student.grade_level,
                'enrollment_year': student.enrollment_year,
                'current_gpa': float(student.current_gpa) if student.current_gpa else None,
            }
            
            # Get predictions
            predictions = PredictionHistory.objects.filter(student=student)
            export_data['predictions'] = [
                {
                    'date': str(p.prediction_date),
                    'predicted_grade': float(p.predicted_grade),
                    'confidence': float(p.confidence_score),
                    'risk_level': p.risk_level,
                }
                for p in predictions
            ]
            
            # Get study sessions
            sessions = StudySession.objects.filter(student=student)
            export_data['study_sessions'] = [
                {
                    'date': str(s.session_date),
                    'duration': s.duration_minutes,
                    'subject': s.subject,
                }
                for s in sessions
            ]
        
        # Get consent records
        consents = ConsentRecord.objects.filter(user=user)
        export_data['consent_records'] = [
            {
                'type': c.consent_type,
                'granted': c.granted,
                'granted_at': str(c.granted_at),
                'revoked': c.revoked,
            }
            for c in consents
        ]
        
        # Get access logs (last 100)
        logs = AccessLog.objects.filter(user=user).order_by('-timestamp')[:100]
        export_data['access_logs'] = [
            {
                'action': log.action,
                'timestamp': str(log.timestamp),
                'ip_address': log.ip_address,
            }
            for log in logs
        ]
        
        logger.info(f"Exported data for user: {user.username}")
        
        return export_data
    
    def delete_user_data(self, user):
        """
        Delete all user data (GDPR Right to Erasure).
        
        Args:
            user: User object
        """
        from .django_models import StudentProfile, PredictionHistory, StudySession, AlertNotification
        from .external_integration_models import StudentDataMapping, FetchedData
        from .access_control import AccessLog
        
        # Delete student data
        if hasattr(user, 'studentprofile'):
            student = user.studentprofile
            
            # Delete predictions
            PredictionHistory.objects.filter(student=student).delete()
            
            # Delete study sessions
            StudySession.objects.filter(student=student).delete()
            
            # Delete alerts
            AlertNotification.objects.filter(student=student).delete()
            
            # Delete fetched data
            FetchedData.objects.filter(student=student).delete()
            
            # Delete data mappings
            StudentDataMapping.objects.filter(student=student).delete()
            
            # Delete profile
            student.delete()
        
        # Delete consent records
        ConsentRecord.objects.filter(user=user).delete()
        
        # Anonymize access logs (keep for audit but remove PII)
        AccessLog.objects.filter(user=user).update(
            user=None,
            details={'anonymized': True}
        )
        
        # Delete user account
        user.delete()
        
        logger.info(f"Deleted all data for user: {user.username}")
    
    def anonymize_for_research(self, user):
        """
        Anonymize user data for research purposes.
        
        Removes PII but keeps academic patterns.
        """
        from .django_models import StudentProfile, PredictionHistory
        
        if hasattr(user, 'studentprofile'):
            student = user.studentprofile
            
            # Anonymize student profile
            student.user = None
            student.save()
            
            # Keep predictions but remove identifiers
            PredictionHistory.objects.filter(student=student).update(
                student=None
            )
        
        logger.info(f"Anonymized data for research: {user.username}")


# ============================================================================
# PRIVACY DASHBOARD
# ============================================================================

class PrivacyDashboard:
    """
    Self-service privacy controls for users.
    
    Features:
    - View what data is collected
    - Manage consent
    - Export data
    - Request deletion
    """
    
    @staticmethod
    def get_user_privacy_summary(user) -> Dict[str, Any]:
        """
        Get privacy summary for user.
        
        Returns:
            {
                'consents': [...],
                'data_collected': [...],
                'access_history': [...],
                'retention_info': {...}
            }
        """
        from .django_models import PredictionHistory, StudySession
        
        # Get consents
        consents = ConsentRecord.objects.filter(user=user)
        consent_summary = [
            {
                'type': c.get_consent_type_display(),
                'granted': c.granted,
                'date': c.granted_at,
                'valid': c.is_valid(),
            }
            for c in consents
        ]
        
        # Get data collected
        data_summary = []
        if hasattr(user, 'studentprofile'):
            student = user.studentprofile
            
            predictions_count = PredictionHistory.objects.filter(student=student).count()
            sessions_count = StudySession.objects.filter(student=student).count()
            
            data_summary = [
                {'type': 'Predictions', 'count': predictions_count},
                {'type': 'Study Sessions', 'count': sessions_count},
            ]
        
        # Get recent access (last 10)
        from .access_control import AccessLog
        recent_access = AccessLog.objects.filter(user=user).order_by('-timestamp')[:10]
        access_summary = [
            {
                'action': log.action,
                'date': log.timestamp,
                'ip': log.ip_address,
            }
            for log in recent_access
        ]
        
        return {
            'consents': consent_summary,
            'data_collected': data_summary,
            'access_history': access_summary,
            'retention_info': DataRetentionService.RETENTION_PERIODS,
        }


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
# Request consent from user:

from consent_management import ConsentManager, ConsentType

# For adult user
consent = ConsentManager.request_consent(
    user=student_user,
    consent_type=ConsentType.PREDICTION_ANALYTICS,
    ip_address='192.168.1.10',
    user_agent='Mozilla/5.0...'
)

# User clicks "I Agree"
ConsentManager.grant_consent(consent)

# For minor (requires parental consent)
parent_user = User.objects.get(username='parent')
consent = ConsentManager.request_consent(
    user=child_user,
    consent_type=ConsentType.DATA_COLLECTION,
    ip_address='192.168.1.10',
    parent_guardian=parent_user
)


# Check if user has consent:
has_consent = ConsentManager.check_consent(user, ConsentType.PREDICTION_ANALYTICS)
if not has_consent:
    # Redirect to consent page
    pass


# Export user data:
service = DataRetentionService()
data = service.export_user_data(user)

# Save to file
with open(f'{user.username}_data.json', 'w') as f:
    json.dump(data, f, indent=2)


# Delete user data:
service.delete_user_data(user)


# Get privacy dashboard:
from consent_management import PrivacyDashboard

summary = PrivacyDashboard.get_user_privacy_summary(user)
print(summary)
"""
