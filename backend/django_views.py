"""
Django REST Framework Views and Serializers for AI Prediction System
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.db.models import Q, Avg, Count
from django.utils import timezone
from datetime import datetime, timedelta
import numpy as np

# Import models (adjust import paths based on your structure)
from .models import (
    StudentProfile, StudySession, PredictionHistory,
    PersonalizedPlan, AlertNotification, ModelPerformanceMetric,
    CounterfactualExplanation
)
from admin_api.models import Student, Teacher, Subject, Grade

# Import the prediction engine
from .prediction_engine import PredictionEngine, StudentFeatures, PredictionResult


class AIPermission:
    """
    Custom permission mixin for role-based access control
    """
    
    @staticmethod
    def can_view_student_data(user, student):
        """Check if user can view student's AI data"""
        if user.role == 'admin':
            return True
        elif user.role == 'teacher':
            # Check if teacher teaches this student
            return student.class_name in user.teacher.classes_assigned.all()
        elif user.role == 'student':
            # Students can only view their own data
            return user.student == student
        return False


class PredictionViewSet(viewsets.ViewSet):
    """
    API endpoints for AI predictions
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize prediction engine (load pre-trained models)
        self.engine = PredictionEngine(model_version="v2.1.0")
        try:
            self.engine.load_models(path='models/')
        except Exception as e:
            print(f"Warning: Could not load models - {e}")
    
    @action(detail=False, methods=['post'], url_path='next-score')
    def predict_next_score(self, request):
        """
        POST /api/ai/predict/next-score/
        
        Body: {
            "student_id": 123,
            "subject_id": 101
        }
        
        Returns: Prediction for next test score
        """
        student_id = request.data.get('student_id')
        subject_id = request.data.get('subject_id')
        
        # Validate input
        if not student_id or not subject_id:
            return Response(
                {'error': 'student_id and subject_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get student and subject
        try:
            student = Student.objects.get(id=student_id)
            subject = Subject.objects.get(id=subject_id)
        except (Student.DoesNotExist, Subject.DoesNotExist):
            return Response(
                {'error': 'Student or Subject not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if not AIPermission.can_view_student_data(request.user, student):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Gather features
        try:
            features = self._gather_student_features(student, subject)
        except Exception as e:
            return Response(
                {'error': f'Error gathering features: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Make prediction
        try:
            result = self.engine.predict(features)
        except Exception as e:
            return Response(
                {'error': f'Prediction error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Save prediction to database
        self._save_prediction_history(result, student, subject)
        
        # Return formatted response
        return Response({
            'prediction_id': result.prediction_id,
            'student_id': student.id,
            'student_name': f"{student.user.first_name} {student.user.last_name}",
            'subject': subject.name,
            'predicted_score': round(result.predicted_score, 2),
            'confidence': round(result.confidence, 3),
            'confidence_interval': {
                'lower': round(result.confidence_interval[0], 2),
                'upper': round(result.confidence_interval[1], 2)
            },
            'letter_grade': self._score_to_letter_grade(result.predicted_score),
            'contributing_factors': result.contributing_factors,
            'recommendations': result.recommendations,
            'alerts': result.alerts,
            'created_at': result.created_at.isoformat()
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'], url_path='final-gpa')
    def predict_final_gpa(self, request):
        """
        POST /api/ai/predict/final-gpa/
        
        Body: {
            "student_id": 123
        }
        
        Returns: Predicted final semester/year GPA
        """
        student_id = request.data.get('student_id')
        
        if not student_id:
            return Response(
                {'error': 'student_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if not AIPermission.can_view_student_data(request.user, student):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Calculate predicted GPA across all subjects
        subjects = Subject.objects.all()
        subject_predictions = []
        total_weighted_score = 0
        total_credits = 0
        
        for subject in subjects:
            try:
                features = self._gather_student_features(student, subject)
                result = self.engine.predict(features)
                
                # Assume 3 credits per subject (adjust as needed)
                credits = 3
                gpa_points = self._score_to_gpa(result.predicted_score)
                
                subject_predictions.append({
                    'subject': subject.name,
                    'predicted_score': round(result.predicted_score, 2),
                    'predicted_gpa': round(gpa_points, 2),
                    'credits': credits
                })
                
                total_weighted_score += gpa_points * credits
                total_credits += credits
                
            except Exception as e:
                print(f"Error predicting for subject {subject.name}: {e}")
                continue
        
        final_gpa = total_weighted_score / total_credits if total_credits > 0 else 0.0
        
        return Response({
            'student_id': student.id,
            'student_name': f"{student.user.first_name} {student.user.last_name}",
            'predicted_final_gpa': round(final_gpa, 2),
            'current_gpa': round(self._calculate_current_gpa(student), 2),
            'improvement': round(final_gpa - self._calculate_current_gpa(student), 2),
            'subject_breakdown': subject_predictions,
            'predicted_at': timezone.now().isoformat()
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'], url_path='history')
    def prediction_history(self, request, pk=None):
        """
        GET /api/ai/predictions/{student_id}/history/
        
        Returns: All predictions for a student
        """
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if not AIPermission.can_view_student_data(request.user, student):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get prediction history
        predictions = PredictionHistory.objects.filter(student=student).order_by('-created_at')
        
        # Format response
        history = []
        for pred in predictions:
            history.append({
                'prediction_id': pred.prediction_id,
                'type': pred.get_prediction_type_display(),
                'subject': pred.subject.name if pred.subject else 'All',
                'predicted_value': pred.predicted_value,
                'actual_value': pred.actual_value,
                'confidence': pred.confidence_score,
                'error': pred.prediction_error,
                'is_accurate': pred.is_accurate,
                'created_at': pred.created_at.isoformat()
            })
        
        return Response({
            'student_id': student.id,
            'total_predictions': len(history),
            'predictions': history
        }, status=status.HTTP_200_OK)
    
    def _gather_student_features(self, student, subject):
        """Gather all features needed for prediction"""
        
        # Get AI profile (create if doesn't exist)
        profile, _ = StudentProfile.objects.get_or_create(
            student=student,
            defaults={
                'learning_style': 'mixed',
                'stress_level': 5.0,
                'motivation_score': 7.0,
                'confidence_level': 7.0,
                'sleep_hours_avg': 7.0
            }
        )
        
        # Get grade history for this subject
        grades = Grade.objects.filter(
            student=student,
            subject=subject
        ).order_by('-date_recorded')[:10]
        
        previous_scores = [float(g.score) for g in grades]
        
        # Get recent assignment grades
        assignment_grades = [
            float(g.score) for g in grades.filter(grade_type='Assignment')[:5]
        ]
        
        # Get quiz scores
        quiz_scores = [
            float(g.score) for g in grades.filter(grade_type='Quiz')[:5]
        ]
        
        # Calculate cumulative GPA
        cumulative_gpa = self._calculate_current_gpa(student)
        
        # Calculate class rank percentile
        all_students = Student.objects.filter(is_active=True)
        gpas = [self._calculate_current_gpa(s) for s in all_students]
        gpas.sort()
        rank = gpas.index(cumulative_gpa) if cumulative_gpa in gpas else len(gpas) // 2
        class_rank_percentile = (rank / len(gpas)) * 100 if gpas else 50.0
        
        # Get attendance data
        attendance_percentage = float(student.attendance_percentage or 90.0)
        
        # Calculate recent attendance (last 2 weeks)
        from admin_api.models import Attendance
        recent_attendance_records = Attendance.objects.filter(
            student=student,
            date__gte=timezone.now().date() - timedelta(days=14)
        )
        recent_present = recent_attendance_records.filter(status='present').count()
        recent_total = recent_attendance_records.count()
        recent_attendance = (recent_present / recent_total * 100) if recent_total > 0 else attendance_percentage
        
        # Get study session data
        study_sessions = StudySession.objects.filter(
            student=student,
            subject=subject,
            date__gte=timezone.now().date() - timedelta(days=30)
        )
        
        daily_study_time = study_sessions.aggregate(
            avg_duration=Avg('duration_minutes')
        )['avg_duration'] or 0
        daily_study_time = daily_study_time / 60.0  # Convert to hours
        
        study_consistency = study_sessions.aggregate(
            avg_focus=Avg('focus_score')
        )['avg_focus'] or 5.0
        
        # Homework completion rate
        homework_grades = grades.filter(grade_type='Homework')
        homework_completion_rate = (homework_grades.count() / 10.0 * 100) if homework_grades.count() > 0 else 90.0
        
        # Get class average for this subject
        class_average = Grade.objects.filter(subject=subject).aggregate(
            avg_score=Avg('score')
        )['avg_score'] or 75.0
        
        # Create StudentFeatures object
        features = StudentFeatures(
            previous_scores=previous_scores if previous_scores else [75.0],
            assignment_grades=assignment_grades if assignment_grades else [75.0],
            quiz_scores=quiz_scores if quiz_scores else [75.0],
            cumulative_gpa=cumulative_gpa,
            class_rank_percentile=class_rank_percentile,
            attendance_percentage=attendance_percentage,
            recent_attendance=recent_attendance,
            participation_score=7.0,  # Default, could be enhanced
            engagement_level=profile.motivation_score,
            daily_study_time=daily_study_time,
            study_consistency=study_consistency,
            homework_completion_rate=homework_completion_rate,
            stress_level=profile.stress_level,
            motivation_score=profile.motivation_score,
            confidence_level=profile.confidence_level,
            subject_difficulty=7.0,  # Could be subject-specific
            teacher_grading_pattern=class_average,
            class_average=class_average,
            learning_style=profile.learning_style,
            student_id=student.id,
            subject_id=subject.id,
            timestamp=timezone.now()
        )
        
        return features
    
    def _calculate_current_gpa(self, student):
        """Calculate student's current GPA"""
        grades = Grade.objects.filter(student=student)
        
        if not grades.exists():
            return 3.0  # Default
        
        total_gpa_points = 0
        count = 0
        
        for grade in grades:
            gpa = self._score_to_gpa(float(grade.score))
            total_gpa_points += gpa
            count += 1
        
        return total_gpa_points / count if count > 0 else 3.0
    
    @staticmethod
    def _score_to_gpa(score):
        """Convert score to GPA (4.0 scale)"""
        if score >= 93:
            return 4.0
        elif score >= 90:
            return 3.7
        elif score >= 87:
            return 3.3
        elif score >= 83:
            return 3.0
        elif score >= 80:
            return 2.7
        elif score >= 77:
            return 2.3
        elif score >= 73:
            return 2.0
        elif score >= 70:
            return 1.7
        elif score >= 67:
            return 1.3
        elif score >= 60:
            return 1.0
        else:
            return 0.0
    
    @staticmethod
    def _score_to_letter_grade(score):
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _save_prediction_history(self, result: PredictionResult, student, subject):
        """Save prediction to database"""
        try:
            PredictionHistory.objects.create(
                student=student,
                subject=subject,
                prediction_id=result.prediction_id,
                prediction_type='next_score',
                predicted_value=result.predicted_score,
                confidence_score=result.confidence,
                confidence_interval_lower=result.confidence_interval[0],
                confidence_interval_upper=result.confidence_interval[1],
                model_version=result.model_version,
                contributing_factors=result.contributing_factors
            )
            
            # Save alerts
            for alert in result.alerts:
                AlertNotification.objects.create(
                    student=student,
                    subject=subject,
                    alert_type=alert.get('type', 'performance_decline'),
                    severity=alert.get('severity', 'medium'),
                    title=alert.get('type', '').replace('_', ' ').title(),
                    message=alert.get('message', ''),
                    recommendation=alert.get('recommendation', '')
                )
        except Exception as e:
            print(f"Error saving prediction history: {e}")


class RecommendationViewSet(viewsets.ViewSet):
    """
    API endpoints for personalized recommendations
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['get'], url_path='study-plan')
    def get_study_plan(self, request, pk=None):
        """
        GET /api/ai/recommendations/study-plan/{student_id}/
        
        Returns: Current personalized study plan
        """
        try:
            student = Student.objects.get(id=pk)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if not AIPermission.can_view_student_data(request.user, student):
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get current week's plan
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        
        plan = PersonalizedPlan.objects.filter(
            student=student,
            week_start_date=week_start,
            is_active=True
        ).first()
        
        if not plan:
            # Generate new plan
            plan = self._generate_study_plan(student, week_start)
        
        return Response({
            'student_id': student.id,
            'week_start': plan.week_start_date.isoformat(),
            'week_end': plan.week_end_date.isoformat(),
            'total_hours': plan.total_hours,
            'plan': plan.plan_json,
            'adherence_score': plan.adherence_score,
            'created_at': plan.created_at.isoformat()
        }, status=status.HTTP_200_OK)
    
    def _generate_study_plan(self, student, week_start):
        """Generate a new personalized study plan"""
        # This is a simplified version - expand with actual AI logic
        plan_data = {
            'total_weekly_hours': 20,
            'subjects': {},
            'daily_schedule': []
        }
        
        # Create and save plan
        plan = PersonalizedPlan.objects.create(
            student=student,
            week_start_date=week_start,
            week_end_date=week_start + timedelta(days=6),
            plan_json=plan_data,
            total_hours=20,
            is_active=True
        )
        
        return plan


class AlertViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for alerts
    """
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter alerts based on user role"""
        user = self.request.user
        
        if user.role == 'student':
            return AlertNotification.objects.filter(
                student__user=user,
                notify_student=True
            )
        elif user.role == 'teacher':
            # Teacher sees alerts for their students
            return AlertNotification.objects.filter(
                student__class_name__teacher__user=user,
                notify_teacher=True
            )
        elif user.role == 'admin':
            return AlertNotification.objects.all()
        
        return AlertNotification.objects.none()
    
    @action(detail=True, methods=['post'], url_path='acknowledge')
    def acknowledge_alert(self, request, pk=None):
        """
        POST /api/ai/alerts/{alert_id}/acknowledge/
        
        Mark alert as acknowledged
        """
        try:
            alert = self.get_queryset().get(id=pk)
        except AlertNotification.DoesNotExist:
            return Response(
                {'error': 'Alert not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        alert.is_acknowledged = True
        alert.acknowledged_at = timezone.now()
        alert.acknowledged_by = request.user
        alert.action_taken = request.data.get('action_taken', '')
        alert.save()
        
        return Response({
            'message': 'Alert acknowledged',
            'alert_id': alert.id
        }, status=status.HTTP_200_OK)
