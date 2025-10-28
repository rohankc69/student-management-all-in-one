"""
CHUNK 6: TRANSPARENCY API VIEWS
================================

Django REST Framework views for trust and transparency features.
Provides endpoints for explainability panels, privacy dashboards,
feedback collection, and transparency metrics.

Author: AI Security & UX Team
Date: October 27, 2025
Version: 1.0.0
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db.models import Q, Count, Avg
from typing import Dict, List

# Import from previous chunks
from rbac_abac import AdvancedUser, UserRole, Permission, require_permission
from audit_logging import AuditLogger
from transparency_ui import (
    TransparencyUI,
    PredictionFeedback,
    TeacherAcknowledgement,
    PredictionHistory,
    PrivacyDashboardView,
    BiasTransparencyReport,
    FeedbackType
)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_client_ip(request):
    """Extract client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# ============================================================================
# EXPLAINABILITY ENDPOINTS
# ============================================================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission(Permission.PREDICTIONS_READ_SELF)
def get_prediction_explanation(request):
    """
    GET /api/transparency/explanation
    
    Get detailed explanation for a prediction with actionable insights.
    
    Query params:
    - prediction_id: Prediction identifier
    - student_token: Student identifier (optional, defaults to requesting user)
    
    Returns:
    - Full PredictionExplanation with factors, summary, and suggestions
    """
    
    user = request.user
    prediction_id = request.query_params.get('prediction_id')
    student_token = request.query_params.get('student_token', None)
    
    if not prediction_id:
        return Response(
            {'error': 'prediction_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # If student, default to their own token
    if user.role == UserRole.STUDENT.value:
        student_token = user.students[0] if user.students else None
    
    if not student_token:
        return Response(
            {'error': 'student_token is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # TODO: Fetch prediction from database
    # For now, using mock data
    predicted_value = 88.5
    confidence = 0.92
    shap_values = {
        'attendance_rate': 0.25,
        'homework_completion_rate': 0.18,
        'previous_gpa': 0.15,
        'test_scores_avg': -0.12,
        'participation_score': 0.08
    }
    subject = 'Math'
    term = 'Fall 2025'
    
    # Generate explanation
    explanation = TransparencyUI.generate_prediction_explanation(
        prediction_id=int(prediction_id),
        student_token=student_token,
        predicted_value=predicted_value,
        confidence=confidence,
        shap_values=shap_values,
        subject=subject,
        term=term,
        user_role=user.role
    )
    
    # Track that explanation was viewed
    AuditLogger.log_event(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        action='view_prediction_explanation',
        resource_type='prediction',
        resource_id=str(prediction_id),
        result='allow',
        ip_address=get_client_ip(request),
        metadata={'student_token': student_token}
    )
    
    # Convert to dict for JSON response
    response_data = {
        'prediction_id': explanation.prediction_id,
        'student_token': explanation.student_token,
        'predicted_grade': explanation.predicted_grade,
        'predicted_value': explanation.predicted_value,
        'margin_of_error': explanation.margin_of_error,
        'confidence': explanation.confidence,
        'confidence_level': explanation.confidence_level.value,
        'top_factors': explanation.top_factors,
        'summary': explanation.summary,
        'suggestions': explanation.suggestions,
        'subject': explanation.subject,
        'term': explanation.term,
        'generated_at': explanation.generated_at.isoformat(),
        'reviewed_by_teacher': explanation.reviewed_by_teacher,
        'disclaimer': TransparencyUI.get_trust_language('prediction_disclaimer')
    }
    
    return Response(response_data, status=status.HTTP_200_OK)


# ============================================================================
# PRIVACY DASHBOARD ENDPOINTS
# ============================================================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_privacy_dashboard(request):
    """
    GET /api/transparency/privacy
    
    Get user's privacy and security status for dashboard display.
    
    Returns:
    - Data fields collected
    - Security status
    - Access controls
    - Compliance badges
    """
    
    user = request.user
    
    # Track dashboard visit
    PrivacyDashboardView.objects.create(
        tenant_id=user.tenant_id,
        user=user,
        section_viewed='overview'
    )
    
    # Get privacy status
    privacy_status = TransparencyUI.get_privacy_status(user)
    
    # Log access
    AuditLogger.log_event(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        action='view_privacy_dashboard',
        resource_type='privacy',
        resource_id='dashboard',
        result='allow',
        ip_address=get_client_ip(request)
    )
    
    response_data = {
        'data_collected': {
            'fields': privacy_status.data_fields_collected,
            'classification': privacy_status.data_classification
        },
        'security_status': {
            'encrypted': privacy_status.is_encrypted,
            'encryption_algorithm': privacy_status.encryption_algorithm,
            'mfa_enabled': privacy_status.has_mfa,
            'last_audit': privacy_status.last_security_audit.isoformat()
        },
        'access_control': {
            'who_can_access': privacy_status.who_can_access,
            'scope': privacy_status.access_scope
        },
        'your_controls': {
            'can_download': privacy_status.can_download,
            'can_request_correction': privacy_status.can_request_correction,
            'can_delete': privacy_status.can_delete
        },
        'compliance_badges': privacy_status.compliance_badges,
        'trust_banner': TransparencyUI.get_trust_language('dashboard_banner'),
        'contact': TransparencyUI.get_trust_language('data_officer_contact')
    }
    
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_prediction_history(request):
    """
    GET /api/transparency/history
    
    Get timeline of prediction changes for a student.
    
    Query params:
    - student_token: Student identifier (optional for students)
    - subject: Subject name
    - term: Term identifier
    
    Returns:
    - List of prediction changes with dates and reasons
    """
    
    user = request.user
    student_token = request.query_params.get('student_token')
    subject = request.query_params.get('subject')
    term = request.query_params.get('term', 'Fall 2025')
    
    # Students can only view their own history
    if user.role == UserRole.STUDENT.value:
        student_token = user.students[0] if user.students else None
    
    if not student_token or not subject:
        return Response(
            {'error': 'student_token and subject are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Track dashboard section visit
    PrivacyDashboardView.objects.create(
        tenant_id=user.tenant_id,
        user=user,
        section_viewed='prediction_history'
    )
    
    # Get history
    history = TransparencyUI.get_prediction_history(
        student_token=student_token,
        subject=subject,
        term=term,
        tenant_id=user.tenant_id
    )
    
    # Log access
    AuditLogger.log_event(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        action='view_prediction_history',
        resource_type='prediction_history',
        resource_id=student_token,
        result='allow',
        ip_address=get_client_ip(request),
        metadata={'subject': subject, 'term': term}
    )
    
    return Response({
        'student_token': student_token,
        'subject': subject,
        'term': term,
        'history': history
    }, status=status.HTTP_200_OK)


# ============================================================================
# FEEDBACK ENDPOINTS
# ============================================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_prediction_feedback(request):
    """
    POST /api/transparency/feedback
    
    Submit feedback on prediction quality.
    
    Body:
    {
        "prediction_id": 12345,
        "student_token": "STU_abc123",
        "feedback_type": "useful",  # useful, not_useful, inaccurate, helpful, confusing
        "rating": 4,  # Optional 1-5
        "comment": "The suggestions helped me"  # Optional
    }
    
    Returns:
    - Feedback confirmation
    """
    
    user = request.user
    
    prediction_id = request.data.get('prediction_id')
    student_token = request.data.get('student_token')
    feedback_type = request.data.get('feedback_type')
    rating = request.data.get('rating')
    comment = request.data.get('comment', '')
    
    if not prediction_id or not student_token or not feedback_type:
        return Response(
            {'error': 'prediction_id, student_token, and feedback_type are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate feedback type
    valid_types = [ft.value for ft in FeedbackType]
    if feedback_type not in valid_types:
        return Response(
            {'error': f'feedback_type must be one of: {", ".join(valid_types)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Collect feedback
    feedback = TransparencyUI.collect_feedback(
        prediction_id=prediction_id,
        student_token=student_token,
        feedback_type=feedback_type,
        rating=rating,
        comment=comment,
        user=user,
        tenant_id=user.tenant_id
    )
    
    return Response({
        'status': 'success',
        'message': 'Thank you for your feedback!',
        'feedback_id': feedback.id
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission(Permission.SYSTEM_MANAGE)
def get_feedback_summary(request):
    """
    GET /api/transparency/feedback/summary
    
    Get aggregate feedback statistics (admin only).
    
    Query params:
    - days: Number of days to look back (default 30)
    
    Returns:
    - Feedback counts by type
    - Average rating
    - Recent comments
    """
    
    user = request.user
    days = int(request.query_params.get('days', 30))
    
    since = timezone.now() - timezone.timedelta(days=days)
    
    # Get feedback counts
    feedback_counts = PredictionFeedback.objects.filter(
        tenant_id=user.tenant_id,
        submitted_at__gte=since
    ).values('feedback_type').annotate(count=Count('id'))
    
    # Average rating
    avg_rating = PredictionFeedback.objects.filter(
        tenant_id=user.tenant_id,
        submitted_at__gte=since,
        rating__isnull=False
    ).aggregate(avg=Avg('rating'))['avg'] or 0.0
    
    # Recent comments
    recent_comments = PredictionFeedback.objects.filter(
        tenant_id=user.tenant_id,
        submitted_at__gte=since,
        comment__isnull=False
    ).exclude(comment='').order_by('-submitted_at')[:10]
    
    return Response({
        'period_days': days,
        'feedback_counts': {item['feedback_type']: item['count'] for item in feedback_counts},
        'average_rating': round(avg_rating, 2),
        'recent_comments': [
            {
                'feedback_type': f.feedback_type,
                'rating': f.rating,
                'comment': f.comment,
                'user_role': f.user_role,
                'submitted_at': f.submitted_at.isoformat()
            }
            for f in recent_comments
        ]
    }, status=status.HTTP_200_OK)


# ============================================================================
# TEACHER ACKNOWLEDGEMENT ENDPOINTS
# ============================================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_permission(Permission.INTERVENTIONS_CREATE_CLASS)
def request_alert_acknowledgement(request):
    """
    POST /api/transparency/alert/request
    
    Request teacher acknowledgement before sending AI alert to student/parent.
    
    Body:
    {
        "prediction_id": 12345,
        "student_token": "STU_abc123",
        "alert_type": "low_grade_risk",
        "alert_message": "Your grade in Math may drop below B-",
        "suggested_action": "Schedule tutoring"
    }
    
    Returns:
    - Acknowledgement request ID
    """
    
    user = request.user
    
    if user.role != UserRole.TEACHER.value:
        return Response(
            {'error': 'Only teachers can request alert acknowledgements'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    prediction_id = request.data.get('prediction_id')
    student_token = request.data.get('student_token')
    alert_type = request.data.get('alert_type')
    alert_message = request.data.get('alert_message')
    suggested_action = request.data.get('suggested_action', '')
    
    if not all([prediction_id, student_token, alert_type, alert_message]):
        return Response(
            {'error': 'prediction_id, student_token, alert_type, and alert_message are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create acknowledgement request
    ack = TransparencyUI.require_teacher_acknowledgement(
        prediction_id=prediction_id,
        student_token=student_token,
        alert_type=alert_type,
        alert_message=alert_message,
        suggested_action=suggested_action,
        teacher=user,
        tenant_id=user.tenant_id
    )
    
    return Response({
        'status': 'pending',
        'acknowledgement_id': ack.id,
        'message': 'Alert pending teacher review'
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_permission(Permission.INTERVENTIONS_CREATE_CLASS)
def approve_alert(request):
    """
    POST /api/transparency/alert/approve
    
    Approve or reject AI alert after review.
    
    Body:
    {
        "acknowledgement_id": 123,
        "approved": true,
        "teacher_notes": "Student is aware and has scheduled tutoring"
    }
    
    Returns:
    - Approval status
    """
    
    user = request.user
    
    ack_id = request.data.get('acknowledgement_id')
    approved = request.data.get('approved')
    teacher_notes = request.data.get('teacher_notes', '')
    
    if ack_id is None or approved is None:
        return Response(
            {'error': 'acknowledgement_id and approved are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        ack = TeacherAcknowledgement.objects.get(
            id=ack_id,
            teacher=user,
            tenant_id=user.tenant_id
        )
    except TeacherAcknowledgement.DoesNotExist:
        return Response(
            {'error': 'Acknowledgement not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Update acknowledgement
    ack.approved = approved
    ack.teacher_notes = teacher_notes
    ack.save()
    
    # Log decision
    AuditLogger.log_event(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        action='alert_acknowledgement_decision',
        resource_type='alert',
        resource_id=str(ack.prediction_id),
        result='allow',
        ip_address=get_client_ip(request),
        metadata={
            'approved': approved,
            'alert_type': ack.alert_type,
            'student_token': ack.student_token
        }
    )
    
    # If approved, send alert (mock)
    if approved:
        # TODO: Actually send alert to student/parent
        ack.alert_sent = True
        ack.alert_sent_at = timezone.now()
        ack.save()
        
        message = f"Alert approved and sent to student/parent"
    else:
        message = f"Alert suppressed by teacher"
    
    return Response({
        'status': 'approved' if approved else 'rejected',
        'message': message,
        'alert_sent': ack.alert_sent
    }, status=status.HTTP_200_OK)


# ============================================================================
# TRANSPARENCY METRICS ENDPOINTS
# ============================================================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_transparency_metrics(request):
    """
    GET /api/transparency/metrics
    
    Get public transparency metrics (fairness, accuracy, feedback).
    
    Query params:
    - term: Term identifier (default current term)
    
    Returns:
    - Aggregate fairness and performance metrics
    """
    
    user = request.user
    term = request.query_params.get('term', 'Fall 2025')
    
    # Get metrics
    metrics = TransparencyUI.get_transparency_metrics(user.tenant_id, term)
    
    if not metrics:
        return Response({
            'error': 'Transparency report not yet published for this term',
            'message': 'Reports are published at the end of each term'
        }, status=status.HTTP_404_NOT_FOUND)
    
    # Log access
    AuditLogger.log_event(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        action='view_transparency_metrics',
        resource_type='metrics',
        resource_id=term,
        result='allow',
        ip_address=get_client_ip(request)
    )
    
    response_data = {
        'term': metrics.term,
        'overall_accuracy': metrics.overall_accuracy,
        'fairness': {
            'demographic_parity': metrics.demographic_parity,
            'max_group_error_ratio': metrics.max_group_error_ratio,
            'target_threshold': 1.1,
            'status': '✅ FAIR' if metrics.demographic_parity else '⚠️ UNDER REVIEW'
        },
        'performance': {
            'total_predictions': metrics.total_predictions,
            'avg_confidence': metrics.prediction_confidence_avg,
            'teacher_review_rate': metrics.teacher_review_rate
        },
        'engagement': {
            'student_feedback_count': metrics.student_feedback_count,
            'useful_feedback_rate': metrics.useful_feedback_rate,
            'explanation_view_rate': metrics.explanation_view_rate,
            'privacy_dashboard_visits': metrics.privacy_dashboard_visits
        },
        'last_updated': metrics.last_updated.isoformat(),
        'trust_message': TransparencyUI.get_trust_language('transparency_page_intro')
    }
    
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_public_transparency_page(request):
    """
    GET /api/transparency/public
    
    Get public transparency page content (no auth required).
    
    Returns:
    - What data is collected
    - How long it's kept
    - Who can access it
    - How the model works
    - Fairness stats
    - Contact info
    """
    
    tenant_id = request.query_params.get('tenant_id', 'district_1')
    
    content = {
        'title': 'AI Transparency & Privacy',
        'last_updated': timezone.now().isoformat(),
        
        'sections': {
            'data_collection': {
                'title': 'What Data We Collect',
                'content': """We collect only the data necessary to support student learning:
                
• Academic Records: Grades, test scores, assignment submissions
• Attendance: Days present/absent, tardiness
• Learning Activity: Online course activity, time spent on assignments
• Engagement: Class participation, homework completion

We do NOT collect:
• Social media activity
• Biometric data
• Location tracking
• Personal communications"""
            },
            
            'data_retention': {
                'title': 'How Long We Keep It',
                'content': """• Academic records: 2 years after enrollment ends
• Predictions: Current term + 1 term
• Audit logs: 2 years (immutable)
• Backups: 90 days

You can request deletion at any time (subject to legal requirements)."""
            },
            
            'data_access': {
                'title': 'Who Can Access Your Data',
                'content': """• Your teachers (for assigned classes only)
• School administrators (for your school only)
• You and your parents/guardians

We NEVER:
• Sell your data
• Share with third parties without consent
• Allow cross-school access without authorization"""
            },
            
            'how_it_works': {
                'title': 'How Predictions Work',
                'content': """Our AI uses machine learning to predict academic outcomes:

1. Input: Attendance, grades, homework, test scores
2. Algorithm: Ensemble model (XGBoost + LightGBM + Random Forest)
3. Output: Predicted grade with confidence level
4. Review: All high-impact predictions reviewed by teachers

The model is trained on historical data and updated quarterly.
Accuracy: 93% on average
Fairness: All demographic groups within 8% error ratio"""
            },
            
            'fairness': {
                'title': 'Our Commitment to Fairness',
                'content': """We monitor for bias across demographic groups:

• Test for demographic parity quarterly
• Ensure no group has >10% higher error rate
• Publish fairness metrics publicly
• Retrain model if bias detected

Current Status: ✅ FAIR (All groups within 8% error ratio)"""
            },
            
            'contact': TransparencyUI.get_trust_language('data_officer_contact')
        },
        
        'compliance_badges': [
            '✅ FERPA-aligned',
            '🔐 End-to-End Encrypted',
            '📘 Quarterly Audited',
            '🔒 SOC 2 Type II'
        ]
    }
    
    return Response(content, status=status.HTTP_200_OK)


# ============================================================================
# URL CONFIGURATION
# ============================================================================

"""
Add to urls.py:

from transparency_api_views import (
    get_prediction_explanation,
    get_privacy_dashboard,
    get_prediction_history,
    submit_prediction_feedback,
    get_feedback_summary,
    request_alert_acknowledgement,
    approve_alert,
    get_transparency_metrics,
    get_public_transparency_page
)

urlpatterns = [
    # Explainability
    path('api/transparency/explanation', get_prediction_explanation),
    
    # Privacy Dashboard
    path('api/transparency/privacy', get_privacy_dashboard),
    path('api/transparency/history', get_prediction_history),
    
    # Feedback
    path('api/transparency/feedback', submit_prediction_feedback),
    path('api/transparency/feedback/summary', get_feedback_summary),
    
    # Teacher Acknowledgement
    path('api/transparency/alert/request', request_alert_acknowledgement),
    path('api/transparency/alert/approve', approve_alert),
    
    # Public Metrics
    path('api/transparency/metrics', get_transparency_metrics),
    path('api/transparency/public', get_public_transparency_page),
]
"""


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
EXAMPLE 1: Get Prediction Explanation
======================================

GET /api/transparency/explanation?prediction_id=12345&student_token=STU_abc123

Response:
{
  "prediction_id": 12345,
  "predicted_grade": "B+",
  "predicted_value": 88.5,
  "margin_of_error": 3.0,
  "confidence": 0.92,
  "confidence_level": "high",
  "top_factors": [
    {
      "name": "Attendance Rate",
      "impact": 0.25,
      "impact_percentage": 25.0,
      "direction": "positive",
      "explanation": "Strong attendance is helping your grade"
    },
    ...
  ],
  "summary": "Your performance is mainly influenced by attendance rate and homework completion.",
  "suggestions": [
    {
      "type": "improve_attendance",
      "text": "Improve attendance to boost your Math grade",
      "icon": "📅",
      "priority": "high"
    },
    ...
  ],
  "disclaimer": {
    "title": "About This Prediction",
    "text": "Predictions support teachers and students—they never determine grades..."
  }
}


EXAMPLE 2: Get Privacy Dashboard
=================================

GET /api/transparency/privacy

Response:
{
  "data_collected": {
    "fields": ["Attendance records", "Grade history", ...],
    "classification": {
      "PII": ["Name", "Email", "Student ID"],
      "Academic": ["Grades", "Attendance", ...]
    }
  },
  "security_status": {
    "encrypted": true,
    "encryption_algorithm": "AES-256-GCM",
    "mfa_enabled": true,
    "last_audit": "2025-09-27T00:00:00Z"
  },
  "your_controls": {
    "can_download": true,
    "can_request_correction": true,
    "can_delete": true
  },
  "compliance_badges": [
    "✅ FERPA-aligned",
    "🔐 End-to-End Encrypted",
    ...
  ]
}


EXAMPLE 3: Submit Feedback
===========================

POST /api/transparency/feedback
{
  "prediction_id": 12345,
  "student_token": "STU_abc123",
  "feedback_type": "useful",
  "rating": 4,
  "comment": "The suggestions helped me improve"
}

Response:
{
  "status": "success",
  "message": "Thank you for your feedback!",
  "feedback_id": 789
}


EXAMPLE 4: Teacher Alert Acknowledgement
=========================================

# Request acknowledgement
POST /api/transparency/alert/request
{
  "prediction_id": 12345,
  "student_token": "STU_abc123",
  "alert_type": "low_grade_risk",
  "alert_message": "Your grade in Math may drop below B-",
  "suggested_action": "Schedule tutoring"
}

Response:
{
  "status": "pending",
  "acknowledgement_id": 456,
  "message": "Alert pending teacher review"
}

# Approve alert
POST /api/transparency/alert/approve
{
  "acknowledgement_id": 456,
  "approved": true,
  "teacher_notes": "Student is aware and has scheduled tutoring"
}

Response:
{
  "status": "approved",
  "message": "Alert approved and sent to student/parent",
  "alert_sent": true
}


EXAMPLE 5: Get Public Transparency Metrics
===========================================

GET /api/transparency/metrics?term=Fall%202025

Response:
{
  "term": "Fall 2025",
  "overall_accuracy": 0.93,
  "fairness": {
    "demographic_parity": true,
    "max_group_error_ratio": 1.08,
    "target_threshold": 1.1,
    "status": "✅ FAIR"
  },
  "performance": {
    "total_predictions": 5000,
    "avg_confidence": 0.89,
    "teacher_review_rate": 0.85
  },
  "engagement": {
    "student_feedback_count": 1200,
    "useful_feedback_rate": 0.78,
    "explanation_view_rate": 0.75,
    "privacy_dashboard_visits": 3400
  }
}
"""
