"""
SMS & VOICE SERVICE
===================
Send SMS and make voice calls via Twilio API
"""

from automation_config import config
from typing import Dict, Any

# Try importing Twilio (optional)
try:
    from twilio.rest import Client
    from twilio.base.exceptions import TwilioRestException
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    print("⚠ Twilio not installed. Install with: pip install twilio")


class TwilioService:
    """SMS and Voice service via Twilio"""
    
    def __init__(self):
        self.client = None
        
        if TWILIO_AVAILABLE and config.TWILIO_ACCOUNT_SID and config.TWILIO_AUTH_TOKEN:
            try:
                self.client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
                print("✓ Twilio client initialized")
            except Exception as e:
                print(f"⚠ Twilio initialization error: {e}")
    
    def send_sms(
        self,
        to_phone: str,
        student_name: str,
        predicted_grade: float,
        grade_letter: str,
        short_message: str = None
    ) -> Dict[str, Any]:
        """
        Send SMS notification to parent.
        
        Args:
            to_phone: Parent's phone number (+1234567890 format)
            student_name: Student's name
            predicted_grade: Predicted grade
            grade_letter: Letter grade
            short_message: Optional custom short message
        
        Returns:
            Dict with 'success', 'message_id', and 'error' fields
        """
        
        if not self.client:
            return {
                'success': False,
                'message_id': None,
                'error': 'Twilio not configured'
            }
        
        # Build SMS message (160 chars recommended)
        if not short_message:
            message_body = (
                f"🎓 Grade Update for {student_name}: "
                f"Predicted {predicted_grade:.0f}/100 ({grade_letter}). "
                f"Check email for details. - School AI System"
            )
        else:
            message_body = short_message
        
        try:
            message = self.client.messages.create(
                body=message_body,
                from_=config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            
            return {
                'success': True,
                'message_id': message.sid,
                'error': None,
                'status': message.status
            }
        
        except TwilioRestException as e:
            return {
                'success': False,
                'message_id': None,
                'error': f"Twilio error: {e.msg}"
            }
        except Exception as e:
            return {
                'success': False,
                'message_id': None,
                'error': str(e)
            }
    
    def make_voice_call(
        self,
        to_phone: str,
        student_name: str,
        predicted_grade: float,
        grade_letter: str
    ) -> Dict[str, Any]:
        """
        Make automated voice call to parent.
        
        Uses Twilio's Text-to-Speech (TTS) to deliver message.
        
        Returns:
            Dict with 'success', 'call_id', and 'error' fields
        """
        
        if not self.client or not config.TWILIO_VOICE_ENABLED:
            return {
                'success': False,
                'call_id': None,
                'error': 'Voice calls not enabled or Twilio not configured'
            }
        
        # Build TwiML for voice message
        twiml_url = self._generate_twiml_url(student_name, predicted_grade, grade_letter)
        
        try:
            call = self.client.calls.create(
                twiml=twiml_url,
                from_=config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            
            return {
                'success': True,
                'call_id': call.sid,
                'error': None,
                'status': call.status
            }
        
        except TwilioRestException as e:
            return {
                'success': False,
                'call_id': None,
                'error': f"Twilio error: {e.msg}"
            }
        except Exception as e:
            return {
                'success': False,
                'call_id': None,
                'error': str(e)
            }
    
    def _generate_twiml_url(self, student_name: str, predicted_grade: float, grade_letter: str) -> str:
        """Generate TwiML for voice call"""
        
        # Determine message tone based on grade
        if predicted_grade >= 80:
            tone = "We're pleased to inform you that"
            encouragement = "Keep up the excellent work!"
        elif predicted_grade >= 70:
            tone = "We want to inform you that"
            encouragement = "With continued effort, improvement is possible."
        else:
            tone = "We need to inform you that"
            encouragement = "We recommend reviewing the detailed recommendations sent to your email."
        
        # Build TwiML XML
        twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Joanna">
        Hello, this is an automated message from your school's A I prediction system.
        {tone} {student_name} has a predicted grade of {predicted_grade:.0f} out of 100, 
        which is a letter grade of {grade_letter}.
        {encouragement}
        For detailed recommendations and analysis, please check the email we sent to you.
        Thank you and have a great day. Goodbye.
    </Say>
</Response>"""
        
        return twiml
    
    def check_message_status(self, message_sid: str) -> Dict[str, Any]:
        """Check status of sent SMS"""
        
        if not self.client:
            return {'error': 'Twilio not configured'}
        
        try:
            message = self.client.messages(message_sid).fetch()
            return {
                'sid': message.sid,
                'status': message.status,
                'to': message.to,
                'from': message.from_,
                'error_code': message.error_code,
                'error_message': message.error_message
            }
        except Exception as e:
            return {'error': str(e)}
    
    def check_call_status(self, call_sid: str) -> Dict[str, Any]:
        """Check status of voice call"""
        
        if not self.client:
            return {'error': 'Twilio not configured'}
        
        try:
            call = self.client.calls(call_sid).fetch()
            return {
                'sid': call.sid,
                'status': call.status,
                'to': call.to,
                'from': call.from_,
                'duration': call.duration,
                'direction': call.direction
            }
        except Exception as e:
            return {'error': str(e)}
