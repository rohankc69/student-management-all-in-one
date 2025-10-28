"""
Django Views with Integrated RBAC/ABAC Authorization
=====================================================

Example API endpoints with:
- Permission decorators
- RLS (Row-Level Security) enforcement
- Audit logging
- Step-up MFA for sensitive operations
"""

from typing import Dict, List, Optional
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from rbac_abac import (
    AdvancedUser, Permission, PermissionScope,
    ABACPolicyEngine, AccessContext, RecordAttributes,
    PIILevel, StepUpMFA, DualApproval, UserRole
)
from audit_logging import AuditLogger, EventResult


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_client_ip(request):
    """Extract client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR', '0.0.0.0')
    return ip


def create_access_context(request) -> AccessContext:
    """Create access context from request."""
    return AccessContext(
        user=request.user,
        device_trust=getattr(request.user, 'device_trust_score', 0.0),
        mfa_level=getattr(request.user, 'mfa_level', 0),
        time_of_day=timezone.now(),
        ip_address=get_client_ip(request),
        step_up_verified=request.session.get('step_up_verified', False)
    )


def require_scope(permission: Permission):
    """
    Decorator to check permission and set scope.
    
    Usage:
        @require_scope(Permission.GRADES_READ_CLASS)
        def get_grades(request):
            scope = request.permission_scope
            ...
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            user = request.user
            
            if not user.is_authenticated:
                raise PermissionDenied("Authentication required")
            
            # Check permission
            if not user.has_permission(permission):
                # Log denial
                AuditLogger.log_permission_denied(
                    tenant_id=user.tenant_id,
                    user_id=user.id,
                    username=user.username,
                    role=user.role,
                    action=permission.value,
                    resource_type='api',
                    resource_id=request.path,
                    ip_address=get_client_ip(request),
                    reason=f"Missing permission: {permission.value}"
                )
                
                raise PermissionDenied(f"Missing permission: {permission.value}")
            
            # Set scope on request
            request.permission_scope = user.get_scope_level(permission)
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator


def filter_by_access(user: AdvancedUser, queryset, scope: PermissionScope):
    """
    Filter queryset based on user's access scope (RLS enforcement).
    
    Args:
        user: User making request
        queryset: Django queryset to filter
        scope: Permission scope
        
    Returns:
        Filtered queryset
    """
    # Always filter by tenant (multi-tenant isolation)
    queryset = queryset.filter(tenant_id=user.tenant_id)
    
    if scope == PermissionScope.SELF:
        # Student/Guardian: only their own records
        queryset = queryset.filter(student_token__in=user.students)
    
    elif scope == PermissionScope.CLASS:
        # Teacher: only their classes
        queryset = queryset.filter(
            class_id__in=user.classes,
            school_id=user.school_id
        )
    
    elif scope == PermissionScope.SCHOOL:
        # School admin/counselor: their school
        queryset = queryset.filter(school_id=user.school_id)
    
    elif scope == PermissionScope.DISTRICT:
        # District admin: entire district (tenant)
        pass  # Already filtered by tenant
    
    return queryset


# ============================================================================
# GRADES API
# ============================================================================

@api_view(['GET'])
@login_required
@require_scope(Permission.GRADES_READ_CLASS)
def get_grades(request):
    """
    Get grades with RLS enforcement.
    
    Returns grades the user is authorized to view based on their role and scope.
    """
    user = request.user
    scope = request.permission_scope
    
    # Import models (would be in separate file)
    from django_models import Grade
    
    # Filter by access scope (RLS)
    grades = filter_by_access(user, Grade.objects.all(), scope)
    
    # Additional filtering from query params
    student_token = request.GET.get('student_token')
    class_id = request.GET.get('class_id')
    
    if student_token:
        # Check if user can access this student
        policy = ABACPolicyEngine()
        record = RecordAttributes(
            tenant_id=user.tenant_id,
            school_id=user.school_id,
            student_token=student_token,
            pii_level=PIILevel.HIGH
        )
        
        if not policy.can_read_record(user, record, scope):
            AuditLogger.log_permission_denied(
                tenant_id=user.tenant_id,
                user_id=user.id,
                username=user.username,
                role=user.role,
                action='read_grade',
                resource_type='grade',
                resource_id=student_token,
                ip_address=get_client_ip(request),
                reason="Cannot access this student's records"
            )
            raise PermissionDenied("Cannot access this student's records")
        
        grades = grades.filter(student_token=student_token)
    
    if class_id:
        grades = grades.filter(class_id=class_id)
    
    # Log access
    for grade in grades:
        AuditLogger.log_data_access(
            tenant_id=user.tenant_id,
            user_id=user.id,
            username=user.username,
            role=user.role,
            data_type='grade',
            resource_id=grade.student_token,
            allowed=True,
            ip_address=get_client_ip(request),
            metadata={'grade_id': grade.id, 'class_id': grade.class_id}
        )
    
    # Serialize and return
    data = [
        {
            'id': g.id,
            'student_token': g.student_token,
            'subject': g.subject,
            'grade': g.grade,
            'date': g.date.isoformat()
        }
        for g in grades
    ]
    
    return Response({'grades': data, 'count': len(data)})


# ============================================================================
# PREDICTIONS API
# ============================================================================

@api_view(['GET'])
@login_required
@require_scope(Permission.PREDICTIONS_READ_CLASS)
def get_predictions(request):
    """
    Get predictions with RLS enforcement and explainability.
    """
    user = request.user
    scope = request.permission_scope
    
    from django_models import Prediction
    
    # Filter by scope
    predictions = filter_by_access(user, Prediction.objects.all(), scope)
    
    # Get specific prediction
    prediction_id = request.GET.get('id')
    if prediction_id:
        predictions = predictions.filter(id=prediction_id)
    
    # Log access
    for pred in predictions:
        AuditLogger.log_data_access(
            tenant_id=user.tenant_id,
            user_id=user.id,
            username=user.username,
            role=user.role,
            data_type='prediction',
            resource_id=pred.student_token,
            allowed=True,
            ip_address=get_client_ip(request),
            metadata={'prediction_id': pred.id, 'confidence': pred.confidence}
        )
    
    # Serialize with explanations
    from explainability import ExplanationPipeline
    
    data = []
    for pred in predictions:
        # Determine audience based on role
        audience = 'teacher'
        if UserRole(user.role) == UserRole.STUDENT:
            audience = 'student'
        elif UserRole(user.role) == UserRole.GUARDIAN:
            audience = 'parent'
        
        # Get explanation
        # (Would load model and generate explanation)
        
        data.append({
            'id': pred.id,
            'student_token': pred.student_token,
            'predicted_grade': pred.predicted_grade,
            'confidence': pred.confidence,
            'explanation': {
                'summary': f"Predicted grade: {pred.predicted_grade}%",
                'confidence': 'high' if pred.confidence > 0.8 else 'medium'
            }
        })
    
    return Response({'predictions': data, 'count': len(data)})


# ============================================================================
# DATA EXPORT (REQUIRES STEP-UP MFA)
# ============================================================================

@api_view(['POST'])
@login_required
@require_scope(Permission.DATA_EXPORT_SCHOOL)
def export_data(request):
    """
    Export data with step-up MFA requirement.
    
    Flow:
    1. Check permission
    2. Request step-up MFA
    3. User provides MFA code
    4. Verify code
    5. Perform export
    """
    user = request.user
    scope = request.permission_scope
    
    # Check if step-up verified
    context = create_access_context(request)
    
    if not context.step_up_verified:
        # Need step-up MFA
        challenge = StepUpMFA.request_step_up(user, 'data_export')
        
        return Response({
            'status': 'mfa_required',
            'challenge_id': challenge['challenge_id'],
            'mfa_type': challenge['mfa_type'],
            'message': 'Please complete step-up MFA verification'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Check if outside business hours
    if not context.is_business_hours():
        # Log alert but allow
        AuditLogger.log_export(
            tenant_id=user.tenant_id,
            user_id=user.id,
            username=user.username,
            role=user.role,
            scope=scope.value,
            record_count=0,
            ip_address=get_client_ip(request),
            mfa_level=user.mfa_level
        )
        
        # Would send alert to security team
    
    # Perform export
    from django_models import Grade
    
    export_scope = request.data.get('scope', 'school')
    records = filter_by_access(user, Grade.objects.all(), scope)
    
    # Export to file (CSV, etc.)
    # ... export logic ...
    
    # Log export
    AuditLogger.log_export(
        tenant_id=user.tenant_id,
        user_id=user.id,
        username=user.username,
        role=user.role,
        scope=export_scope,
        record_count=records.count(),
        ip_address=get_client_ip(request),
        mfa_level=user.mfa_level
    )
    
    return Response({
        'status': 'success',
        'record_count': records.count(),
        'download_url': '/api/downloads/export_123.csv'
    })


@api_view(['POST'])
@login_required
def verify_step_up(request):
    """
    Verify step-up MFA code.
    """
    challenge_id = request.data.get('challenge_id')
    mfa_code = request.data.get('mfa_code')
    
    if not challenge_id or not mfa_code:
        return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Verify
    verified, user = StepUpMFA.verify_step_up(challenge_id, mfa_code)
    
    if verified:
        # Mark session as step-up verified
        request.session['step_up_verified'] = True
        request.session['step_up_at'] = timezone.now().isoformat()
        
        return Response({'status': 'verified', 'message': 'Step-up MFA successful'})
    else:
        return Response({'error': 'Invalid MFA code'}, status=status.HTTP_403_FORBIDDEN)


# ============================================================================
# ROLE CHANGE (REQUIRES DUAL APPROVAL)
# ============================================================================

@api_view(['POST'])
@login_required
@require_scope(Permission.USERS_MANAGE_SCHOOL)
def request_role_change(request):
    """
    Request role change with dual approval.
    """
    user = request.user
    target_user_id = request.data.get('user_id')
    new_role = request.data.get('new_role')
    reason = request.data.get('reason')
    
    if not all([target_user_id, new_role, reason]):
        return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create dual approval request
    approval = DualApproval.request_approval(
        requester=user,
        action='role_change',
        reason=reason,
        target_user_id=target_user_id,
        new_role=new_role
    )
    
    return Response({
        'status': 'pending',
        'request_id': approval.request_id,
        'message': 'Approval request created. Awaiting second approver.'
    })


@api_view(['POST'])
@login_required
@require_scope(Permission.USERS_MANAGE_SCHOOL)
def approve_role_change(request):
    """
    Approve role change request.
    """
    user = request.user
    request_id = request.data.get('request_id')
    
    try:
        approval = DualApproval.objects.get(request_id=request_id)
    except DualApproval.DoesNotExist:
        return Response({'error': 'Request not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Approve
    if approval.approve(user):
        # Execute role change
        target_user = AdvancedUser.objects.get(id=approval.target_user_id)
        old_role = target_user.role
        target_user.role = approval.new_role
        target_user.save()
        
        # Log
        AuditLogger.log_event(
            tenant_id=user.tenant_id,
            actor_id=user.id,
            actor_username=user.username,
            role=user.role,
            action='role_change',
            resource_type='user',
            resource_id=str(target_user.id),
            result=EventResult.ALLOW,
            ip_address=get_client_ip(request),
            metadata={
                'old_role': old_role,
                'new_role': approval.new_role,
                'requester': approval.requester.username,
                'approver': user.username
            }
        )
        
        return Response({'status': 'approved', 'message': 'Role change executed'})
    else:
        return Response({'error': 'Approval failed'}, status=status.HTTP_400_BAD_REQUEST)


# ============================================================================
# ACCESS HISTORY (FOR STUDENTS/PARENTS)
# ============================================================================

@api_view(['GET'])
@login_required
def get_access_history(request):
    """
    Show who accessed a student's records (transparency).
    """
    user = request.user
    student_token = request.GET.get('student_token')
    
    # Check if user can view this student
    if student_token not in user.students:
        raise PermissionDenied("Cannot view access history for this student")
    
    # Get access history
    from audit_logging import AuditAnalytics
    
    history = AuditAnalytics.get_user_access_history(
        tenant_id=user.tenant_id,
        resource_id=student_token,
        days=30
    )
    
    return Response({
        'student_token': student_token,
        'access_history': history
    })


# ============================================================================
# UI PERMISSIONS (FOR FRONTEND)
# ============================================================================

@api_view(['GET'])
@login_required
def get_user_permissions(request):
    """
    Return user's permissions for frontend to render UI correctly.
    
    Allows frontend to:
    - Grey out unavailable actions
    - Show appropriate scope indicators
    - Display helpful messages
    """
    user = request.user
    
    # Get all permissions for user's role
    from rbac_abac import ROLE_PERMISSIONS, UserRole
    
    role = UserRole(user.role)
    permissions = ROLE_PERMISSIONS.get(role, set())
    
    return Response({
        'role': user.role,
        'school_id': user.school_id,
        'permissions': [p.value for p in permissions],
        'scopes': {
            'classes': user.classes,
            'students': user.students,
            'assigned_grades': user.assigned_grades
        },
        'mfa_enrolled': user.mfa_enrolled,
        'mfa_level': user.mfa_level
    })


# ============================================================================
# USAGE EXAMPLES (TESTS)
# ============================================================================

"""
Example API calls:

1. Get grades (Teacher)
GET /api/grades?class_id=math_101
Authorization: Bearer <jwt_token>

Response:
{
  "grades": [
    {"id": 1, "student_token": "STU_abc", "subject": "Math", "grade": 85.0}
  ],
  "count": 1
}

2. Export data (Admin, requires step-up)
POST /api/export
Authorization: Bearer <jwt_token>
{
  "scope": "school"
}

Response (if MFA needed):
{
  "status": "mfa_required",
  "challenge_id": "abc123",
  "mfa_type": "totp"
}

Then verify:
POST /api/verify-step-up
{
  "challenge_id": "abc123",
  "mfa_code": "123456"
}

3. Request role change
POST /api/users/role-change
{
  "user_id": 456,
  "new_role": "teacher",
  "reason": "Promotion to teaching position"
}

Response:
{
  "status": "pending",
  "request_id": "req_abc123"
}

4. Approve role change
POST /api/users/approve-role-change
{
  "request_id": "req_abc123"
}
"""
