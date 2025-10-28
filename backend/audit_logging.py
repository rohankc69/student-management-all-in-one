"""
Tamper-Evident Audit Logging System
====================================

Implements comprehensive audit logging with:
- Append-only, immutable logs
- Hash chain for tamper detection
- Multi-tenant isolation
- Real-time alerting
- Retention policies
- BI/analytics views (no PII exposure)

Compliance: FERPA, COPPA, GDPR (audit trail), SOC 2 (logging)
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import hashlib
import json
import logging

from django.db import models
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


# ============================================================================
# AUDIT EVENT TYPES
# ============================================================================

class EventType(Enum):
    """Types of events to audit."""
    # Authentication
    AUTH_LOGIN = 'auth.login'
    AUTH_LOGOUT = 'auth.logout'
    AUTH_MFA_SUCCESS = 'auth.mfa.success'
    AUTH_MFA_FAILURE = 'auth.mfa.failure'
    AUTH_FAILED_LOGIN = 'auth.failed_login'
    AUTH_PASSWORD_CHANGE = 'auth.password.change'
    
    # Authorization
    AUTHZ_PERMISSION_DENIED = 'authz.permission_denied'
    AUTHZ_ROLE_CHANGE = 'authz.role_change'
    AUTHZ_PRIVILEGE_ESCALATION = 'authz.privilege_escalation'
    
    # Data access
    DATA_READ_GRADE = 'data.read.grade'
    DATA_READ_PREDICTION = 'data.read.prediction'
    DATA_READ_PII = 'data.read.pii'
    DATA_EDIT_GRADE = 'data.edit.grade'
    DATA_EXPORT = 'data.export'
    
    # User management
    USER_CREATE = 'user.create'
    USER_UPDATE = 'user.update'
    USER_DELETE = 'user.delete'
    USER_LINK_GUARDIAN = 'user.link_guardian'
    
    # Model management
    MODEL_DEPLOY = 'model.deploy'
    MODEL_VERSION_CHANGE = 'model.version.change'
    MODEL_RETRAIN = 'model.retrain'
    
    # Retention
    RETENTION_POLICY_CHANGE = 'retention.policy.change'
    RETENTION_DATA_DELETE = 'retention.data.delete'
    
    # Break-glass
    BREAK_GLASS_INITIATED = 'break_glass.initiated'
    BREAK_GLASS_ENDED = 'break_glass.ended'
    
    # System
    SYSTEM_CONFIG_CHANGE = 'system.config.change'
    SYSTEM_BACKUP = 'system.backup'


class EventResult(Enum):
    """Result of the audited action."""
    ALLOW = 'allow'
    DENY = 'deny'
    ERROR = 'error'


# ============================================================================
# AUDIT LOG MODEL
# ============================================================================

class AuditLog(models.Model):
    """
    Immutable audit log with hash chain for tamper detection.
    
    Schema:
    - event_id: Unique identifier
    - ts: Timestamp
    - tenant_id: Multi-tenant isolation
    - actor_id: User who performed action
    - role: Actor's role at time of action
    - mfa_level: MFA level at time of action
    - action: What was attempted
    - resource_type: Type of resource
    - resource_id: ID of resource
    - before_hash: Hash of previous log entry (chain)
    - after_hash: Hash of this entry
    - ip: IP address
    - device_id: Device fingerprint
    - result: Allow/deny/error
    - reason: Why allowed/denied
    - metadata: Additional context (JSON)
    """
    
    # Core fields
    event_id = models.CharField(max_length=100, unique=True, db_index=True, primary_key=True)
    ts = models.DateTimeField(db_index=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    
    # Actor
    actor_id = models.IntegerField(db_index=True)
    actor_username = models.CharField(max_length=150)
    role = models.CharField(max_length=20)
    mfa_level = models.IntegerField(default=0)
    
    # Action
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=50)
    resource_id = models.CharField(max_length=255, null=True, blank=True)
    
    # Hash chain
    before_hash = models.CharField(max_length=64)  # SHA-256 of previous entry
    after_hash = models.CharField(max_length=64)   # SHA-256 of this entry
    
    # Context
    ip_address = models.GenericIPAddressField()
    device_id = models.CharField(max_length=255, null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    # Result
    result = models.CharField(
        max_length=10,
        choices=[(r.value, r.value) for r in EventResult]
    )
    reason = models.TextField(null=True, blank=True)
    
    # Additional data
    metadata = models.JSONField(default=dict, blank=True)
    
    # Immutability marker
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        indexes = [
            models.Index(fields=['tenant_id', 'ts']),
            models.Index(fields=['actor_id', 'ts']),
            models.Index(fields=['action', 'ts']),
            models.Index(fields=['result', 'ts']),
        ]
        # Prevent updates/deletes (append-only)
        permissions = [
            ('append_audit_log', 'Can append to audit log'),
        ]
    
    def save(self, *args, **kwargs):
        """Override save to prevent updates."""
        if self.pk and AuditLog.objects.filter(pk=self.pk).exists():
            raise PermissionError("Cannot update audit log entries (immutable)")
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """Override delete to prevent deletion."""
        raise PermissionError("Cannot delete audit log entries (immutable)")
    
    def calculate_hash(self) -> str:
        """Calculate hash of this entry."""
        data = (
            f"{self.event_id}|{self.ts.isoformat()}|{self.tenant_id}|"
            f"{self.actor_id}|{self.action}|{self.resource_type}|{self.resource_id}|"
            f"{self.result}|{self.before_hash}"
        )
        return hashlib.sha256(data.encode()).hexdigest()
    
    @classmethod
    def verify_chain(cls, tenant_id: str, limit: int = 1000) -> Tuple[bool, List[str]]:
        """
        Verify integrity of audit log chain.
        
        Args:
            tenant_id: Tenant to verify
            limit: Number of recent entries to verify
            
        Returns:
            Tuple of (is_valid, list of corrupted event_ids)
        """
        logs = cls.objects.filter(tenant_id=tenant_id).order_by('ts')[:limit]
        
        corrupted = []
        prev_hash = "genesis"
        
        for log in logs:
            # Check chain
            if log.before_hash != prev_hash:
                corrupted.append(log.event_id)
            
            # Check self-hash
            expected_hash = log.calculate_hash()
            if log.after_hash != expected_hash:
                corrupted.append(log.event_id)
            
            prev_hash = log.after_hash
        
        is_valid = len(corrupted) == 0
        
        if not is_valid:
            logger.critical(f"Audit log chain corrupted for tenant {tenant_id}: {corrupted}")
        
        return is_valid, corrupted


# ============================================================================
# AUDIT LOGGER
# ============================================================================

class AuditLogger:
    """
    Service for creating audit log entries.
    """
    
    @staticmethod
    def log_event(
        tenant_id: str,
        actor_id: int,
        actor_username: str,
        role: str,
        action: str,
        resource_type: str,
        result: EventResult,
        ip_address: str,
        mfa_level: int = 0,
        resource_id: Optional[str] = None,
        device_id: Optional[str] = None,
        user_agent: Optional[str] = None,
        reason: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> AuditLog:
        """
        Create an audit log entry.
        
        Args:
            tenant_id: Tenant ID
            actor_id: User ID
            actor_username: Username
            role: User role
            action: Action performed
            resource_type: Type of resource
            result: Result of action
            ip_address: IP address
            mfa_level: MFA level
            resource_id: Resource ID
            device_id: Device fingerprint
            user_agent: User agent string
            reason: Reason for result
            metadata: Additional metadata
            
        Returns:
            Created AuditLog entry
        """
        # Generate event ID
        ts = timezone.now()
        event_id = hashlib.sha256(
            f"{tenant_id}{actor_id}{action}{ts.isoformat()}".encode()
        ).hexdigest()[:24]
        
        # Get previous hash (for chain)
        cache_key = f"audit_last_hash:{tenant_id}"
        before_hash = cache.get(cache_key, "genesis")
        
        # Create entry (without after_hash first)
        entry = AuditLog(
            event_id=event_id,
            ts=ts,
            tenant_id=tenant_id,
            actor_id=actor_id,
            actor_username=actor_username,
            role=role,
            mfa_level=mfa_level,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            before_hash=before_hash,
            after_hash="",  # Will calculate
            ip_address=ip_address,
            device_id=device_id,
            user_agent=user_agent,
            result=result.value,
            reason=reason,
            metadata=metadata or {}
        )
        
        # Calculate and set after_hash
        entry.after_hash = entry.calculate_hash()
        
        # Save
        entry.save()
        
        # Update cache with new hash
        cache.set(cache_key, entry.after_hash, timeout=None)
        
        logger.info(
            f"Audit: {action} on {resource_type} by {actor_username} "
            f"({role}) -> {result.value}"
        )
        
        return entry
    
    @staticmethod
    def log_authentication(
        tenant_id: str,
        user_id: int,
        username: str,
        success: bool,
        ip_address: str,
        mfa_used: bool = False,
        reason: Optional[str] = None
    ):
        """Log authentication event."""
        action = EventType.AUTH_LOGIN.value if success else EventType.AUTH_FAILED_LOGIN.value
        result = EventResult.ALLOW if success else EventResult.DENY
        
        if mfa_used:
            action = EventType.AUTH_MFA_SUCCESS.value if success else EventType.AUTH_MFA_FAILURE.value
        
        return AuditLogger.log_event(
            tenant_id=tenant_id,
            actor_id=user_id,
            actor_username=username,
            role='unknown',
            action=action,
            resource_type='auth',
            result=result,
            ip_address=ip_address,
            mfa_level=1 if mfa_used else 0,
            reason=reason
        )
    
    @staticmethod
    def log_data_access(
        tenant_id: str,
        user_id: int,
        username: str,
        role: str,
        data_type: str,
        resource_id: str,
        allowed: bool,
        ip_address: str,
        reason: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """Log data access event."""
        action_map = {
            'grade': EventType.DATA_READ_GRADE.value,
            'prediction': EventType.DATA_READ_PREDICTION.value,
            'pii': EventType.DATA_READ_PII.value,
        }
        
        action = action_map.get(data_type, f'data.read.{data_type}')
        result = EventResult.ALLOW if allowed else EventResult.DENY
        
        return AuditLogger.log_event(
            tenant_id=tenant_id,
            actor_id=user_id,
            actor_username=username,
            role=role,
            action=action,
            resource_type=data_type,
            resource_id=resource_id,
            result=result,
            ip_address=ip_address,
            reason=reason,
            metadata=metadata
        )
    
    @staticmethod
    def log_export(
        tenant_id: str,
        user_id: int,
        username: str,
        role: str,
        scope: str,
        record_count: int,
        ip_address: str,
        mfa_level: int
    ):
        """Log data export event."""
        return AuditLogger.log_event(
            tenant_id=tenant_id,
            actor_id=user_id,
            actor_username=username,
            role=role,
            action=EventType.DATA_EXPORT.value,
            resource_type='export',
            result=EventResult.ALLOW,
            ip_address=ip_address,
            mfa_level=mfa_level,
            metadata={
                'scope': scope,
                'record_count': record_count,
                'export_time': timezone.now().isoformat()
            }
        )
    
    @staticmethod
    def log_permission_denied(
        tenant_id: str,
        user_id: int,
        username: str,
        role: str,
        action: str,
        resource_type: str,
        resource_id: str,
        ip_address: str,
        reason: str
    ):
        """Log permission denied event."""
        return AuditLogger.log_event(
            tenant_id=tenant_id,
            actor_id=user_id,
            actor_username=username,
            role=role,
            action=EventType.AUTHZ_PERMISSION_DENIED.value,
            resource_type=resource_type,
            resource_id=resource_id,
            result=EventResult.DENY,
            ip_address=ip_address,
            reason=reason,
            metadata={'attempted_action': action}
        )


# ============================================================================
# ALERTING RULES
# ============================================================================

class AuditAlerting:
    """
    Real-time alerting based on audit logs.
    """
    
    @staticmethod
    def check_failed_mfa_threshold(tenant_id: str, user_id: int, window_minutes: int = 10) -> bool:
        """
        Check if user has ≥5 failed MFA attempts in window.
        
        Args:
            tenant_id: Tenant ID
            user_id: User ID
            window_minutes: Time window in minutes
            
        Returns:
            True if threshold exceeded
        """
        cutoff = timezone.now() - timedelta(minutes=window_minutes)
        
        failed_count = AuditLog.objects.filter(
            tenant_id=tenant_id,
            actor_id=user_id,
            action=EventType.AUTH_MFA_FAILURE.value,
            ts__gte=cutoff
        ).count()
        
        if failed_count >= 5:
            logger.warning(
                f"ALERT: User {user_id} has {failed_count} failed MFA in {window_minutes}m"
            )
            return True
        
        return False
    
    @staticmethod
    def check_export_outside_hours(tenant_id: str) -> List[Dict]:
        """
        Check for exports outside business hours today.
        
        Returns:
            List of suspicious export events
        """
        today_start = timezone.now().replace(hour=0, minute=0, second=0)
        
        exports = AuditLog.objects.filter(
            tenant_id=tenant_id,
            action=EventType.DATA_EXPORT.value,
            ts__gte=today_start
        )
        
        suspicious = []
        for export in exports:
            hour = export.ts.hour
            weekday = export.ts.weekday()
            
            # Outside 8am-6pm on weekdays
            if weekday > 4 or hour < 8 or hour >= 18:
                suspicious.append({
                    'event_id': export.event_id,
                    'actor': export.actor_username,
                    'time': export.ts.isoformat(),
                    'scope': export.metadata.get('scope'),
                    'records': export.metadata.get('record_count')
                })
                
                logger.warning(
                    f"ALERT: Export outside hours by {export.actor_username} "
                    f"at {export.ts.isoformat()}"
                )
        
        return suspicious
    
    @staticmethod
    def check_high_deny_rate(tenant_id: str, threshold: float = 0.03) -> Dict[str, float]:
        """
        Check if deny rate > threshold for any endpoint today.
        
        Args:
            tenant_id: Tenant ID
            threshold: Deny rate threshold (0.03 = 3%)
            
        Returns:
            Dict mapping action to deny rate
        """
        today_start = timezone.now().replace(hour=0, minute=0, second=0)
        
        logs = AuditLog.objects.filter(
            tenant_id=tenant_id,
            ts__gte=today_start
        )
        
        # Calculate deny rate by action
        action_stats = {}
        for log in logs:
            if log.action not in action_stats:
                action_stats[log.action] = {'total': 0, 'denied': 0}
            
            action_stats[log.action]['total'] += 1
            if log.result == EventResult.DENY.value:
                action_stats[log.action]['denied'] += 1
        
        # Find actions with high deny rate
        high_deny = {}
        for action, stats in action_stats.items():
            if stats['total'] < 10:  # Need minimum sample
                continue
            
            deny_rate = stats['denied'] / stats['total']
            if deny_rate > threshold:
                high_deny[action] = deny_rate
                
                logger.warning(
                    f"ALERT: High deny rate for {action}: "
                    f"{deny_rate:.1%} ({stats['denied']}/{stats['total']})"
                )
        
        return high_deny
    
    @staticmethod
    def check_break_glass_usage(tenant_id: str) -> List[Dict]:
        """
        Check for any break-glass usage (always SEV-1).
        
        Returns:
            List of break-glass events
        """
        break_glass_events = AuditLog.objects.filter(
            tenant_id=tenant_id,
            action=EventType.BREAK_GLASS_INITIATED.value
        ).order_by('-ts')[:10]
        
        events = []
        for event in break_glass_events:
            events.append({
                'event_id': event.event_id,
                'actor': event.actor_username,
                'time': event.ts.isoformat(),
                'reason': event.reason,
                'scope': event.metadata.get('scope')
            })
            
            logger.critical(
                f"SEV-1: Break-glass access by {event.actor_username} "
                f"at {event.ts.isoformat()}"
            )
        
        return events


# ============================================================================
# BI/ANALYTICS VIEW (NO PII)
# ============================================================================

class AuditAnalytics:
    """
    Analytics views for admins (no PII exposure).
    """
    
    @staticmethod
    def get_access_counts(
        tenant_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, int]:
        """
        Get count of access events by type.
        
        Returns:
            Dict mapping action to count
        """
        logs = AuditLog.objects.filter(
            tenant_id=tenant_id,
            ts__gte=start_date,
            ts__lte=end_date
        )
        
        counts = {}
        for log in logs:
            counts[log.action] = counts.get(log.action, 0) + 1
        
        return counts
    
    @staticmethod
    def get_deny_rate_by_role(
        tenant_id: str,
        days: int = 7
    ) -> Dict[str, float]:
        """
        Get deny rate by role (helps identify mis-scoped roles).
        
        Args:
            tenant_id: Tenant ID
            days: Number of days to analyze
            
        Returns:
            Dict mapping role to deny rate
        """
        cutoff = timezone.now() - timedelta(days=days)
        
        logs = AuditLog.objects.filter(
            tenant_id=tenant_id,
            ts__gte=cutoff
        )
        
        role_stats = {}
        for log in logs:
            if log.role not in role_stats:
                role_stats[log.role] = {'total': 0, 'denied': 0}
            
            role_stats[log.role]['total'] += 1
            if log.result == EventResult.DENY.value:
                role_stats[log.role]['denied'] += 1
        
        deny_rates = {}
        for role, stats in role_stats.items():
            if stats['total'] > 0:
                deny_rates[role] = stats['denied'] / stats['total']
        
        return deny_rates
    
    @staticmethod
    def get_user_access_history(
        tenant_id: str,
        resource_id: str,
        days: int = 30
    ) -> List[Dict]:
        """
        Get access history for a resource (for "View access history" link).
        
        Args:
            tenant_id: Tenant ID
            resource_id: Resource ID (e.g., student token)
            days: Number of days to look back
            
        Returns:
            List of access events (anonymized)
        """
        cutoff = timezone.now() - timedelta(days=days)
        
        logs = AuditLog.objects.filter(
            tenant_id=tenant_id,
            resource_id=resource_id,
            ts__gte=cutoff
        ).order_by('-ts')
        
        history = []
        for log in logs:
            history.append({
                'timestamp': log.ts.isoformat(),
                'actor_role': log.role,  # Role, not name (privacy)
                'action': log.action,
                'result': log.result
            })
        
        return history


# ============================================================================
# RETENTION POLICY
# ============================================================================

class AuditRetentionPolicy:
    """
    Manages audit log retention and archival.
    """
    
    DEFAULT_RETENTION_DAYS = 730  # 2 years
    
    @staticmethod
    def archive_old_logs(tenant_id: str, retention_days: int = DEFAULT_RETENTION_DAYS):
        """
        Archive logs older than retention period to cold storage.
        
        Args:
            tenant_id: Tenant ID
            retention_days: Retention period in days
        """
        cutoff = timezone.now() - timedelta(days=retention_days)
        
        old_logs = AuditLog.objects.filter(
            tenant_id=tenant_id,
            ts__lt=cutoff
        )
        
        count = old_logs.count()
        
        if count > 0:
            # Export to cold storage (S3 Glacier, etc.)
            # Implementation would write to archive storage
            
            # For now, just log
            logger.info(
                f"Archiving {count} audit logs older than {retention_days} days "
                f"for tenant {tenant_id}"
            )
            
            # In production, would actually move to archive storage
            # old_logs.delete() - but we don't allow deletes!
            # Instead, mark as archived
        
        return count


# ============================================================================
# AUDIT MIDDLEWARE
# ============================================================================

class AuditMiddleware:
    """
    Django middleware to automatically log all requests.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Process request
        response = self.get_response(request)
        
        # Log if authenticated
        if request.user.is_authenticated:
            # Skip static files and health checks
            if not request.path.startswith('/static/') and request.path != '/health':
                self._log_request(request, response)
        
        return response
    
    def _log_request(self, request, response):
        """Log the request to audit log."""
        user = request.user
        
        # Determine action from path and method
        action = f"{request.method.lower()}.{request.path.strip('/').replace('/', '.')}"
        
        # Determine result from status code
        if 200 <= response.status_code < 300:
            result = EventResult.ALLOW
        elif 400 <= response.status_code < 500:
            result = EventResult.DENY
        else:
            result = EventResult.ERROR
        
        # Get IP
        ip_address = self._get_client_ip(request)
        
        # Log
        try:
            AuditLogger.log_event(
                tenant_id=getattr(user, 'tenant_id', 'unknown'),
                actor_id=user.id,
                actor_username=user.username,
                role=getattr(user, 'role', 'unknown'),
                action=action,
                resource_type='http',
                result=result,
                ip_address=ip_address,
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                metadata={
                    'method': request.method,
                    'path': request.path,
                    'status_code': response.status_code
                }
            )
        except Exception as e:
            logger.error(f"Failed to log audit event: {e}")
    
    def _get_client_ip(self, request):
        """Get client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == '__main__':
    """
    Example audit logging usage.
    """
    
    # Log authentication
    AuditLogger.log_authentication(
        tenant_id='district_1',
        user_id=123,
        username='teacher1',
        success=True,
        ip_address='192.168.1.100',
        mfa_used=True
    )
    
    # Log data access
    AuditLogger.log_data_access(
        tenant_id='district_1',
        user_id=123,
        username='teacher1',
        role='teacher',
        data_type='grade',
        resource_id='STU_abc123',
        allowed=True,
        ip_address='192.168.1.100',
        metadata={'class_id': 'math_101'}
    )
    
    # Log export
    AuditLogger.log_export(
        tenant_id='district_1',
        user_id=456,
        username='admin1',
        role='school_admin',
        scope='school',
        record_count=500,
        ip_address='192.168.1.101',
        mfa_level=2
    )
    
    # Check alerts
    alerting = AuditAlerting()
    
    # Check failed MFA
    if alerting.check_failed_mfa_threshold('district_1', 123):
        print("ALERT: Too many failed MFA attempts")
    
    # Check exports outside hours
    suspicious_exports = alerting.check_export_outside_hours('district_1')
    if suspicious_exports:
        print(f"ALERT: {len(suspicious_exports)} exports outside business hours")
    
    # Verify chain integrity
    is_valid, corrupted = AuditLog.verify_chain('district_1')
    if not is_valid:
        print(f"CRITICAL: Audit log chain compromised! Corrupted: {corrupted}")
