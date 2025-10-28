"""
Celery Tasks for Automatic Data Synchronization
==============================================

Background tasks for:
- Automatic data sync from external systems
- Prediction generation
- Alert notifications
"""

from celery import shared_task
from django.utils import timezone
from django.db import transaction
import logging
import json

from .external_integration_models import (
    ExternalSystemConnection,
    SyncLog,
    StudentDataMapping,
    FetchedData
)
from .django_models import StudentProfile, PredictionHistory, AlertNotification
from .api_adapters import get_adapter
from .prediction_engine import PredictionEngine

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def sync_external_data(self, connection_id: int):
    """
    Sync data from external system.
    
    This task:
    1. Fetches data from external API
    2. Stores raw data
    3. Maps external students to internal
    4. Triggers prediction generation
    
    Args:
        connection_id: ExternalSystemConnection ID
    """
    try:
        connection = ExternalSystemConnection.objects.get(id=connection_id)
    except ExternalSystemConnection.DoesNotExist:
        logger.error(f"Connection {connection_id} not found")
        return
    
    # Create sync log
    sync_log = SyncLog.objects.create(
        connection=connection,
        status='in_progress',
        started_at=timezone.now()
    )
    
    try:
        # Get appropriate adapter
        adapter = get_adapter(connection.system_type, connection)
        
        # Test connection first
        if not adapter.test_connection():
            raise Exception("Connection test failed")
        
        # Get all mapped students
        mappings = StudentDataMapping.objects.filter(connection=connection)
        
        records_processed = 0
        records_failed = 0
        
        for mapping in mappings:
            try:
                # Fetch data for this student
                result = adapter.fetch_student_data(mapping.external_student_id)
                
                if result['success']:
                    # Store raw data
                    FetchedData.objects.create(
                        connection=connection,
                        student=mapping.student,
                        data_type='combined',
                        raw_data=result['data'],
                        fetched_at=timezone.now()
                    )
                    
                    # Trigger prediction generation
                    generate_prediction_from_external_data.delay(
                        mapping.student.id,
                        result['data']
                    )
                    
                    records_processed += 1
                else:
                    logger.error(f"Failed to fetch data for student {mapping.external_student_id}: {result['error']}")
                    records_failed += 1
            
            except Exception as e:
                logger.error(f"Error processing student {mapping.external_student_id}: {e}")
                records_failed += 1
        
        # Update sync log
        sync_log.status = 'completed'
        sync_log.completed_at = timezone.now()
        sync_log.records_processed = records_processed
        sync_log.records_failed = records_failed
        sync_log.save()
        
        # Update connection
        connection.last_sync_at = timezone.now()
        connection.last_sync_status = 'success'
        connection.save()
        
        logger.info(f"Sync completed for {connection.name}: {records_processed} processed, {records_failed} failed")
    
    except Exception as e:
        logger.error(f"Sync failed for connection {connection_id}: {e}")
        
        # Update sync log
        sync_log.status = 'failed'
        sync_log.completed_at = timezone.now()
        sync_log.error_message = str(e)
        sync_log.save()
        
        # Update connection
        connection.last_sync_at = timezone.now()
        connection.last_sync_status = 'failed'
        connection.error_message = str(e)
        connection.save()
        
        # Retry
        raise self.retry(exc=e, countdown=300)  # Retry after 5 minutes


@shared_task
def generate_prediction_from_external_data(student_id: int, external_data: dict):
    """
    Generate prediction using data from external system.
    
    Args:
        student_id: StudentProfile ID
        external_data: Data fetched from external system
    """
    try:
        student = StudentProfile.objects.get(id=student_id)
        
        # Transform external data to feature format
        features = transform_external_data_to_features(external_data)
        
        # Generate prediction
        engine = PredictionEngine()
        prediction = engine.predict_student_performance(features)
        
        # Save prediction
        PredictionHistory.objects.create(
            student=student,
            predicted_grade=prediction['predicted_grade'],
            confidence_score=prediction['confidence'],
            predicted_gpa=prediction.get('predicted_gpa'),
            risk_level=prediction.get('risk_level', 'low'),
            key_factors=prediction.get('feature_importance', {}),
            model_version='v1.0'
        )
        
        # Check if student is at risk
        if prediction.get('risk_level') in ['high', 'critical']:
            create_alert_notification.delay(student_id, prediction)
        
        logger.info(f"Prediction generated for student {student_id}")
    
    except Exception as e:
        logger.error(f"Failed to generate prediction for student {student_id}: {e}")


def transform_external_data_to_features(external_data: dict) -> dict:
    """
    Transform external system data to ML feature format.
    
    Args:
        external_data: Raw data from external system
            {
                'grades': {...},
                'attendance': {...},
                'assignments': {...}
            }
    
    Returns:
        Feature dictionary for ML model
    """
    features = {}
    
    # Process grades
    if 'grades' in external_data:
        grades_data = external_data['grades']
        
        if 'courses' in grades_data:
            all_scores = []
            for course in grades_data['courses']:
                scores = course.get('scores', [])
                all_scores.extend(scores)
            
            if all_scores:
                features['average_grade'] = sum(all_scores) / len(all_scores)
                features['min_grade'] = min(all_scores)
                features['max_grade'] = max(all_scores)
                features['grade_std'] = calculate_std(all_scores)
                features['num_courses'] = len(grades_data['courses'])
                
                # Calculate trend
                if len(all_scores) >= 3:
                    recent_avg = sum(all_scores[-3:]) / 3
                    older_avg = sum(all_scores[:3]) / 3
                    features['grade_trend'] = recent_avg - older_avg
    
    # Process attendance
    if 'attendance' in external_data:
        attendance_data = external_data['attendance']
        
        if 'courses' in attendance_data:
            attendance_rates = [
                course.get('attendance_rate', 100)
                for course in attendance_data['courses']
            ]
            
            if attendance_rates:
                features['attendance_rate'] = sum(attendance_rates) / len(attendance_rates)
                features['absences'] = sum(
                    course.get('absences', 0)
                    for course in attendance_data['courses']
                )
    
    # Process assignments
    if 'assignments' in external_data:
        assignments_data = external_data['assignments']
        
        if 'courses' in assignments_data:
            completion_rates = []
            late_counts = []
            
            for course in assignments_data['courses']:
                completion_rates.append(course.get('completion_rate', 100))
                late_counts.append(course.get('late', 0))
            
            if completion_rates:
                features['assignment_completion_rate'] = sum(completion_rates) / len(completion_rates)
                features['late_assignments'] = sum(late_counts)
                features['on_time_rate'] = 100 - (sum(late_counts) / len(late_counts) if late_counts else 0)
    
    # Add default values for missing features
    default_features = {
        'average_grade': 75.0,
        'attendance_rate': 95.0,
        'assignment_completion_rate': 90.0,
        'study_hours_per_week': 10.0,
        'previous_gpa': 3.0
    }
    
    for key, default_value in default_features.items():
        if key not in features:
            features[key] = default_value
    
    return features


def calculate_std(values: list) -> float:
    """Calculate standard deviation"""
    if not values:
        return 0
    
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return variance ** 0.5


@shared_task
def create_alert_notification(student_id: int, prediction: dict):
    """
    Create alert notification for at-risk student.
    
    Args:
        student_id: StudentProfile ID
        prediction: Prediction data
    """
    try:
        student = StudentProfile.objects.get(id=student_id)
        
        # Determine alert type
        risk_level = prediction.get('risk_level', 'low')
        if risk_level == 'critical':
            alert_type = 'critical_intervention'
        elif risk_level == 'high':
            alert_type = 'performance_warning'
        else:
            alert_type = 'minor_concern'
        
        # Create alert
        AlertNotification.objects.create(
            student=student,
            alert_type=alert_type,
            severity=risk_level,
            message=f"Student is at {risk_level} risk. Predicted grade: {prediction.get('predicted_grade', 'N/A')}",
            details={
                'predicted_grade': prediction.get('predicted_grade'),
                'confidence': prediction.get('confidence'),
                'key_factors': prediction.get('feature_importance', {})
            },
            is_read=False,
            created_at=timezone.now()
        )
        
        logger.info(f"Alert created for student {student_id}")
    
    except Exception as e:
        logger.error(f"Failed to create alert for student {student_id}: {e}")


@shared_task
def scheduled_sync_all_connections():
    """
    Scheduled task to sync all active connections.
    
    Run this task periodically (e.g., every hour) using Celery Beat.
    """
    connections = ExternalSystemConnection.objects.filter(is_active=True)
    
    for connection in connections:
        # Check if sync is due
        if connection.should_sync_now():
            sync_external_data.delay(connection.id)
    
    logger.info(f"Scheduled sync triggered for {connections.count()} connections")


@shared_task
def cleanup_old_fetched_data():
    """
    Clean up fetched data older than retention period (90 days).
    
    Run this task daily using Celery Beat.
    """
    from datetime import timedelta
    
    cutoff_date = timezone.now() - timedelta(days=90)
    deleted_count = FetchedData.objects.filter(fetched_at__lt=cutoff_date).delete()[0]
    
    logger.info(f"Cleaned up {deleted_count} old fetched data records")
    
    return deleted_count


@shared_task
def generate_predictions_for_all_students():
    """
    Generate predictions for all students with recent data.
    
    Run this task daily using Celery Beat.
    """
    from datetime import timedelta
    
    # Get students with recent data (last 7 days)
    recent_cutoff = timezone.now() - timedelta(days=7)
    recent_data = FetchedData.objects.filter(
        fetched_at__gte=recent_cutoff
    ).values_list('student_id', flat=True).distinct()
    
    for student_id in recent_data:
        # Get latest data for this student
        latest_data = FetchedData.objects.filter(
            student_id=student_id
        ).order_by('-fetched_at').first()
        
        if latest_data:
            generate_prediction_from_external_data.delay(
                student_id,
                latest_data.raw_data
            )
    
    logger.info(f"Triggered prediction generation for {len(recent_data)} students")


# ============================================================================
# CELERY BEAT SCHEDULE (Add to settings.py)
# ============================================================================

"""
CELERY_BEAT_SCHEDULE = {
    'sync-all-connections-hourly': {
        'task': 'tasks.scheduled_sync_all_connections',
        'schedule': crontab(minute=0),  # Every hour
    },
    'cleanup-old-data-daily': {
        'task': 'tasks.cleanup_old_fetched_data',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
    'generate-predictions-daily': {
        'task': 'tasks.generate_predictions_for_all_students',
        'schedule': crontab(hour=3, minute=0),  # 3 AM daily
    },
}
"""
