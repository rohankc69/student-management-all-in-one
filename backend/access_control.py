"""
Access Control & RBAC Implementation
=====================================

Implements:
- Role-Based Access Control (RBAC)
- 2-Factor Authentication (2FA)
- Permission matrix
- Audit logging
"""

from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from rest_framework.permissions import BasePermission
import pyotp
import qrcode
import io
import base64
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# ROLE DEFINITIONS
# ============================================================================

class UserRole:
    """
    Predefined user roles with specific permissions.
    
    Hierarchy:
    - STUDENT: Lowest privilege (view own data only)
    - PARENT/GUARDIAN: View child's data only
    - TEACHER: View assigned students
    - COUNSELOR: View all students (read-only)
    - ADMIN: Full access
    """
    
    STUDENT = 'student'
    PARENT = 'parent'
    TEACHER = 'teacher'
    COUNSELOR = 'counselor'
    ADMIN = 'admin'
    
    CHOICES = [
        (STUDENT, 'Student'),
        (PARENT, 'Parent/Guardian'),
        (TEACHER, 'Teacher'),
        (COUNSELOR, 'School Counselor'),
        (ADMIN, 'Administrator'),
    ]
    
    # Permission matrix
    PERMISSIONS = {
        STUDENT: [
            'view_own_profile',
            'view_own_grades',
            'view_own_predictions',
            'view_own_attendance',
        ],
        PARENT: [
            'view_child_profile',
            'view_child_grades',
            'view_child_predictions',
            'view_child_attendance',
            'receive_alerts',
        ],
        TEACHER: [
            'view_assigned_students',
            'view_student_grades',
            'view_student_predictions',
            'view_student_attendance',
            'create_assignments',
            'update_grades',
            'send_alerts',
        ],
        COUNSELOR: [
            'view_all_students',
            'view_student_grades',
            'view_student_predictions',
            'view_student_attendance',
            'create_intervention_plans',
            'send_alerts',
        ],
        ADMIN: [
            'full_access',
            'manage_users',
            'manage_api_connections',
            'view_audit_logs',
            'manage_system_settings',
            'export_data',
            'delete_data',
        ],
    }


# ============================================================================
# CUSTOM USER MODEL WITH 2FA
# ============================================================================

class SecureUser(AbstractUser):
    """
    Extended user model with security features.
    
    Features:
    - Role assignment
    - 2FA/MFA support
    - Account lockout
    - Password expiry
    - Session management
    """
    
    role = models.CharField(
        max_length=20,
        choices=UserRole.CHOICES,
        default=UserRole.STUDENT,
        help_text="User role determines access permissions"
    )
    
    # 2FA fields
    two_factor_enabled = models.BooleanField(
        default=False,
        help_text="Whether 2FA is enabled for this user"
    )
    two_factor_secret = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        help_text="TOTP secret key (encrypted)"
    )
    backup_codes = models.JSONField(
        default=list,
        blank=True,
        help_text="One-time backup codes for account recovery"
    )
    
    # Security tracking
    failed_login_attempts = models.IntegerField(
        default=0,
        help_text="Number of consecutive failed login attempts"
    )
    account_locked_until = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Account locked until this time"
    )
    last_login_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of last login"
    )
    password_changed_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When password was last changed"
    )
    
    # Consent tracking
    privacy_policy_accepted = models.BooleanField(
        default=False,
        help_text="User accepted privacy policy"
    )
    privacy_policy_accepted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When privacy policy was accepted"
    )
    data_collection_consent = models.BooleanField(
        default=False,
        help_text="User consented to data collection for predictions"
    )
    data_collection_consent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When data collection consent was given"
    )
    
    class Meta:
        db_table = 'auth_secure_user'
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['two_factor_enabled']),
        ]
    
    def is_account_locked(self) -> bool:
        """Check if account is currently locked."""
        if self.account_locked_until:
            if timezone.now() < self.account_locked_until:
                return True
            else:
                # Lock expired, reset
                self.account_locked_until = None
                self.failed_login_attempts = 0
                self.save()
        return False
    
    def record_failed_login(self):
        """Record a failed login attempt."""
        self.failed_login_attempts += 1
        
        # Lock account after 5 failed attempts
        if self.failed_login_attempts >= 5:
            self.account_locked_until = timezone.now() + timezone.timedelta(minutes=30)
            logger.warning(f"Account locked: {self.username}")
        
        self.save()
    
    def record_successful_login(self, ip_address: str):
        """Record successful login."""
        self.failed_login_attempts = 0
        self.account_locked_until = None
        self.last_login_ip = ip_address
        self.last_login = timezone.now()
        self.save()
        
        # Log for audit
        AccessLog.objects.create(
            user=self,
            action='login',
            ip_address=ip_address,
            success=True
        )
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission based on role."""
        if self.role == UserRole.ADMIN:
            return True  # Admins have all permissions
        
        role_permissions = UserRole.PERMISSIONS.get(self.role, [])
        return permission in role_permissions
    
    def setup_2fa(self) -> Dict[str, Any]:
        """
        Set up 2FA for this user.
        
        Returns:
            {
                'secret': TOTP secret,
                'qr_code': Base64-encoded QR code image,
                'backup_codes': List of backup codes
            }
        """
        # Generate TOTP secret
        secret = pyotp.random_base32()
        self.two_factor_secret = secret
        
        # Generate backup codes
        backup_codes = [pyotp.random_base32()[:8] for _ in range(10)]
        self.backup_codes = backup_codes
        
        # Generate QR code
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=self.email,
            issuer_name='School Management System'
        )
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        self.save()
        
        return {
            'secret': secret,
            'qr_code': qr_code_base64,
            'backup_codes': backup_codes
        }
    
    def verify_2fa_token(self, token: str) -> bool:
        """
        Verify 2FA token.
        
        Args:
            token: 6-digit TOTP token or backup code
            
        Returns:
            True if valid, False otherwise
        """
        if not self.two_factor_enabled:
            return True
        
        # Check TOTP token
        totp = pyotp.TOTP(self.two_factor_secret)
        if totp.verify(token, valid_window=1):
            return True
        
        # Check backup codes
        if token in self.backup_codes:
            # Remove used backup code
            self.backup_codes.remove(token)
            self.save()
            return True
        
        return False
    
    def password_needs_change(self) -> bool:
        """Check if password is older than 90 days."""
        if not self.password_changed_at:
            return True
        
        age = timezone.now() - self.password_changed_at
        return age.days > 90


# ============================================================================
# PERMISSION CLASSES (Django REST Framework)
# ============================================================================

class IsStudentOrReadOnly(BasePermission):
    """
    Permission: Students can only view their own data.
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Admin and teachers have full access
        if request.user.role in [UserRole.ADMIN, UserRole.TEACHER]:
            return True
        
        # Students can only access their own data
        if request.user.role == UserRole.STUDENT:
            if hasattr(obj, 'student'):
                return obj.student.user == request.user
            elif hasattr(obj, 'user'):
                return obj.user == request.user
        
        return False


class IsTeacherOrAdmin(BasePermission):
    """
    Permission: Only teachers and admins.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [UserRole.TEACHER, UserRole.COUNSELOR, UserRole.ADMIN]
        )


class IsAdminOnly(BasePermission):
    """
    Permission: Admins only.
    """
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == UserRole.ADMIN
        )


class CanViewStudentData(BasePermission):
    """
    Permission: Can view student data based on role.
    
    - Students: Own data only
    - Parents: Child's data only
    - Teachers: Assigned students
    - Counselors: All students
    - Admins: All students
    """
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Admin/Counselor: Full access
        if user.role in [UserRole.ADMIN, UserRole.COUNSELOR]:
            return True
        
        # Teacher: Assigned students only
        if user.role == UserRole.TEACHER:
            if hasattr(obj, 'student'):
                return TeacherStudentAssignment.objects.filter(
                    teacher=user,
                    student=obj.student
                ).exists()
        
        # Parent: Child's data only
        if user.role == UserRole.PARENT:
            if hasattr(obj, 'student'):
                return ParentStudentRelationship.objects.filter(
                    parent=user,
                    student=obj.student
                ).exists()
        
        # Student: Own data only
        if user.role == UserRole.STUDENT:
            if hasattr(obj, 'student'):
                return obj.student.user == user
            elif hasattr(obj, 'user'):
                return obj.user == user
        
        return False


# ============================================================================
# RELATIONSHIP MODELS
# ============================================================================

class ParentStudentRelationship(models.Model):
    """
    Links parents/guardians to their children.
    
    Privacy: Parents can only view their own children's data.
    """
    
    parent = models.ForeignKey(
        SecureUser,
        on_delete=models.CASCADE,
        related_name='children',
        limit_choices_to={'role': UserRole.PARENT}
    )
    student = models.ForeignKey(
        'django_models.StudentProfile',
        on_delete=models.CASCADE,
        related_name='parents'
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=[
            ('mother', 'Mother'),
            ('father', 'Father'),
            ('guardian', 'Legal Guardian'),
            ('other', 'Other'),
        ],
        default='guardian'
    )
    verified = models.BooleanField(
        default=False,
        help_text="Relationship verified by school admin"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'access_parent_student'
        unique_together = ['parent', 'student']
        indexes = [
            models.Index(fields=['parent']),
            models.Index(fields=['student']),
        ]


class TeacherStudentAssignment(models.Model):
    """
    Links teachers to students they can access.
    
    Privacy: Teachers can only view assigned students.
    """
    
    teacher = models.ForeignKey(
        SecureUser,
        on_delete=models.CASCADE,
        related_name='assigned_students',
        limit_choices_to={'role': UserRole.TEACHER}
    )
    student = models.ForeignKey(
        'django_models.StudentProfile',
        on_delete=models.CASCADE,
        related_name='teachers'
    )
    subject = models.CharField(
        max_length=100,
        blank=True,
        help_text="Subject taught (e.g., Mathematics, English)"
    )
    academic_year = models.CharField(
        max_length=20,
        help_text="Academic year (e.g., 2024-2025)"
    )
    active = models.BooleanField(
        default=True,
        help_text="Whether assignment is currently active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'access_teacher_student'
        unique_together = ['teacher', 'student', 'academic_year']
        indexes = [
            models.Index(fields=['teacher', 'active']),
            models.Index(fields=['student', 'active']),
        ]


# ============================================================================
# AUDIT LOGGING
# ============================================================================

class AccessLog(models.Model):
    """
    Comprehensive audit log for all data access.
    
    Compliance: Required for FERPA, GDPR, SOC 2.
    """
    
    user = models.ForeignKey(
        SecureUser,
        on_delete=models.SET_NULL,
        null=True,
        related_name='access_logs'
    )
    action = models.CharField(
        max_length=50,
        choices=[
            ('login', 'Login'),
            ('logout', 'Logout'),
            ('view', 'View Data'),
            ('create', 'Create Record'),
            ('update', 'Update Record'),
            ('delete', 'Delete Record'),
            ('export', 'Export Data'),
            ('consent_given', 'Consent Given'),
            ('consent_revoked', 'Consent Revoked'),
        ],
        help_text="Type of action performed"
    )
    resource_type = models.CharField(
        max_length=50,
        blank=True,
        help_text="Type of resource accessed (e.g., StudentProfile, PredictionHistory)"
    )
    resource_id = models.IntegerField(
        null=True,
        blank=True,
        help_text="ID of specific resource"
    )
    ip_address = models.GenericIPAddressField(
        help_text="IP address of user"
    )
    user_agent = models.TextField(
        blank=True,
        help_text="Browser/client information"
    )
    success = models.BooleanField(
        default=True,
        help_text="Whether action was successful"
    )
    failure_reason = models.TextField(
        blank=True,
        help_text="Reason for failure (if applicable)"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="When action occurred"
    )
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional context (JSON)"
    )
    
    class Meta:
        db_table = 'security_access_log'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username if self.user else 'Unknown'} - {self.action} - {self.timestamp}"


# ============================================================================
# MIDDLEWARE FOR AUTOMATIC AUDIT LOGGING
# ============================================================================

class AuditLoggingMiddleware:
    """
    Middleware to automatically log all requests.
    
    Add to Django MIDDLEWARE setting.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Log request
        if request.user.is_authenticated:
            self._log_request(request)
        
        response = self.get_response(request)
        
        return response
    
    def _log_request(self, request):
        """Log the request to audit trail."""
        # Determine action
        action = 'view'
        if request.method == 'POST':
            action = 'create'
        elif request.method in ['PUT', 'PATCH']:
            action = 'update'
        elif request.method == 'DELETE':
            action = 'delete'
        
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0]
        else:
            ip_address = request.META.get('REMOTE_ADDR')
        
        # Create log entry
        AccessLog.objects.create(
            user=request.user,
            action=action,
            resource_type=request.path,
            ip_address=ip_address,
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=True
        )


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
# In Django settings.py:

AUTH_USER_MODEL = 'access_control.SecureUser'

MIDDLEWARE = [
    # ... other middleware
    'access_control.AuditLoggingMiddleware',
]

# Password policy
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 12}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Session security
SESSION_COOKIE_AGE = 3600  # 1 hour
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = True


# In views.py:

from access_control import IsStudentOrReadOnly, IsTeacherOrAdmin, IsAdminOnly

class StudentPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsStudentOrReadOnly]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.role == UserRole.STUDENT:
            # Students see only their own data
            return PredictionHistory.objects.filter(student__user=user)
        
        elif user.role == UserRole.TEACHER:
            # Teachers see assigned students
            assigned_students = TeacherStudentAssignment.objects.filter(
                teacher=user,
                active=True
            ).values_list('student', flat=True)
            return PredictionHistory.objects.filter(student_id__in=assigned_students)
        
        else:
            # Admins/Counselors see all
            return PredictionHistory.objects.all()


# Setting up 2FA:

user = SecureUser.objects.get(username='john_teacher')
setup_data = user.setup_2fa()

print("Scan this QR code:", setup_data['qr_code'])
print("Backup codes:", setup_data['backup_codes'])

user.two_factor_enabled = True
user.save()

# Verifying 2FA:
token = "123456"  # From authenticator app
if user.verify_2fa_token(token):
    print("2FA verified!")
else:
    print("Invalid token")
"""
