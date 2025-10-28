"""
AUTOMATION ORCHESTRATOR
========================
Main automation service that coordinates all communication channels
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from automation_database import get_session, Parent, CommunicationLog, AutomationSettings
from automation_config import config
from email_service import EmailService
from twilio_service import TwilioService
from ai_suggestions_service import AISuggestionsService


class AutomationOrchestrator:
    """
    Central orchestrator for automated parent notifications.
    Coordinates email, SMS, voice calls, and AI suggestions.
    """
    
    def __init__(self):
        self.email_service = EmailService()
        self.twilio_service = TwilioService()
        self.ai_service = AISuggestionsService()
        self.session = get_session()
    
    def trigger_notification(
        self,
        student_id: str,
        student_name: str,
        predicted_grade: float,
        confidence: float,
        grade_letter: str,
        feature_impact: List[Dict],
        previous_grade: float = None,
        class_id: str = None,
        class_name: str = None,
        triggered_by: str = 'auto'
    ) -> Dict[str, Any]:
        """
        Trigger notification for a student prediction.
        
        This is the main entry point for automated notifications.
        Called when a prediction is made or updated.
        
        Args:
            student_id: Student ID
            student_name: Student's name
            predicted_grade: Predicted grade (0-100)
            confidence: Prediction confidence (0-100)
            grade_letter: Letter grade (A, B, C, etc.)
            feature_impact: List of feature impacts from model
            previous_grade: Previous grade for comparison
            class_id: Class ID
            class_name: Class name
            triggered_by: 'auto', 'manual', or 'scheduled'
        
        Returns:
            Dict with notification results
        """
        
        results = {
            'student_id': student_id,
            'student_name': student_name,
            'notifications_sent': 0,
            'email': {'sent': False, 'error': None},
            'sms': {'sent': False, 'error': None},
            'voice': {'sent': False, 'error': None},
            'ai_suggestions': None
        }
        
        # Check if automation is enabled for this class
        if not self._is_automation_enabled(class_id):
            results['error'] = 'Automation disabled for this class'
            return results
        
        # Get parent contact info
        parent = self._get_parent_contact(student_id)
        if not parent:
            results['error'] = 'No parent contact found'
            return results
        
        if not parent.automation_enabled:
            results['error'] = 'Automation disabled for this parent'
            return results
        
        # Get settings for this class
        settings = self._get_automation_settings(class_id)
        
        # Check if we should notify based on grade thresholds
        if not self._should_notify(predicted_grade, previous_grade, settings):
            results['info'] = 'Grade does not meet notification criteria'
            return results
        
        # Generate AI suggestions
        ai_suggestions = None
        if settings.ai_suggestions_enabled and config.AI_SUGGESTIONS_ENABLED:
            try:
                ai_suggestions = self.ai_service.generate_suggestions(
                    student_name, predicted_grade, confidence,
                    feature_impact, previous_grade, class_name
                )
                results['ai_suggestions'] = ai_suggestions
            except Exception as e:
                print(f"⚠ AI suggestions error: {e}")
                ai_suggestions = "Contact your teacher for personalized recommendations."
        
        # Send Email
        if settings.email_enabled and config.AUTO_EMAIL_ENABLED and parent.email:
            email_result = self._send_email_notification(
                parent, student_name, predicted_grade, confidence,
                grade_letter, ai_suggestions, previous_grade, class_name
            )
            results['email'] = email_result
            if email_result['sent']:
                results['notifications_sent'] += 1
                self._log_communication(
                    parent, 'email', email_result, student_name,
                    predicted_grade, confidence, grade_letter,
                    ai_suggestions, previous_grade, triggered_by
                )
        
        # Send SMS
        if settings.sms_enabled and config.AUTO_SMS_ENABLED and parent.phone:
            sms_result = self._send_sms_notification(
                parent, student_name, predicted_grade, grade_letter
            )
            results['sms'] = sms_result
            if sms_result['sent']:
                results['notifications_sent'] += 1
                self._log_communication(
                    parent, 'sms', sms_result, student_name,
                    predicted_grade, confidence, grade_letter,
                    None, previous_grade, triggered_by
                )
        
        # Make Voice Call
        if settings.voice_enabled and config.AUTO_VOICE_ENABLED and parent.phone:
            voice_result = self._send_voice_notification(
                parent, student_name, predicted_grade, grade_letter
            )
            results['voice'] = voice_result
            if voice_result['sent']:
                results['notifications_sent'] += 1
                self._log_communication(
                    parent, 'voice', voice_result, student_name,
                    predicted_grade, confidence, grade_letter,
                    None, previous_grade, triggered_by
                )
        
        self.session.commit()
        return results
    
    def batch_notify_class(self, class_id: str, predictions: List[Dict]) -> Dict[str, Any]:
        """
        Send batch notifications for entire class.
        Used by scheduler for daily batch processing.
        """
        
        results = {
            'class_id': class_id,
            'total_students': len(predictions),
            'notifications_sent': 0,
            'emails_sent': 0,
            'sms_sent': 0,
            'calls_made': 0,
            'errors': []
        }
        
        for prediction in predictions:
            try:
                result = self.trigger_notification(
                    student_id=prediction['student_id'],
                    student_name=prediction['student_name'],
                    predicted_grade=prediction['predicted_grade'],
                    confidence=prediction['confidence'],
                    grade_letter=prediction['grade_letter'],
                    feature_impact=prediction.get('feature_impact', []),
                    previous_grade=prediction.get('previous_grade'),
                    class_id=class_id,
                    class_name=prediction.get('class_name'),
                    triggered_by='scheduled'
                )
                
                results['notifications_sent'] += result['notifications_sent']
                if result['email']['sent']:
                    results['emails_sent'] += 1
                if result['sms']['sent']:
                    results['sms_sent'] += 1
                if result['voice']['sent']:
                    results['calls_made'] += 1
                
            except Exception as e:
                results['errors'].append({
                    'student_id': prediction['student_id'],
                    'error': str(e)
                })
        
        return results
    
    def _get_parent_contact(self, student_id: str) -> Optional[Parent]:
        """Get parent contact information from database"""
        return self.session.query(Parent).filter_by(student_id=student_id).first()
    
    def _get_automation_settings(self, class_id: str = None) -> AutomationSettings:
        """Get automation settings for class (or global if not found)"""
        
        if class_id:
            settings = self.session.query(AutomationSettings).filter_by(class_id=class_id).first()
            if settings:
                return settings
        
        # Get or create global settings
        global_settings = self.session.query(AutomationSettings).filter_by(class_id=None).first()
        if not global_settings:
            global_settings = AutomationSettings()
            self.session.add(global_settings)
            self.session.commit()
        
        return global_settings
    
    def _is_automation_enabled(self, class_id: str = None) -> bool:
        """Check if automation is enabled for this class"""
        settings = self._get_automation_settings(class_id)
        return settings.email_enabled or settings.sms_enabled or settings.voice_enabled
    
    def _should_notify(self, predicted_grade: float, previous_grade: float, settings: AutomationSettings) -> bool:
        """Determine if notification should be sent based on rules"""
        
        # Always notify on prediction if enabled
        if settings.notify_on_prediction:
            return True
        
        # Check low grade threshold
        if settings.notify_on_low_grade and predicted_grade < settings.low_grade_threshold:
            return True
        
        # Check improvement/decline if previous grade available
        if previous_grade:
            diff = predicted_grade - previous_grade
            
            if settings.notify_on_improvement and diff >= settings.improvement_threshold:
                return True
            
            if settings.notify_on_decline and diff <= -settings.decline_threshold:
                return True
        
        return False
    
    def _send_email_notification(self, parent: Parent, student_name: str, 
                                  predicted_grade: float, confidence: float,
                                  grade_letter: str, ai_suggestions: str,
                                  previous_grade: float, class_name: str) -> Dict:
        """Send email notification"""
        try:
            result = self.email_service.send_prediction_email(
                recipient_email=parent.email,
                student_name=student_name,
                parent_name=parent.parent_name,
                predicted_grade=predicted_grade,
                confidence=confidence,
                grade_letter=grade_letter,
                ai_suggestions=ai_suggestions,
                previous_grade=previous_grade,
                class_name=class_name
            )
            return {
                'sent': result['success'],
                'message_id': result['message_id'],
                'error': result.get('error')
            }
        except Exception as e:
            return {'sent': False, 'message_id': None, 'error': str(e)}
    
    def _send_sms_notification(self, parent: Parent, student_name: str,
                                predicted_grade: float, grade_letter: str) -> Dict:
        """Send SMS notification"""
        try:
            result = self.twilio_service.send_sms(
                to_phone=parent.phone,
                student_name=student_name,
                predicted_grade=predicted_grade,
                grade_letter=grade_letter
            )
            return {
                'sent': result['success'],
                'message_id': result['message_id'],
                'error': result.get('error')
            }
        except Exception as e:
            return {'sent': False, 'message_id': None, 'error': str(e)}
    
    def _send_voice_notification(self, parent: Parent, student_name: str,
                                  predicted_grade: float, grade_letter: str) -> Dict:
        """Send voice call notification"""
        try:
            result = self.twilio_service.make_voice_call(
                to_phone=parent.phone,
                student_name=student_name,
                predicted_grade=predicted_grade,
                grade_letter=grade_letter
            )
            return {
                'sent': result['success'],
                'message_id': result.get('call_id'),
                'error': result.get('error')
            }
        except Exception as e:
            return {'sent': False, 'message_id': None, 'error': str(e)}
    
    def _log_communication(self, parent: Parent, comm_type: str, result: Dict,
                           student_name: str, predicted_grade: float,
                           confidence: float, grade_letter: str,
                           ai_suggestions: str, previous_grade: float,
                           triggered_by: str):
        """Log communication to database"""
        
        log = CommunicationLog(
            parent_id=parent.id,
            student_id=parent.student_id,
            student_name=student_name,
            communication_type=comm_type,
            status='sent' if result['sent'] else 'failed',
            predicted_grade=predicted_grade,
            confidence=confidence,
            grade_letter=grade_letter,
            previous_grade=previous_grade,
            ai_suggestions=ai_suggestions,
            recipient=parent.email if comm_type == 'email' else parent.phone,
            provider_message_id=result.get('message_id'),
            error_message=result.get('error'),
            triggered_by=triggered_by
        )
        
        self.session.add(log)
