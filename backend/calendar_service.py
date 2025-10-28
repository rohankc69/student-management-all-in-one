"""
CALENDAR INTEGRATION SERVICE
=============================
Create and send calendar events (iCalendar format) compatible with:
- Google Calendar
- Microsoft Outlook
- Apple Calendar
- Yahoo Calendar
- Any calendar system supporting .ics files
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import uuid


class CalendarService:
    """Generate iCalendar (.ics) events for universal calendar compatibility"""
    
    @staticmethod
    def create_parent_teacher_meeting(
        student_name: str,
        parent_name: str,
        parent_email: str,
        teacher_name: str,
        teacher_email: str,
        meeting_datetime: datetime,
        duration_minutes: int = 30,
        location: str = "School Conference Room",
        notes: str = "",
        predicted_grade: float = None
    ) -> str:
        """
        Create iCalendar event for parent-teacher meeting.
        
        Returns:
            str: iCalendar (.ics) formatted string
        """
        
        # Generate unique event ID
        event_uid = f"{uuid.uuid4()}@school-ai-system.com"
        
        # Calculate end time
        end_datetime = meeting_datetime + timedelta(minutes=duration_minutes)
        
        # Format datetime for iCalendar (UTC)
        def format_dt(dt):
            return dt.strftime('%Y%m%dT%H%M%SZ')
        
        # Build meeting description
        description = f"Parent-Teacher Meeting for {student_name}\\n\\n"
        if predicted_grade:
            description += f"Current Predicted Grade: {predicted_grade:.1f}/100\\n\\n"
        if notes:
            description += f"Notes:\\n{notes}\\n\\n"
        description += f"This meeting was scheduled by the AI Student Prediction System.\\n"
        description += "Please arrive 5 minutes early."
        
        # Build iCalendar content
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//School AI System//Parent Teacher Meeting//EN
CALSCALE:GREGORIAN
METHOD:REQUEST
BEGIN:VEVENT
UID:{event_uid}
DTSTAMP:{format_dt(datetime.utcnow())}
DTSTART:{format_dt(meeting_datetime)}
DTEND:{format_dt(end_datetime)}
SUMMARY:Parent-Teacher Meeting: {student_name}
DESCRIPTION:{description}
LOCATION:{location}
STATUS:CONFIRMED
SEQUENCE:0
ORGANIZER;CN={teacher_name}:mailto:{teacher_email}
ATTENDEE;CN={parent_name};ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:mailto:{parent_email}
ATTENDEE;CN={teacher_name};ROLE=REQ-PARTICIPANT;PARTSTAT=ACCEPTED:mailto:{teacher_email}
BEGIN:VALARM
TRIGGER:-PT15M
DESCRIPTION:Reminder: Parent-Teacher Meeting in 15 minutes
ACTION:DISPLAY
END:VALARM
END:VEVENT
END:VCALENDAR"""
        
        return ics_content
    
    @staticmethod
    def create_grade_review_session(
        student_name: str,
        parent_name: str,
        parent_email: str,
        session_datetime: datetime,
        duration_minutes: int = 60,
        location: str = "Virtual Meeting (Link in email)",
        meeting_link: str = None,
        subject: str = "Mathematics",
        predicted_grade: float = None
    ) -> str:
        """
        Create iCalendar event for grade review/tutoring session.
        
        Returns:
            str: iCalendar (.ics) formatted string
        """
        
        event_uid = f"{uuid.uuid4()}@school-ai-system.com"
        end_datetime = session_datetime + timedelta(minutes=duration_minutes)
        
        def format_dt(dt):
            return dt.strftime('%Y%m%dT%H%M%SZ')
        
        description = f"Grade Review Session for {student_name}\\n"
        description += f"Subject: {subject}\\n"
        if predicted_grade:
            description += f"Current Grade: {predicted_grade:.1f}/100\\n"
        description += "\\n"
        if meeting_link:
            description += f"Meeting Link: {meeting_link}\\n"
        description += "\\nTopics to Review:\\n"
        description += "- Recent assignments and quizzes\\n"
        description += "- Areas for improvement\\n"
        description += "- Study strategies\\n"
        
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//School AI System//Grade Review Session//EN
CALSCALE:GREGORIAN
METHOD:REQUEST
BEGIN:VEVENT
UID:{event_uid}
DTSTAMP:{format_dt(datetime.utcnow())}
DTSTART:{format_dt(session_datetime)}
DTEND:{format_dt(end_datetime)}
SUMMARY:Grade Review: {student_name} - {subject}
DESCRIPTION:{description}
LOCATION:{location}
STATUS:CONFIRMED
SEQUENCE:0
ORGANIZER;CN=School AI System:mailto:noreply@school-ai-system.com
ATTENDEE;CN={parent_name};ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:mailto:{parent_email}
BEGIN:VALARM
TRIGGER:-PT30M
DESCRIPTION:Grade Review Session in 30 minutes
ACTION:DISPLAY
END:VALARM
END:VEVENT
END:VCALENDAR"""
        
        return ics_content
    
    @staticmethod
    def create_intervention_meeting(
        student_name: str,
        parent_name: str,
        parent_email: str,
        counselor_name: str,
        counselor_email: str,
        meeting_datetime: datetime,
        duration_minutes: int = 45,
        location: str = "Counselor's Office",
        reason: str = "Academic Performance Review",
        predicted_grade: float = None
    ) -> str:
        """
        Create iCalendar event for academic intervention meeting.
        
        Returns:
            str: iCalendar (.ics) formatted string
        """
        
        event_uid = f"{uuid.uuid4()}@school-ai-system.com"
        end_datetime = meeting_datetime + timedelta(minutes=duration_minutes)
        
        def format_dt(dt):
            return dt.strftime('%Y%m%dT%H%M%SZ')
        
        description = f"Academic Intervention Meeting\\n"
        description += f"Student: {student_name}\\n"
        description += f"Reason: {reason}\\n"
        if predicted_grade and predicted_grade < 70:
            description += f"\\n⚠ Current Grade: {predicted_grade:.1f}/100 (Needs Attention)\\n"
        description += f"\\nAttendees:\\n"
        description += f"- {parent_name} (Parent/Guardian)\\n"
        description += f"- {counselor_name} (School Counselor)\\n"
        description += f"\\nAgenda:\\n"
        description += "1. Review current academic performance\\n"
        description += "2. Discuss challenges and concerns\\n"
        description += "3. Create action plan for improvement\\n"
        description += "4. Schedule follow-up meeting\\n"
        
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//School AI System//Intervention Meeting//EN
CALSCALE:GREGORIAN
METHOD:REQUEST
BEGIN:VEVENT
UID:{event_uid}
DTSTAMP:{format_dt(datetime.utcnow())}
DTSTART:{format_dt(meeting_datetime)}
DTEND:{format_dt(end_datetime)}
SUMMARY:Intervention Meeting: {student_name}
DESCRIPTION:{description}
LOCATION:{location}
STATUS:CONFIRMED
PRIORITY:5
SEQUENCE:0
ORGANIZER;CN={counselor_name}:mailto:{counselor_email}
ATTENDEE;CN={parent_name};ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:mailto:{parent_email}
ATTENDEE;CN={counselor_name};ROLE=REQ-PARTICIPANT;PARTSTAT=ACCEPTED:mailto:{counselor_email}
BEGIN:VALARM
TRIGGER:-PT1H
DESCRIPTION:Important: Intervention Meeting in 1 hour
ACTION:DISPLAY
END:VALARM
BEGIN:VALARM
TRIGGER:-PT1D
DESCRIPTION:Reminder: Intervention Meeting tomorrow
ACTION:DISPLAY
END:VALARM
END:VEVENT
END:VCALENDAR"""
        
        return ics_content
    
    @staticmethod
    def create_progress_check_reminder(
        student_name: str,
        parent_email: str,
        reminder_datetime: datetime,
        check_frequency: str = "Weekly"
    ) -> str:
        """
        Create recurring reminder to check student progress.
        
        Returns:
            str: iCalendar (.ics) formatted string
        """
        
        event_uid = f"{uuid.uuid4()}@school-ai-system.com"
        
        def format_dt(dt):
            return dt.strftime('%Y%m%dT%H%M%SZ')
        
        # Recurrence rule
        freq_map = {
            "Daily": "DAILY",
            "Weekly": "WEEKLY",
            "Biweekly": "WEEKLY;INTERVAL=2",
            "Monthly": "MONTHLY"
        }
        rrule = f"FREQ={freq_map.get(check_frequency, 'WEEKLY')}"
        
        description = f"Check {student_name}'s academic progress\\n\\n"
        description += "Suggested actions:\\n"
        description += "1. Log into the AI Prediction System\\n"
        description += "2. Review latest grade predictions\\n"
        description += "3. Check AI-generated recommendations\\n"
        description += "4. Discuss progress with your student\\n"
        description += "\\nSystem URL: http://school-ai-system.com"
        
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//School AI System//Progress Reminder//EN
CALSCALE:GREGORIAN
METHOD:REQUEST
BEGIN:VEVENT
UID:{event_uid}
DTSTAMP:{format_dt(datetime.utcnow())}
DTSTART:{format_dt(reminder_datetime)}
DURATION:PT15M
SUMMARY:Check {student_name}'s Academic Progress
DESCRIPTION:{description}
STATUS:CONFIRMED
SEQUENCE:0
RRULE:{rrule}
TRANSP:TRANSPARENT
BEGIN:VALARM
TRIGGER:PT0M
DESCRIPTION:Time to check {student_name}'s progress
ACTION:DISPLAY
END:VALARM
END:VEVENT
END:VCALENDAR"""
        
        return ics_content


class UniversalEmailFormatter:
    """
    Format emails for universal compatibility across all email systems:
    - Gmail, Outlook, Yahoo, Apple Mail, Thunderbird, etc.
    - Mobile email clients (iOS Mail, Android Gmail, etc.)
    - Webmail interfaces
    """
    
    @staticmethod
    def create_mime_multipart(
        html_content: str,
        text_content: str,
        attachments: list = None
    ) -> Dict[str, Any]:
        """
        Create properly formatted MIME multipart message.
        
        Returns:
            Dict with 'html', 'text', and 'attachments' keys
        """
        
        return {
            'html': html_content,
            'text': text_content,
            'attachments': attachments or []
        }
    
    @staticmethod
    def sanitize_html(html: str) -> str:
        """
        Sanitize HTML for maximum email client compatibility.
        - Inline CSS (no external stylesheets)
        - No JavaScript
        - Use tables for layout (better email client support)
        - Absolute URLs for images
        """
        
        # Already inline CSS, but ensure no problematic elements
        safe_html = html.replace('<script>', '').replace('</script>', '')
        safe_html = safe_html.replace('javascript:', '')
        
        return safe_html
    
    @staticmethod
    def create_universal_email_with_calendar(
        recipient_email: str,
        subject: str,
        html_body: str,
        text_body: str,
        calendar_ics: str = None,
        calendar_filename: str = "event.ics"
    ) -> Dict[str, Any]:
        """
        Create email package with optional calendar attachment.
        
        Returns:
            Dict ready to send via any email service
        """
        
        attachments = []
        
        # Add calendar attachment if provided
        if calendar_ics:
            attachments.append({
                'filename': calendar_filename,
                'content': calendar_ics,
                'content_type': 'text/calendar; method=REQUEST',
                'disposition': 'attachment'
            })
        
        return {
            'to': recipient_email,
            'subject': subject,
            'html': UniversalEmailFormatter.sanitize_html(html_body),
            'text': text_body,
            'attachments': attachments,
            'headers': {
                'X-Priority': '1',  # High priority
                'Importance': 'high',  # For Outlook
                'X-MSMail-Priority': 'High',  # For Microsoft mail clients
                'Content-Language': 'en-US'
            }
        }
