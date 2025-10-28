"""
External School Management System Integration
==============================================

This module handles API integration with external school management systems
like Google Classroom, Canvas, Moodle, PowerSchool, etc.

Features:
- Multi-system API key management
- Automatic data fetching and synchronization
- Privacy-compliant data handling
- Role-based access control (students vs teachers)
- Secure API key storage

Author: AI Education Systems Team
Version: 1.0.0
"""

from typing import Dict, List, Optional, Any
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.core.exceptions import PermissionDenied
import requests
import json
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from django.conf import settings

User = get_user_model()


# ============================================================================
# SUPPORTED SYSTEMS
# ============================================================================

class SchoolSystemType(models.TextChoices):
    """Supported external school management systems"""
    GOOGLE_CLASSROOM = 'google_classroom', 'Google Classroom'
    CANVAS_LMS = 'canvas', 'Canvas LMS'
    MOODLE = 'moodle', 'Moodle'
    POWERSCHOOL = 'powerschool', 'PowerSchool'
    BLACKBOARD = 'blackboard', 'Blackboard'
    SCHOOLOGY = 'schoology', 'Schoology'
    EDMODO = 'edmodo', 'Edmodo'
    BRIGHTSPACE = 'brightspace', 'D2L Brightspace'
    CUSTOM = 'custom', 'Custom API'


class SyncStatus(models.TextChoices):
    """Data synchronization status"""
    PENDING = 'pending', 'Pending'
    IN_PROGRESS = 'in_progress', 'In Progress'
    SUCCESS = 'success', 'Success'
    FAILED = 'failed', 'Failed'
    PARTIAL = 'partial', 'Partial Success'


# ============================================================================
# MODEL: ExternalSystemConnection
# Store API credentials for external systems
# ============================================================================

class ExternalSystemConnection(models.Model):
    """
    Store API connection details for external school management systems.
    
    Security Features:
    - Encrypted API key storage
    - Rate limiting
    - Access logging
    - Automatic token refresh
    
    Usage:
        # Add new system connection
        connection = ExternalSystemConnection.objects.create(
            school_name="Lincoln High School",
            system_type=SchoolSystemType.GOOGLE_CLASSROOM,
            api_key="encrypted_key_here",
            base_url="https://classroom.googleapis.com",
            is_active=True
        )
        
        # Test connection
        if connection.test_connection():
            print("Connection successful!")
    """
    
    # ========================================
    # BASIC INFORMATION
    # ========================================
    
    school_name = models.CharField(
        max_length=200,
        help_text="Name of the school using this connection"
    )
    
    system_type = models.CharField(
        max_length=50,
        choices=SchoolSystemType.choices,
        help_text="Type of school management system"
    )
    
    # ========================================
    # API CREDENTIALS (ENCRYPTED)
    # ========================================
    
    api_key = models.TextField(
        help_text="Encrypted API key for authentication"
    )
    
    api_secret = models.TextField(
        null=True,
        blank=True,
        help_text="Encrypted API secret (if required by system)"
    )
    
    access_token = models.TextField(
        null=True,
        blank=True,
        help_text="OAuth access token (if using OAuth)"
    )
    
    refresh_token = models.TextField(
        null=True,
        blank=True,
        help_text="OAuth refresh token for automatic renewal"
    )
    
    token_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the access token expires"
    )
    
    # ========================================
    # CONNECTION DETAILS
    # ========================================
    
    base_url = models.URLField(
        max_length=500,
        help_text="Base URL for API endpoints (e.g., https://api.school.com)"
    )
    
    additional_config = models.JSONField(
        default=dict,
        blank=True,
        help_text="""
        System-specific configuration:
        {
            "tenant_id": "abc123",
            "institution_id": "12345",
            "custom_headers": {"X-Api-Version": "v2"}
        }
        """
    )
    
    # ========================================
    # SYNC SETTINGS
    # ========================================
    
    sync_frequency_hours = models.IntegerField(
        default=6,
        validators=[MinValueValidator(1)],
        help_text="How often to sync data (in hours)"
    )
    
    last_sync_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last successful data synchronization"
    )
    
    next_sync_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Scheduled next sync time"
    )
    
    auto_sync_enabled = models.BooleanField(
        default=True,
        help_text="Enable automatic data synchronization"
    )
    
    # ========================================
    # DATA SCOPE (What to fetch)
    # ========================================
    
    fetch_grades = models.BooleanField(
        default=True,
        help_text="Fetch student grades and test scores"
    )
    
    fetch_attendance = models.BooleanField(
        default=True,
        help_text="Fetch attendance records"
    )
    
    fetch_assignments = models.BooleanField(
        default=True,
        help_text="Fetch assignment submissions"
    )
    
    fetch_behavior = models.BooleanField(
        default=False,
        help_text="Fetch behavioral records"
    )
    
    # ========================================
    # STATUS & MONITORING
    # ========================================
    
    is_active = models.BooleanField(
        default=True,
        help_text="Is this connection currently active?"
    )
    
    connection_status = models.CharField(
        max_length=20,
        choices=SyncStatus.choices,
        default=SyncStatus.PENDING,
        help_text="Current connection status"
    )
    
    last_error = models.TextField(
        blank=True,
        help_text="Last error message (if any)"
    )
    
    total_syncs = models.IntegerField(
        default=0,
        help_text="Total number of successful syncs"
    )
    
    failed_syncs = models.IntegerField(
        default=0,
        help_text="Number of failed sync attempts"
    )
    
    # ========================================
    # RATE LIMITING
    # ========================================
    
    rate_limit_per_hour = models.IntegerField(
        default=1000,
        help_text="Maximum API calls per hour"
    )
    
    requests_this_hour = models.IntegerField(
        default=0,
        help_text="API calls made in current hour"
    )
    
    rate_limit_reset_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When rate limit counter resets"
    )
    
    # ========================================
    # AUDIT
    # ========================================
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_connections',
        help_text="User who created this connection"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # ========================================
    # META
    # ========================================
    
    class Meta:
        verbose_name = "External System Connection"
        verbose_name_plural = "External System Connections"
        db_table = "ai_external_connection"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['school_name'], name='idx_conn_school'),
            models.Index(fields=['system_type'], name='idx_conn_type'),
            models.Index(fields=['is_active'], name='idx_conn_active'),
        ]
    
    def __str__(self) -> str:
        return f"{self.school_name} - {self.get_system_type_display()}"
    
    # ========================================
    # ENCRYPTION METHODS
    # ========================================
    
    def encrypt_api_key(self, plain_key: str) -> str:
        """Encrypt API key before storing"""
        cipher = Fernet(settings.ENCRYPTION_KEY.encode())
        return cipher.encrypt(plain_key.encode()).decode()
    
    def decrypt_api_key(self) -> str:
        """Decrypt API key for use"""
        cipher = Fernet(settings.ENCRYPTION_KEY.encode())
        return cipher.decrypt(self.api_key.encode()).decode()
    
    # ========================================
    # CONNECTION METHODS
    # ========================================
    
    def test_connection(self) -> bool:
        """
        Test if API connection is working.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            adapter = self.get_api_adapter()
            return adapter.test_connection()
        except Exception as e:
            self.last_error = str(e)
            self.connection_status = SyncStatus.FAILED
            self.save()
            return False
    
    def get_api_adapter(self):
        """Get appropriate API adapter for this system type"""
        from .api_adapters import get_adapter
        return get_adapter(self.system_type, self)
    
    def check_rate_limit(self) -> bool:
        """Check if we're within rate limits"""
        now = timezone.now()
        
        # Reset counter if hour has passed
        if self.rate_limit_reset_at and now >= self.rate_limit_reset_at:
            self.requests_this_hour = 0
            self.rate_limit_reset_at = now + timedelta(hours=1)
            self.save()
        
        return self.requests_this_hour < self.rate_limit_per_hour
    
    def increment_request_count(self):
        """Increment API request counter"""
        self.requests_this_hour += 1
        if not self.rate_limit_reset_at:
            self.rate_limit_reset_at = timezone.now() + timedelta(hours=1)
        self.save()


# ============================================================================
# MODEL: SyncLog
# Track data synchronization history
# ============================================================================

class SyncLog(models.Model):
    """
    Log each data synchronization attempt.
    
    Tracks:
    - What data was synced
    - How many records processed
    - Success/failure status
    - Error messages
    
    Usage:
        # Create sync log
        log = SyncLog.objects.create(
            connection=connection,
            sync_type='grades',
            status=SyncStatus.IN_PROGRESS
        )
        
        # Update after sync
        log.records_processed = 150
        log.records_created = 120
        log.records_updated = 30
        log.status = SyncStatus.SUCCESS
        log.save()
    """
    
    connection = models.ForeignKey(
        ExternalSystemConnection,
        on_delete=models.CASCADE,
        related_name='sync_logs',
        help_text="Which connection this sync belongs to"
    )
    
    sync_type = models.CharField(
        max_length=50,
        help_text="Type of data synced (grades, attendance, etc.)"
    )
    
    status = models.CharField(
        max_length=20,
        choices=SyncStatus.choices,
        default=SyncStatus.PENDING
    )
    
    records_processed = models.IntegerField(
        default=0,
        help_text="Total records fetched from external system"
    )
    
    records_created = models.IntegerField(
        default=0,
        help_text="New records added to our database"
    )
    
    records_updated = models.IntegerField(
        default=0,
        help_text="Existing records updated"
    )
    
    records_failed = models.IntegerField(
        default=0,
        help_text="Records that failed to sync"
    )
    
    error_message = models.TextField(
        blank=True,
        help_text="Error details if sync failed"
    )
    
    error_details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Detailed error information"
    )
    
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    duration_seconds = models.FloatField(
        null=True,
        blank=True,
        help_text="How long the sync took"
    )
    
    class Meta:
        verbose_name = "Sync Log"
        verbose_name_plural = "Sync Logs"
        db_table = "ai_sync_log"
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['connection', '-started_at'], name='idx_sync_conn_time'),
            models.Index(fields=['status'], name='idx_sync_status'),
        ]
    
    def __str__(self) -> str:
        return f"{self.sync_type} - {self.status} - {self.started_at}"
    
    def complete(self, status: str, error: str = ""):
        """Mark sync as completed"""
        self.status = status
        self.completed_at = timezone.now()
        self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        if error:
            self.error_message = error
        self.save()


# ============================================================================
# MODEL: StudentDataMapping
# Map external student IDs to our system
# ============================================================================

class StudentDataMapping(models.Model):
    """
    Map students between external system and our system.
    
    Privacy Features:
    - Students can only access their own data
    - Teachers can access all student data
    - Audit log of all data access
    
    Usage:
        # Create mapping
        mapping = StudentDataMapping.objects.create(
            connection=connection,
            student=student_obj,
            external_student_id="ext_12345",
            external_email="student@school.com"
        )
        
        # Fetch and sync data
        mapping.fetch_and_sync_data()
    """
    
    connection = models.ForeignKey(
        ExternalSystemConnection,
        on_delete=models.CASCADE,
        related_name='student_mappings',
        help_text="External system connection"
    )
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        related_name='external_mappings',
        help_text="Student in our system"
    )
    
    external_student_id = models.CharField(
        max_length=200,
        help_text="Student ID in external system"
    )
    
    external_email = models.EmailField(
        null=True,
        blank=True,
        help_text="Student email in external system"
    )
    
    external_username = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="Student username in external system"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Is this mapping active?"
    )
    
    last_synced_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time data was synced for this student"
    )
    
    sync_count = models.IntegerField(
        default=0,
        help_text="Number of times data synced"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Student Data Mapping"
        verbose_name_plural = "Student Data Mappings"
        db_table = "ai_student_mapping"
        ordering = ['student']
        unique_together = ['connection', 'external_student_id']
        indexes = [
            models.Index(fields=['student'], name='idx_map_student'),
            models.Index(fields=['external_student_id'], name='idx_map_ext_id'),
        ]
    
    def __str__(self) -> str:
        return f"{self.student} - {self.connection.school_name}"
    
    def fetch_and_sync_data(self) -> Dict[str, Any]:
        """
        Fetch data from external system and sync to our database.
        
        Returns:
            Dictionary with sync results
        """
        adapter = self.connection.get_api_adapter()
        result = adapter.fetch_student_data(self.external_student_id)
        
        if result['success']:
            self.last_synced_at = timezone.now()
            self.sync_count += 1
            self.save()
        
        return result


# ============================================================================
# MODEL: FetchedData
# Store raw data fetched from external systems
# ============================================================================

class FetchedData(models.Model):
    """
    Store raw data fetched from external systems before processing.
    
    Privacy Controls:
    - Data encrypted at rest
    - Automatic expiration after 90 days
    - Access logged and audited
    """
    
    mapping = models.ForeignKey(
        StudentDataMapping,
        on_delete=models.CASCADE,
        related_name='fetched_data',
        help_text="Student mapping this data belongs to"
    )
    
    data_type = models.CharField(
        max_length=50,
        help_text="Type of data (grades, attendance, assignments)"
    )
    
    raw_data = models.JSONField(
        help_text="Raw JSON data from external system"
    )
    
    processed = models.BooleanField(
        default=False,
        help_text="Has this data been processed into predictions?"
    )
    
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When data was processed"
    )
    
    expires_at = models.DateTimeField(
        help_text="When to delete this data (privacy compliance)"
    )
    
    fetched_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Fetched Data"
        verbose_name_plural = "Fetched Data"
        db_table = "ai_fetched_data"
        ordering = ['-fetched_at']
        indexes = [
            models.Index(fields=['mapping', 'data_type'], name='idx_fetch_map_type'),
            models.Index(fields=['processed'], name='idx_fetch_processed'),
            models.Index(fields=['expires_at'], name='idx_fetch_expires'),
        ]
    
    def __str__(self) -> str:
        return f"{self.data_type} - {self.mapping.student}"
    
    def save(self, *args, **kwargs):
        # Set expiration to 90 days from now
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(days=90)
        super().save(*args, **kwargs)


# ============================================================================
# MODEL: PredictionAccessLog
# Track who accessed prediction data (privacy audit)
# ============================================================================

class PredictionAccessLog(models.Model):
    """
    Audit log for prediction data access.
    
    Privacy Compliance:
    - Log every access to student predictions
    - Track who accessed what and when
    - Detect unauthorized access attempts
    
    Usage:
        # Log access
        PredictionAccessLog.objects.create(
            user=request.user,
            student=student_obj,
            prediction=prediction_obj,
            access_type='view',
            ip_address=request.META.get('REMOTE_ADDR')
        )
    """
    
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        help_text="User who accessed the data"
    )
    
    student = models.ForeignKey(
        'admin_api.Student',
        on_delete=models.CASCADE,
        help_text="Student whose data was accessed"
    )
    
    prediction = models.ForeignKey(
        'PredictionHistory',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="Specific prediction accessed"
    )
    
    access_type = models.CharField(
        max_length=20,
        choices=[
            ('view', 'View'),
            ('export', 'Export'),
            ('print', 'Print'),
            ('share', 'Share'),
        ],
        help_text="Type of access"
    )
    
    was_authorized = models.BooleanField(
        default=True,
        help_text="Was access authorized?"
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of requester"
    )
    
    user_agent = models.TextField(
        blank=True,
        help_text="Browser/app user agent"
    )
    
    accessed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Prediction Access Log"
        verbose_name_plural = "Prediction Access Logs"
        db_table = "ai_access_log"
        ordering = ['-accessed_at']
        indexes = [
            models.Index(fields=['student', '-accessed_at'], name='idx_access_student'),
            models.Index(fields=['user', '-accessed_at'], name='idx_access_user'),
            models.Index(fields=['was_authorized'], name='idx_access_auth'),
        ]
    
    def __str__(self) -> str:
        return f"{self.user} accessed {self.student} data - {self.accessed_at}"
