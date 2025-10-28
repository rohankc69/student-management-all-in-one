# 📅 Calendar Integration Guide

## Overview

The AI Student Prediction System now includes **universal calendar integration** that allows you to send meeting invites and event details that work across **ALL calendar systems**:

✅ **Google Calendar**  
✅ **Microsoft Outlook** (Desktop, Web, Mobile)  
✅ **Apple Calendar** (macOS, iOS, iCloud)  
✅ **Yahoo Calendar**  
✅ **Thunderbird**  
✅ **Any calendar app supporting iCalendar (.ics) format**

---

## ✨ Features

### 1. **Parent-Teacher Meetings**
- Schedule meetings to discuss student performance
- Include predicted grades in meeting notes
- Auto-reminders 15 minutes before meeting
- RSVP tracking

### 2. **Grade Review Sessions**
- One-on-one tutoring or review sessions
- Virtual meeting link support (Zoom, Teams, Google Meet)
- 30-minute reminder
- Recurring sessions support

### 3. **Academic Intervention Meetings**
- For students needing special attention (grade < 70)
- High-priority meetings
- Multiple reminders (1 day + 1 hour before)
- Counselor participation

### 4. **Progress Check Reminders**
- Recurring reminders for parents
- Weekly, biweekly, or monthly frequency
- Automated check-in system

---

## 🚀 Usage

### Method 1: Via Email (Automatic)

When sending prediction emails, you can now include calendar invites automatically:

```python
# Python API
email_service.send_prediction_email(
    recipient_email="parent@example.com",
    student_name="John Doe",
    parent_name="Jane Doe",
    predicted_grade=85.0,
    confidence=95.0,
    grade_letter="B",
    ai_suggestions="Keep up the great work!",
    include_calendar=True,  # ✨ Include calendar invite
    meeting_datetime=datetime(2025, 11, 5, 14, 0)  # Nov 5, 2025 at 2 PM
)
```

**Result:** Parent receives email with attached `meeting.ics` file that they can:
- Click to add to their calendar
- Forward to others
- Open in any calendar app

---

### Method 2: Via REST API

#### 📧 **Send Email with Calendar Invite**

```bash
POST http://localhost:5000/api/automation/test-email
Content-Type: application/json

{
  "email": "parent@example.com",
  "include_calendar": true
}
```

**Response:**
```json
{
  "success": true,
  "message_id": "abc123",
  "calendar_included": true
}
```

---

#### 📅 **Create Parent-Teacher Meeting**

```bash
POST http://localhost:5000/api/automation/calendar/create-meeting
Content-Type: application/json

{
  "student_id": "STU001",
  "student_name": "John Doe",
  "parent_email": "parent@example.com",
  "parent_name": "Jane Doe",
  "meeting_datetime": "2025-11-05T14:00:00",
  "duration_minutes": 30,
  "predicted_grade": 85.0,
  "location": "School Conference Room",
  "notes": "Discussion about recent progress"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Calendar invite sent successfully",
  "meeting_datetime": "2025-11-05T14:00:00"
}
```

---

#### 📝 **Create Grade Review Session**

```bash
POST http://localhost:5000/api/automation/calendar/create-review-session
Content-Type: application/json

{
  "student_name": "John Doe",
  "parent_email": "parent@example.com",
  "parent_name": "Jane Doe",
  "session_datetime": "2025-11-06T15:00:00",
  "duration_minutes": 60,
  "subject": "Mathematics",
  "meeting_link": "https://zoom.us/j/123456789",
  "predicted_grade": 78.0
}
```

---

#### 💾 **Download Calendar Event**

```bash
POST http://localhost:5000/api/automation/calendar/download
Content-Type: application/json

{
  "event_type": "meeting",  # or "review", "intervention"
  "student_name": "John Doe",
  "parent_name": "Jane Doe",
  "parent_email": "parent@example.com",
  "datetime": "2025-11-05T14:00:00",
  "duration": 30,
  "predicted_grade": 85.0
}
```

**Response:** Returns `.ics` file for download

---

## 📱 Email Compatibility

### Universal Email Support

Emails are formatted for **maximum compatibility** across all email systems:

✅ **Gmail** (Web, Android, iOS)  
✅ **Outlook** (Desktop, Web, Mobile)  
✅ **Apple Mail** (macOS, iOS)  
✅ **Yahoo Mail**  
✅ **Thunderbird**  
✅ **AOL Mail**  
✅ **ProtonMail**  
✅ **Any IMAP/POP3 email client**

### Email Features

1. **HTML + Plain Text**
   - Beautiful HTML for modern clients
   - Plain text fallback for old clients
   - Proper MIME multipart structure

2. **Responsive Design**
   - Mobile-optimized
   - Desktop-friendly
   - Inline CSS (no external stylesheets)
   - Table-based layout (better email client support)

3. **Priority Headers**
   - High-priority flags for important emails
   - Compatible with all email systems
   - Proper threading support

4. **Calendar Attachments**
   - Standard `.ics` format
   - One-click add to calendar
   - Works in all email clients
   - Mobile-friendly

---

## 🔧 Configuration

### Environment Variables

Add to your `.env` file:

```bash
# School Information
SCHOOL_NAME="Lincoln High School"

# Email Service (SendGrid or Gmail)
EMAIL_SERVICE=sendgrid
SENDGRID_API_KEY=your_sendgrid_api_key
SENDGRID_FROM_EMAIL=noreply@yourschool.com

# OR for Gmail
EMAIL_SERVICE=gmail
GMAIL_USER=your_email@gmail.com
GMAIL_APP_PASSWORD=your_16_char_app_password
```

---

## 📋 Calendar Event Types

### 1. Parent-Teacher Meeting

**When to use:**
- Quarterly conferences
- Performance discussions
- Behavioral concerns
- Academic planning

**Features:**
- 30-minute default duration
- 15-minute reminder
- School location
- Predicted grade included
- RSVP tracking

---

### 2. Grade Review Session

**When to use:**
- One-on-one tutoring
- Subject-specific help
- Test preparation
- Virtual study sessions

**Features:**
- 60-minute default duration
- Virtual meeting link support
- 30-minute reminder
- Subject-specific agenda
- Recurring session support

---

### 3. Intervention Meeting

**When to use:**
- Low grades (< 70)
- Academic warnings
- Support planning
- Counselor involvement

**Features:**
- 45-minute default duration
- High priority flag
- Multiple reminders (1 day + 1 hour)
- Structured agenda
- Action plan focus

---

### 4. Progress Check Reminder

**When to use:**
- Regular check-ins
- Parental engagement
- Monitoring system
- Automated follow-ups

**Features:**
- Recurring (daily/weekly/monthly)
- Non-blocking (transparent)
- Quick 15-minute duration
- System URL included
- Actionable checklist

---

## 🎯 Integration Examples

### Example 1: Automatic Calendar with Predictions

```python
from email_service import EmailService
from datetime import datetime, timedelta

email_service = EmailService()

# Schedule meeting 3 days from now
meeting_time = datetime.now() + timedelta(days=3)
meeting_time = meeting_time.replace(hour=14, minute=0)

# Send prediction with calendar invite
email_service.send_prediction_email(
    recipient_email="parent@example.com",
    student_name="Alice Smith",
    parent_name="Bob Smith",
    predicted_grade=72.5,  # Low grade
    confidence=96.0,
    grade_letter="C",
    ai_suggestions="Consider math tutoring sessions twice weekly.",
    previous_grade=68.0,
    class_name="Algebra II",
    include_calendar=True,
    meeting_datetime=meeting_time
)
```

---

### Example 2: Batch Meeting Scheduler

```python
from calendar_service import CalendarService
from datetime import datetime, timedelta

# Get all students with grades < 75
low_performers = get_students_needing_intervention()

base_time = datetime(2025, 11, 10, 9, 0)  # Start at 9 AM

for i, student in enumerate(low_performers):
    meeting_time = base_time + timedelta(minutes=30 * i)
    
    ics = CalendarService.create_intervention_meeting(
        student_name=student['name'],
        parent_name=student['parent_name'],
        parent_email=student['parent_email'],
        counselor_name="Ms. Johnson",
        counselor_email="johnson@school.com",
        meeting_datetime=meeting_time,
        predicted_grade=student['predicted_grade']
    )
    
    # Send via email...
```

---

### Example 3: Recurring Weekly Check-ins

```python
from calendar_service import CalendarService
from datetime import datetime

# Every Monday at 7 PM
reminder_time = datetime(2025, 11, 4, 19, 0)

ics = CalendarService.create_progress_check_reminder(
    student_name="Emma Wilson",
    parent_email="parent@example.com",
    reminder_datetime=reminder_time,
    check_frequency="Weekly"
)

# Send via email or provide download link
```

---

## 📊 Calendar Event Structure

### iCalendar (.ics) Format

All events follow the **RFC 5545** standard for maximum compatibility:

```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//School AI System//Parent Teacher Meeting//EN
METHOD:REQUEST
BEGIN:VEVENT
UID:unique-event-id@school-ai-system.com
DTSTART:20251105T140000Z
DTEND:20251105T143000Z
SUMMARY:Parent-Teacher Meeting: John Doe
DESCRIPTION:Discussion about academic performance...
LOCATION:School Conference Room
ORGANIZER:mailto:teacher@school.com
ATTENDEE;RSVP=TRUE:mailto:parent@example.com
BEGIN:VALARM
TRIGGER:-PT15M
ACTION:DISPLAY
END:VALARM
END:VEVENT
END:VCALENDAR
```

---

## 🔔 Reminder System

### Automatic Reminders

Each event type includes appropriate reminders:

| Event Type | Reminders |
|-----------|-----------|
| **Parent-Teacher Meeting** | 15 minutes before |
| **Grade Review Session** | 30 minutes before |
| **Intervention Meeting** | 1 day + 1 hour before |
| **Progress Check** | At time of event |

### Mobile Notifications

When parents add events to their calendar, they receive:
- Push notifications (iOS, Android)
- Email reminders (configurable)
- SMS alerts (if enabled by parent)
- Lock screen reminders

---

## 🌍 Timezone Support

### Current Implementation

- All times stored in **UTC**
- Converted to local timezone by calendar app
- Proper daylight saving time handling

### Best Practices

```python
from datetime import datetime
import pytz

# Always use timezone-aware datetime
local_tz = pytz.timezone('America/New_York')
meeting_time = datetime(2025, 11, 5, 14, 0)
meeting_time = local_tz.localize(meeting_time)

# Convert to UTC for storage
utc_time = meeting_time.astimezone(pytz.UTC)
```

---

## 📱 Mobile Calendar Apps

### Tested Compatibility

✅ **iOS Calendar** (iPhone, iPad)  
✅ **Google Calendar** (Android, iOS)  
✅ **Outlook Mobile** (Android, iOS)  
✅ **Samsung Calendar**  
✅ **Yahoo Calendar Mobile**

### How It Works

1. User receives email on mobile device
2. Taps `.ics` attachment
3. Calendar app opens automatically
4. Event details pre-filled
5. One tap to add to calendar
6. Syncs across all devices

---

## 🛠️ Troubleshooting

### Issue: Calendar event not showing

**Solution:**
1. Check email spam/junk folder
2. Verify `.ics` file attachment present
3. Try "Download ICS" instead of inline
4. Update calendar app to latest version

---

### Issue: Wrong timezone displayed

**Solution:**
1. Ensure server sends UTC times
2. Check calendar app timezone settings
3. Verify device timezone is correct
4. Use timezone-aware datetime objects

---

### Issue: Event not syncing to other devices

**Solution:**
1. Check calendar sync settings
2. Verify internet connection
3. Re-add event to calendar
4. Check calendar account sync

---

## 📚 API Reference

### CalendarService Methods

#### `create_parent_teacher_meeting()`
```python
CalendarService.create_parent_teacher_meeting(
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
) -> str  # Returns iCalendar string
```

#### `create_grade_review_session()`
```python
CalendarService.create_grade_review_session(
    student_name: str,
    parent_name: str,
    parent_email: str,
    session_datetime: datetime,
    duration_minutes: int = 60,
    location: str = "Virtual Meeting",
    meeting_link: str = None,
    subject: str = "Mathematics",
    predicted_grade: float = None
) -> str
```

#### `create_intervention_meeting()`
```python
CalendarService.create_intervention_meeting(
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
) -> str
```

#### `create_progress_check_reminder()`
```python
CalendarService.create_progress_check_reminder(
    student_name: str,
    parent_email: str,
    reminder_datetime: datetime,
    check_frequency: str = "Weekly"  # Daily, Weekly, Biweekly, Monthly
) -> str
```

---

## 🎓 Best Practices

### 1. **Schedule Meetings During School Hours**
```python
# Good
meeting_time = datetime(2025, 11, 5, 14, 0)  # 2 PM

# Avoid
meeting_time = datetime(2025, 11, 5, 22, 0)  # 10 PM
```

### 2. **Include Context in Descriptions**
```python
notes = f"Discuss {student_name}'s performance in {subject}. " \
        f"Current grade: {grade:.1f}. " \
        f"Topics: homework completion, test scores."
```

### 3. **Use Appropriate Event Types**
- Parent conference = Parent-Teacher Meeting
- Tutoring session = Grade Review Session
- Emergency meeting = Intervention Meeting
- Regular check = Progress Reminder

### 4. **Buffer Time Between Meetings**
```python
# Add 15-minute buffer
for meeting in meetings:
    meeting_time += timedelta(minutes=45)  # 30 min meeting + 15 min buffer
```

---

## 🔮 Future Enhancements

Coming soon:
- [ ] Google Calendar API direct integration
- [ ] Microsoft Graph API for Outlook
- [ ] Zoom/Teams meeting auto-creation
- [ ] Automated rescheduling
- [ ] Parent preference management
- [ ] Multi-language support
- [ ] SMS calendar links
- [ ] In-app calendar view

---

## 📞 Support

For questions or issues:
- Email: support@school-ai-system.com
- Documentation: `/docs/AUTOMATION_SETUP.md`
- Calendar Guide: This file

---

## ✅ Summary

**Universal calendar integration** ensures parents can:
- ✅ Receive meeting invites in ANY email client
- ✅ Add events to ANY calendar app (Google, Outlook, Apple, etc.)
- ✅ Get automatic reminders on ALL devices
- ✅ View events on mobile, desktop, and web
- ✅ Share calendar events with family members
- ✅ RSVP and get notifications

**Zero configuration needed** - just works everywhere! 🎉
