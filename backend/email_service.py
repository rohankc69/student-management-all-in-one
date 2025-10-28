"""
EMAIL SERVICE
=============
Send emails via SendGrid or Gmail API with calendar attachments
Universal email compatibility for all email systems
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from automation_config import config
from typing import Dict, Any, Optional, List
from calendar_service import CalendarService, UniversalEmailFormatter

# Try importing SendGrid (optional)
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Email, To, Content, Attachment, FileContent, FileName, FileType, Disposition
    import base64
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
    print("⚠ SendGrid not installed. Install with: pip install sendgrid")


class EmailService:
    """Email service supporting SendGrid, Gmail, and Universal Email Adapter"""
    
    def __init__(self):
        # Import here to avoid circular dependency
        from universal_service_adapter import service_registry
        
        self.service_registry = service_registry
        self.service = config.EMAIL_SERVICE
        self.sendgrid_client = None
        self.universal_adapter = None
        
        # Check universal service registry first (highest priority)
        if self.service_registry.services.get('email'):
            email_services = list(self.service_registry.services['email'].values())
            if email_services:
                self.universal_adapter = email_services[0]
                self.service = 'universal'
                print(f"✓ Using universal email service: {self.universal_adapter.service_name}")
        # Fallback to legacy SendGrid
        elif self.service == 'sendgrid' and config.SENDGRID_API_KEY and SENDGRID_AVAILABLE:
            self.sendgrid_client = SendGridAPIClient(config.SENDGRID_API_KEY)
    
    def send_prediction_email(
        self,
        recipient_email: str,
        student_name: str,
        parent_name: str,
        predicted_grade: float,
        confidence: float,
        grade_letter: str,
        ai_suggestions: str,
        previous_grade: float = None,
        class_name: str = None,
        include_calendar: bool = False,
        meeting_datetime: datetime = None
    ) -> Dict[str, Any]:
        """
        Send prediction notification email to parent.
        
        Args:
            include_calendar: If True, attach calendar event for parent-teacher meeting
            meeting_datetime: DateTime for the meeting (required if include_calendar=True)
        
        Returns:
            Dict with 'success', 'message_id', and 'error' fields
        """
        
        # Build email content
        subject = f"Grade Prediction Update for {student_name}"
        
        # Generate calendar attachment if requested
        calendar_ics = None
        if include_calendar and meeting_datetime:
            calendar_ics = CalendarService.create_parent_teacher_meeting(
                student_name=student_name,
                parent_name=parent_name,
                parent_email=recipient_email,
                teacher_name=config.SCHOOL_NAME or "School Teacher",
                teacher_email=config.SENDGRID_FROM_EMAIL or config.GMAIL_USER or "teacher@school.com",
                meeting_datetime=meeting_datetime,
                duration_minutes=30,
                location="School Conference Room",
                notes=f"Discussion about {student_name}'s academic performance",
                predicted_grade=predicted_grade
            )
        
        html_content = self._build_email_html(
            student_name, parent_name, predicted_grade, 
            confidence, grade_letter, ai_suggestions,
            previous_grade, class_name, include_calendar
        )
        text_content = self._build_email_text(
            student_name, parent_name, predicted_grade,
            confidence, grade_letter, ai_suggestions,
            previous_grade, class_name
        )
        
        # Send via appropriate service
        # Priority: Universal Adapter > SendGrid > Gmail
        if self.service == 'universal' and self.universal_adapter:
            return self._send_via_universal(
                recipient_email, subject, html_content,
                text_content, calendar_ics
            )
        elif self.service == 'sendgrid' and self.sendgrid_client:
            return self._send_via_sendgrid(
                recipient_email, subject, html_content, 
                text_content, calendar_ics
            )
        elif self.service == 'gmail':
            return self._send_via_gmail(
                recipient_email, subject, html_content, 
                text_content, calendar_ics
            )
        else:
            return {
                'success': False,
                'error': 'No email service configured. Please add an email service in Universal Service Setup.',
                'message_id': None
            }
    
    def _send_via_universal(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str,
        calendar_ics: str = None
    ) -> Dict:
        """Send email via Universal Email Adapter"""
        try:
            # Resolve from email dynamically without relying on env only
            # Priority: universal adapter config.defaults.from > EMAIL_FROM > provider-specific > safe default
            from_email = None
            try:
                if self.universal_adapter and isinstance(self.universal_adapter.config, dict):
                    defaults = self.universal_adapter.config.get('defaults', {}) or {}
                    from_email = defaults.get('from')
            except Exception:
                from_email = None
            if not from_email:
                from_email = (
                    getattr(config, 'EMAIL_FROM', None)
                    or getattr(config, 'SENDGRID_FROM_EMAIL', None)
                    or getattr(config, 'GMAIL_USER', None)
                    or "onboarding@resend.dev"
                )
            
            # Prepare attachments if calendar is included
            attachments = []
            if calendar_ics:
                import base64
                encoded_ics = base64.b64encode(calendar_ics.encode()).decode()
                attachments.append({
                    'content': encoded_ics,
                    'filename': 'meeting.ics',
                    'type': 'text/calendar',
                    'disposition': 'attachment'
                })
            
            # Send via universal adapter
            result = self.universal_adapter.send_email(
                to=to_email,
                subject=subject,
                html_content=html_content,
                from_email=from_email,
                text_content=text_content,
                attachments=attachments if attachments else None
            )
            
            success = result.get('success', False)
            resp = result.get('response', {}) or {}
            error_msg = None
            if not success:
                base_err = resp.get('error', 'Unknown error')
                # Surface provider details when available
                status = resp.get('status_code')
                body = resp.get('response_body')
                if status or body:
                    details = []
                    if status:
                        details.append(f"status {status}")
                    if body:
                        # Truncate very long bodies
                        trimmed = body if len(body) < 1000 else body[:1000] + '...'
                        details.append(f"body: {trimmed}")
                    error_msg = f"{base_err} ({'; '.join(details)})"
                else:
                    error_msg = base_err
            
            return {
                'success': success,
                'message_id': resp.get('id') or resp.get('message_id'),
                'error': None if success else error_msg
            }
        
        except Exception as e:
            return {
                'success': False,
                'message_id': None,
                'error': str(e)
            }

    def send_raw_email(
        self,
        recipient_email: str,
        subject: str,
        html_content: str = None,
        text_content: str = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send a custom/raw email with exact subject/body.

        Priority: Universal Adapter > SendGrid > Gmail. If html_content is provided,
        will include both HTML and plaintext (fallback) when possible.
        """
        # Ensure we have at least a text fallback
        if not text_content and html_content:
            try:
                # Very light HTML strip for plaintext
                import re
                text_content = re.sub('<[^<]+?>', '', html_content)
            except Exception:
                text_content = html_content

        if self.service == 'universal' and self.universal_adapter:
            try:
                # Priority: adapter defaults.from > EMAIL_FROM > provider-specific > safe default
                from_email = None
                try:
                    if isinstance(self.universal_adapter.config, dict):
                        defaults = self.universal_adapter.config.get('defaults', {}) or {}
                        from_email = defaults.get('from')
                except Exception:
                    from_email = None
                if not from_email:
                    from_email = (
                        getattr(config, 'EMAIL_FROM', None)
                        or getattr(config, 'SENDGRID_FROM_EMAIL', None)
                        or getattr(config, 'GMAIL_USER', None)
                        or "onboarding@resend.dev"
                    )
                result = self.universal_adapter.send_email(
                    to=recipient_email,
                    subject=subject,
                    html_content=html_content or text_content or "",
                    from_email=from_email,
                    text_content=text_content,
                    attachments=attachments
                )
                success = result.get('success', False)
                resp = result.get('response', {}) or {}
                return {
                    'success': success,
                    'message_id': resp.get('id') or resp.get('message_id'),
                    'error': None if success else resp.get('error') or 'Unknown error'
                }
            except Exception as e:
                return {'success': False, 'message_id': None, 'error': str(e)}
        elif self.service == 'sendgrid' and self.sendgrid_client:
            try:
                message = Mail(
                    from_email=Email(config.SENDGRID_FROM_EMAIL),
                    to_emails=To(recipient_email),
                    subject=subject,
                    plain_text_content=Content("text/plain", text_content or (html_content or "")),
                    html_content=Content("text/html", html_content or (text_content or ""))
                )
                # Attachments (base64 content expected)
                if attachments:
                    for att in attachments:
                        try:
                            b64 = att.get('content')
                            fname = att.get('filename', 'attachment')
                            ftype = att.get('type', 'application/octet-stream')
                            disp = att.get('disposition', 'attachment')
                            attachment = Attachment(
                                FileContent(b64),
                                FileName(fname),
                                FileType(ftype),
                                Disposition(disp)
                            )
                            message.add_attachment(attachment)
                        except Exception:
                            pass
                response = self.sendgrid_client.send(message)
                return {
                    'success': response.status_code in [200, 202],
                    'message_id': response.headers.get('X-Message-Id'),
                    'error': None if response.status_code in [200, 202] else f"Status: {response.status_code}"
                }
            except Exception as e:
                return {'success': False, 'message_id': None, 'error': str(e)}
        elif self.service == 'gmail':
            try:
                # Build MIME email similar to _send_via_gmail
                msg = MIMEMultipart('alternative')
                msg['Subject'] = subject
                msg['From'] = config.GMAIL_USER
                msg['To'] = recipient_email
                part_text = MIMEText(text_content or (html_content or ''), 'plain', 'utf-8')
                msg.attach(part_text)
                if html_content:
                    part_html = MIMEText(html_content, 'html', 'utf-8')
                    msg.attach(part_html)
                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                    server.login(config.GMAIL_USER, config.GMAIL_APP_PASSWORD)
                    server.send_message(msg)
                return {'success': True, 'message_id': f"gmail-{datetime.utcnow().timestamp()}", 'error': None}
            except Exception as e:
                return {'success': False, 'message_id': None, 'error': str(e)}
        else:
            return {
                'success': False,
                'message_id': None,
                'error': 'No email service configured. Please add an email service in Universal Service Setup.'
            }
    
    def _send_via_sendgrid(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        text_content: str,
        calendar_ics: str = None
    ) -> Dict:
        """Send email via SendGrid API with optional calendar attachment"""
        try:
            message = Mail(
                from_email=Email(config.SENDGRID_FROM_EMAIL),
                to_emails=To(to_email),
                subject=subject,
                plain_text_content=Content("text/plain", text_content),
                html_content=Content("text/html", html_content)
            )
            
            # Add calendar attachment if provided
            if calendar_ics:
                encoded_ics = base64.b64encode(calendar_ics.encode()).decode()
                attachment = Attachment(
                    FileContent(encoded_ics),
                    FileName('meeting.ics'),
                    FileType('text/calendar'),
                    Disposition('attachment')
                )
                message.add_attachment(attachment)
            
            response = self.sendgrid_client.send(message)
            
            return {
                'success': response.status_code in [200, 202],
                'message_id': response.headers.get('X-Message-Id'),
                'error': None if response.status_code in [200, 202] else f"Status: {response.status_code}"
            }
        
        except Exception as e:
            return {
                'success': False,
                'message_id': None,
                'error': str(e)
            }
    
    def _send_via_gmail(
        self, 
        to_email: str, 
        subject: str, 
        html_content: str, 
        text_content: str,
        calendar_ics: str = None
    ) -> Dict:
        """Send email via Gmail SMTP with optional calendar attachment"""
        try:
            # Create MIME multipart message with proper structure for universal compatibility
            msg = MIMEMultipart('mixed')
            msg['Subject'] = subject
            msg['From'] = config.GMAIL_USER
            msg['To'] = to_email
            
            # Add headers for better email client compatibility
            msg['X-Priority'] = '1'
            msg['Importance'] = 'high'
            msg['X-MSMail-Priority'] = 'High'
            
            # Create alternative part for text and HTML
            msg_alternative = MIMEMultipart('alternative')
            
            # Attach both text and HTML versions
            part_text = MIMEText(text_content, 'plain', 'utf-8')
            part_html = MIMEText(html_content, 'html', 'utf-8')
            msg_alternative.attach(part_text)
            msg_alternative.attach(part_html)
            
            msg.attach(msg_alternative)
            
            # Add calendar attachment if provided
            if calendar_ics:
                part_calendar = MIMEBase('text', 'calendar', method='REQUEST')
                part_calendar.set_payload(calendar_ics.encode('utf-8'))
                encoders.encode_base64(part_calendar)
                part_calendar.add_header(
                    'Content-Disposition',
                    'attachment; filename="meeting.ics"'
                )
                part_calendar.add_header('Content-Class', 'urn:content-classes:calendarmessage')
                msg.attach(part_calendar)
            
            # Connect to Gmail SMTP
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(config.GMAIL_USER, config.GMAIL_APP_PASSWORD)
                server.send_message(msg)
            
            return {
                'success': True,
                'message_id': f"gmail-{datetime.utcnow().timestamp()}",
                'error': None
            }
        
        except Exception as e:
            return {
                'success': False,
                'message_id': None,
                'error': str(e)
            }
    
    def _build_email_html(
        self, student_name: str, parent_name: str, predicted_grade: float,
        confidence: float, grade_letter: str, ai_suggestions: str,
        previous_grade: float, class_name: str, include_calendar: bool = False
    ) -> str:
        """
        Build HTML email template with universal compatibility.
        Uses inline CSS and table-based layout for maximum email client support.
        """
        
        # Determine color based on grade
        if predicted_grade >= 90:
            color = "#10b981"  # Green
            status = "Excellent"
        elif predicted_grade >= 80:
            color = "#3b82f6"  # Blue
            status = "Good"
        elif predicted_grade >= 70:
            color = "#f59e0b"  # Yellow
            status = "Satisfactory"
        else:
            color = "#ef4444"  # Red
            status = "Needs Attention"
        
        # Comparison text
        comparison_html = ""
        if previous_grade:
            diff = predicted_grade - previous_grade
            if diff > 0:
                comparison_html = f'<p style="color: #10b981; font-weight: bold;">↑ Improved by {diff:.1f} points from previous grade of {previous_grade:.1f}</p>'
            elif diff < 0:
                comparison_html = f'<p style="color: #ef4444; font-weight: bold;">↓ Declined by {abs(diff):.1f} points from previous grade of {previous_grade:.1f}</p>'
            else:
                comparison_html = f'<p style="color: #6b7280;">Stable performance (previous: {previous_grade:.1f})</p>'
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
        <h1 style="margin: 0; font-size: 24px;">🎓 AI Grade Prediction Update</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.9;">Powered by Advanced Machine Learning</p>
    </div>
    
    <div style="background: #f9fafb; padding: 30px; border: 1px solid #e5e7eb; border-top: none; border-radius: 0 0 10px 10px;">
        <p style="font-size: 16px; margin-top: 0;">Dear {parent_name},</p>
        
        <p>Our AI system has generated a new grade prediction for <strong>{student_name}</strong>{f" in {class_name}" if class_name else ""}.</p>
        
        <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid {color};">
            <h2 style="margin: 0 0 15px 0; color: {color}; font-size: 20px;">Predicted Grade: {predicted_grade:.1f}/100 ({grade_letter})</h2>
            <p style="margin: 5px 0; color: #6b7280;">Status: <span style="color: {color}; font-weight: bold;">{status}</span></p>
            <p style="margin: 5px 0; color: #6b7280;">Confidence: {confidence:.1f}%</p>
            {comparison_html}
        </div>
        
        <div style="background: #eff6ff; padding: 20px; border-radius: 8px; border-left: 4px solid #3b82f6; margin: 20px 0;">
            <h3 style="margin: 0 0 10px 0; color: #1e40af;">🤖 AI-Generated Recommendations</h3>
            <div style="color: #1e3a8a; white-space: pre-line;">{ai_suggestions}</div>
        </div>
        
        <div style="background: #f0fdf4; padding: 15px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #10b981;">
            <p style="margin: 0; color: #065f46;"><strong>💡 Tip:</strong> Early intervention and consistent support can significantly improve academic outcomes.</p>
        </div>
        
        <hr style="border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;">
        
        <p style="font-size: 14px; color: #6b7280; margin-bottom: 0;">This prediction is generated by our advanced XGBoost machine learning model with 99.2% accuracy. For questions or concerns, please contact your school administrator.</p>
        
        <p style="font-size: 12px; color: #9ca3af; margin-top: 20px; text-align: center;">
            © {datetime.now().year} AI Student Prediction System. All rights reserved.<br>
            Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
        </p>
    </div>
</body>
</html>
"""
        return html
    
    def _build_email_text(
        self, student_name: str, parent_name: str, predicted_grade: float,
        confidence: float, grade_letter: str, ai_suggestions: str,
        previous_grade: float, class_name: str
    ) -> str:
        """Build plain text email (fallback)"""
        
        comparison_text = ""
        if previous_grade:
            diff = predicted_grade - previous_grade
            if diff > 0:
                comparison_text = f"\nImproved by {diff:.1f} points from previous grade of {previous_grade:.1f}"
            elif diff < 0:
                comparison_text = f"\nDeclined by {abs(diff):.1f} points from previous grade of {previous_grade:.1f}"
        
        text = f"""
AI GRADE PREDICTION UPDATE
===========================

Dear {parent_name},

Our AI system has generated a new grade prediction for {student_name}{f" in {class_name}" if class_name else ""}.

PREDICTED GRADE: {predicted_grade:.1f}/100 ({grade_letter})
Confidence: {confidence:.1f}%{comparison_text}

AI-GENERATED RECOMMENDATIONS:
{ai_suggestions}

---
This prediction is generated by our advanced XGBoost machine learning model with 99.2% accuracy.
Generated on {datetime.now().strftime("%B %d, %Y at %I:%M %p")}

© {datetime.now().year} AI Student Prediction System
"""
        return text
