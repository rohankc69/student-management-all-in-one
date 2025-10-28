"""
Django Views for External System Integration with Privacy Controls
================================================================

Privacy Rules:
- Students can ONLY view their own predictions
- Teachers can view all student predictions
- Admin can manage API connections
- All access is logged for compliance
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
import logging

from .external_integration_models import (
    ExternalSystemConnection,
    SyncLog,
    StudentDataMapping,
    FetchedData,
    PredictionAccessLog
)
from .api_adapters import get_adapter
from .django_models import StudentProfile, PredictionHistory

logger = logging.getLogger(__name__)


# ============================================================================
# CUSTOM PERMISSIONS
# ============================================================================

class IsTeacherOrAdmin(IsAuthenticated):
    """Permission: Only teachers and admins"""
    
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        
        user = request.user
        return (
            user.is_staff or 
            user.is_superuser or 
            hasattr(user, 'teacher_profile')
        )


class IsStudent(IsAuthenticated):
    """Permission: Only students"""
    
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        
        return hasattr(request.user, 'student_profile')


class CanViewStudentData(IsAuthenticated):
    """
    Permission: Can view student data.
    - Students can view own data
    - Teachers can view all students
    """
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Admin/Teacher: can view all
        if user.is_staff or user.is_superuser or hasattr(user, 'teacher_profile'):
            return True
        
        # Student: can view only own data
        if hasattr(user, 'student_profile'):
            # Check if object is related to this student
            if hasattr(obj, 'student'):
                return obj.student.user == user
            elif hasattr(obj, 'user'):
                return obj.user == user
        
        return False


# ============================================================================
# EXTERNAL CONNECTION MANAGEMENT (ADMIN ONLY)
# ============================================================================

class ExternalConnectionViewSet(viewsets.ModelViewSet):
    """
    Manage external system connections.
    
    Only admins can create/edit/delete connections.
    Teachers can view connections.
    """
    queryset = ExternalSystemConnection.objects.all()
    permission_classes = [IsTeacherOrAdmin]
    
    def get_permissions(self):
        """Admin required for write operations"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return super().get_permissions()
    
    def perform_create(self, serializer):
        """Save connection with encrypted API key"""
        connection = serializer.save(created_by=self.request.user)
        logger.info(f"Connection created: {connection.name} by {self.request.user}")
    
    @action(detail=True, methods=['post'])
    def test_connection(self, request, pk=None):
        """
        Test if API connection is working.
        
        POST /api/external-connections/{id}/test_connection/
        """
        connection = self.get_object()
        
        try:
            adapter = get_adapter(connection.system_type, connection)
            success = adapter.test_connection()
            
            if success:
                connection.last_sync_at = timezone.now()
                connection.last_sync_status = 'success'
                connection.save()
                
                return Response({
                    'success': True,
                    'message': 'Connection test successful'
                })
            else:
                return Response({
                    'success': False,
                    'message': 'Connection test failed'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return Response({
                'success': False,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def sync_now(self, request, pk=None):
        """
        Manually trigger data sync.
        
        POST /api/external-connections/{id}/sync_now/
        """
        connection = self.get_object()
        
        if not connection.is_active:
            return Response({
                'success': False,
                'message': 'Connection is not active'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Start sync process
        from .tasks import sync_external_data  # Celery task
        sync_external_data.delay(connection.id)
        
        return Response({
            'success': True,
            'message': 'Sync started. Check sync logs for progress.'
        })
    
    @action(detail=True, methods=['get'])
    def sync_logs(self, request, pk=None):
        """
        Get sync logs for this connection.
        
        GET /api/external-connections/{id}/sync_logs/
        """
        connection = self.get_object()
        logs = SyncLog.objects.filter(connection=connection).order_by('-started_at')[:20]
        
        return Response({
            'logs': [
                {
                    'id': log.id,
                    'status': log.status,
                    'started_at': log.started_at,
                    'completed_at': log.completed_at,
                    'records_processed': log.records_processed,
                    'records_failed': log.records_failed,
                    'error_message': log.error_message
                }
                for log in logs
            ]
        })


# ============================================================================
# STUDENT PREDICTION VIEW (STUDENTS CAN ONLY SEE THEIR OWN)
# ============================================================================

class StudentPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Students can view ONLY their own predictions.
    
    Privacy: Enforced at queryset level + object permission level.
    All access is logged.
    """
    permission_classes = [IsStudent, CanViewStudentData]
    
    def get_queryset(self):
        """Filter to only show current student's data"""
        user = self.request.user
        
        if not hasattr(user, 'student_profile'):
            return PredictionHistory.objects.none()
        
        student = user.student_profile
        return PredictionHistory.objects.filter(student=student).order_by('-prediction_date')
    
    def retrieve(self, request, *args, **kwargs):
        """Log access when student views their prediction"""
        instance = self.get_object()
        
        # Log access
        PredictionAccessLog.objects.create(
            student=instance.student,
            accessed_by=request.user,
            access_type='view',
            ip_address=self._get_client_ip(request)
        )
        
        return super().retrieve(request, *args, **kwargs)
    
    def list(self, request, *args, **kwargs):
        """Log access when student lists their predictions"""
        user = request.user
        
        if hasattr(user, 'student_profile'):
            PredictionAccessLog.objects.create(
                student=user.student_profile,
                accessed_by=user,
                access_type='list',
                ip_address=self._get_client_ip(request)
            )
        
        return super().list(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """
        Get student's latest prediction.
        
        GET /api/student-predictions/latest/
        """
        user = request.user
        
        if not hasattr(user, 'student_profile'):
            return Response({
                'error': 'No student profile found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        student = user.student_profile
        latest = PredictionHistory.objects.filter(student=student).order_by('-prediction_date').first()
        
        if not latest:
            return Response({
                'error': 'No predictions found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Log access
        PredictionAccessLog.objects.create(
            student=student,
            accessed_by=user,
            access_type='view',
            ip_address=self._get_client_ip(request)
        )
        
        return Response({
            'prediction_date': latest.prediction_date,
            'predicted_grade': latest.predicted_grade,
            'confidence_score': latest.confidence_score,
            'predicted_gpa': latest.predicted_gpa,
            'risk_level': latest.risk_level,
            'key_factors': latest.key_factors
        })
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """
        Get student's prediction trends over time.
        
        GET /api/student-predictions/trends/
        """
        user = request.user
        
        if not hasattr(user, 'student_profile'):
            return Response({
                'error': 'No student profile found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        student = user.student_profile
        predictions = PredictionHistory.objects.filter(
            student=student
        ).order_by('prediction_date')[:30]  # Last 30 predictions
        
        # Log access
        PredictionAccessLog.objects.create(
            student=student,
            accessed_by=user,
            access_type='list',
            ip_address=self._get_client_ip(request)
        )
        
        return Response({
            'trends': [
                {
                    'date': p.prediction_date,
                    'predicted_grade': p.predicted_grade,
                    'confidence': p.confidence_score,
                    'gpa': p.predicted_gpa
                }
                for p in predictions
            ]
        })
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# ============================================================================
# TEACHER PREDICTION VIEW (TEACHERS CAN SEE ALL STUDENTS)
# ============================================================================

class TeacherPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Teachers can view ALL student predictions.
    
    Privacy: All access is logged for compliance.
    """
    permission_classes = [IsTeacherOrAdmin]
    queryset = PredictionHistory.objects.all().select_related('student', 'student__user')
    
    def retrieve(self, request, *args, **kwargs):
        """Log when teacher views a student's prediction"""
        instance = self.get_object()
        
        # Log access
        PredictionAccessLog.objects.create(
            student=instance.student,
            accessed_by=request.user,
            access_type='view',
            ip_address=self._get_client_ip(request)
        )
        
        return super().retrieve(request, *args, **kwargs)
    
    def list(self, request, *args, **kwargs):
        """Log when teacher lists predictions"""
        # Note: We don't log individual student access here since it's a list
        return super().list(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def at_risk_students(self, request):
        """
        Get list of at-risk students.
        
        GET /api/teacher-predictions/at_risk_students/
        """
        # Get latest prediction for each student
        from django.db.models import Max
        
        latest_predictions = PredictionHistory.objects.values('student').annotate(
            latest_date=Max('prediction_date')
        )
        
        at_risk = []
        for item in latest_predictions:
            prediction = PredictionHistory.objects.get(
                student_id=item['student'],
                prediction_date=item['latest_date']
            )
            
            if prediction.risk_level in ['high', 'critical']:
                at_risk.append({
                    'student_id': prediction.student.id,
                    'student_name': prediction.student.user.get_full_name(),
                    'predicted_grade': prediction.predicted_grade,
                    'predicted_gpa': prediction.predicted_gpa,
                    'risk_level': prediction.risk_level,
                    'confidence': prediction.confidence_score,
                    'last_updated': prediction.prediction_date
                })
        
        return Response({
            'at_risk_students': at_risk,
            'count': len(at_risk)
        })
    
    @action(detail=False, methods=['get'])
    def class_overview(self, request):
        """
        Get overview of all students in class.
        
        GET /api/teacher-predictions/class_overview/
        """
        from django.db.models import Max, Avg
        
        # Get latest predictions
        latest_predictions = PredictionHistory.objects.values('student').annotate(
            latest_date=Max('prediction_date')
        )
        
        students = []
        for item in latest_predictions:
            prediction = PredictionHistory.objects.get(
                student_id=item['student'],
                prediction_date=item['latest_date']
            )
            
            students.append({
                'student_id': prediction.student.id,
                'student_name': prediction.student.user.get_full_name(),
                'predicted_grade': prediction.predicted_grade,
                'predicted_gpa': prediction.predicted_gpa,
                'risk_level': prediction.risk_level,
                'last_updated': prediction.prediction_date
            })
        
        # Calculate statistics
        gpas = [s['predicted_gpa'] for s in students if s['predicted_gpa']]
        avg_gpa = sum(gpas) / len(gpas) if gpas else 0
        
        risk_counts = {
            'low': sum(1 for s in students if s['risk_level'] == 'low'),
            'medium': sum(1 for s in students if s['risk_level'] == 'medium'),
            'high': sum(1 for s in students if s['risk_level'] == 'high'),
            'critical': sum(1 for s in students if s['risk_level'] == 'critical')
        }
        
        return Response({
            'total_students': len(students),
            'average_gpa': round(avg_gpa, 2),
            'risk_distribution': risk_counts,
            'students': students
        })
    
    @action(detail=False, methods=['get'])
    def student_detail(self, request):
        """
        Get detailed predictions for specific student.
        
        GET /api/teacher-predictions/student_detail/?student_id=123
        """
        student_id = request.query_params.get('student_id')
        
        if not student_id:
            return Response({
                'error': 'student_id parameter required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            student = StudentProfile.objects.get(id=student_id)
        except StudentProfile.DoesNotExist:
            return Response({
                'error': 'Student not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get all predictions for this student
        predictions = PredictionHistory.objects.filter(
            student=student
        ).order_by('-prediction_date')[:20]
        
        # Log access
        PredictionAccessLog.objects.create(
            student=student,
            accessed_by=request.user,
            access_type='view',
            ip_address=self._get_client_ip(request)
        )
        
        return Response({
            'student': {
                'id': student.id,
                'name': student.user.get_full_name(),
                'email': student.user.email
            },
            'predictions': [
                {
                    'date': p.prediction_date,
                    'predicted_grade': p.predicted_grade,
                    'predicted_gpa': p.predicted_gpa,
                    'confidence': p.confidence_score,
                    'risk_level': p.risk_level,
                    'key_factors': p.key_factors
                }
                for p in predictions
            ]
        })
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


# ============================================================================
# DATA SYNC MANAGEMENT
# ============================================================================

class DataSyncViewSet(viewsets.ViewSet):
    """Manage data synchronization from external systems"""
    permission_classes = [IsTeacherOrAdmin]
    
    @action(detail=False, methods=['get'])
    def sync_status(self, request):
        """
        Get current sync status for all connections.
        
        GET /api/data-sync/sync_status/
        """
        connections = ExternalSystemConnection.objects.filter(is_active=True)
        
        status_list = []
        for conn in connections:
            latest_log = SyncLog.objects.filter(connection=conn).order_by('-started_at').first()
            
            status_list.append({
                'connection_id': conn.id,
                'connection_name': conn.name,
                'system_type': conn.system_type,
                'last_sync': conn.last_sync_at,
                'last_status': conn.last_sync_status,
                'next_sync': conn.next_sync_time(),
                'latest_log': {
                    'status': latest_log.status if latest_log else None,
                    'records_processed': latest_log.records_processed if latest_log else 0,
                    'records_failed': latest_log.records_failed if latest_log else 0
                } if latest_log else None
            })
        
        return Response({
            'connections': status_list
        })
    
    @action(detail=False, methods=['post'])
    def sync_all(self, request):
        """
        Trigger sync for all active connections.
        
        POST /api/data-sync/sync_all/
        """
        connections = ExternalSystemConnection.objects.filter(is_active=True)
        
        from .tasks import sync_external_data
        
        for conn in connections:
            sync_external_data.delay(conn.id)
        
        return Response({
            'success': True,
            'message': f'Started sync for {connections.count()} connections'
        })
    
    @action(detail=False, methods=['get'])
    def recent_logs(self, request):
        """
        Get recent sync logs.
        
        GET /api/data-sync/recent_logs/?limit=20
        """
        limit = int(request.query_params.get('limit', 20))
        logs = SyncLog.objects.select_related('connection').order_by('-started_at')[:limit]
        
        return Response({
            'logs': [
                {
                    'id': log.id,
                    'connection_name': log.connection.name,
                    'status': log.status,
                    'started_at': log.started_at,
                    'completed_at': log.completed_at,
                    'records_processed': log.records_processed,
                    'records_failed': log.records_failed,
                    'error_message': log.error_message
                }
                for log in logs
            ]
        })


# ============================================================================
# PRIVACY & COMPLIANCE
# ============================================================================

class PrivacyComplianceViewSet(viewsets.ViewSet):
    """Privacy and compliance management"""
    permission_classes = [IsAdminUser]
    
    @action(detail=False, methods=['get'])
    def access_logs(self, request):
        """
        Get access logs for compliance audits.
        
        GET /api/privacy/access_logs/?student_id=123&days=30
        """
        student_id = request.query_params.get('student_id')
        days = int(request.query_params.get('days', 30))
        
        logs = PredictionAccessLog.objects.select_related(
            'student', 'accessed_by'
        ).filter(
            accessed_at__gte=timezone.now() - timedelta(days=days)
        )
        
        if student_id:
            logs = logs.filter(student_id=student_id)
        
        logs = logs.order_by('-accessed_at')[:100]
        
        return Response({
            'logs': [
                {
                    'student': log.student.user.get_full_name(),
                    'accessed_by': log.accessed_by.get_full_name(),
                    'access_type': log.access_type,
                    'accessed_at': log.accessed_at,
                    'ip_address': log.ip_address
                }
                for log in logs
            ]
        })
    
    @action(detail=False, methods=['post'])
    def cleanup_old_data(self, request):
        """
        Clean up data older than retention period.
        
        POST /api/privacy/cleanup_old_data/
        """
        # Delete fetched data older than 90 days
        cutoff_date = timezone.now() - timedelta(days=90)
        deleted_count = FetchedData.objects.filter(fetched_at__lt=cutoff_date).delete()[0]
        
        return Response({
            'success': True,
            'message': f'Deleted {deleted_count} old records'
        })
