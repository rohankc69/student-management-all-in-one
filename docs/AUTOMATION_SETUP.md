# 🚀 Automation System Setup Guide

## Overview

The AI Student Prediction System now includes a **complete automation layer** that automatically notifies parents about their student's grade predictions via:

✅ **Email** (SendGrid or Gmail)  
✅ **SMS** (Twilio)  
✅ **Voice Calls** (Twilio)  
✅ **AI-Generated Suggestions** (OpenAI GPT or Anthropic Claude)  
✅ **Scheduled Batch Processing** (APScheduler)  
✅ **Communication Logging** (SQL Database)

---

## 📦 Installation

### Step 1: Install Python Dependencies

```bash
cd backend
pip install -r requirements_automation.txt
```

This installs:
- SendGrid (email)
- Twilio (SMS + voice)
- OpenAI & Anthropic (AI suggestions)
- SQLAlchemy (database)
- APScheduler (scheduling)
- python-dotenv (environment variables)

### Step 2: Create Environment File

Copy the example file:
```bash
cp ../.env.example ../.env
```

Edit `.env` with your API keys:

```env
# Email (choose one)
EMAIL_SERVICE=sendgrid
SENDGRID_API_KEY=SG.your_key_here
SENDGRID_FROM_EMAIL=noreply@yourschool.com

# OR Gmail
EMAIL_SERVICE=gmail
GMAIL_USER=youremail@gmail.com
GMAIL_APP_PASSWORD=your_16_char_password

# Twilio (SMS + Voice)
TWILIO_ACCOUNT_SID=ACxxxxx
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890

# AI Suggestions (choose one)
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-xxxxx
LLM_MODEL=gpt-4o-mini

# OR Anthropic
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-xxxxx
LLM_MODEL=claude-3-5-sonnet-20241022
```

---

## 🔑 Getting API Keys

### SendGrid (Email)

1. Go to [SendGrid](https://sendgrid.com/)
2. Create free account (100 emails/day free)
3. Settings → API Keys → Create API Key
4. Copy key to `.env`
5. Verify sender email address

### Gmail (Alternative Email)

1. Go to [Google Account](https://myaccount.google.com/)
2. Security → 2-Step Verification (enable it)
3. Security → App Passwords → Generate
4. Copy 16-character password to `.env`

### Twilio (SMS + Voice)

1. Go to [Twilio](https://www.twilio.com/)
2. Create free trial account ($15 credit)
3. Get phone number (Console → Phone Numbers)
4. Copy Account SID, Auth Token, and Phone Number to `.env`
5. Verify recipient phone numbers in trial mode

### OpenAI (AI Suggestions)

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. API Keys → Create New Key
3. Copy key to `.env`
4. Recommended model: `gpt-4o-mini` (cheap + fast)

### Anthropic Claude (Alternative AI)

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. API Keys → Create Key
3. Copy to `.env`
4. Recommended model: `claude-3-5-sonnet-20241022`

---

## 🗄️ Database Setup

The system uses **SQLite** by default (no setup required). For production, use PostgreSQL:

### PostgreSQL Setup (Optional)

```bash
# Install PostgreSQL
# Then create database:
createdb school_ai

# Update .env:
DATABASE_URL=postgresql://username:password@localhost:5432/school_ai

# Install Python PostgreSQL driver:
pip install psycopg2-binary
```

---

## 🚀 Running the System

### Start Backend with Automation

```bash
cd backend
python dashboard_app_fixed.py
```

You should see:
```
INFO:xgboost_model:Model loaded from ...
✓ Loaded pre-trained XGBoost model
✓ Automation database initialized
✓ Twilio client initialized
✓ Automation scheduler started
Flask server starting...
* Running on http://127.0.0.1:5000
```

### Start Frontend

```bash
cd frontend
npm run dev
```

### Access Automation Dashboard

Open: **http://localhost:3000/automation**

---

## 🎯 Usage

### 1. Add Parent Contacts

**Via API:**
```bash
curl -X POST http://localhost:5000/api/automation/parents \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STU001",
    "student_name": "John Doe",
    "parent_name": "Jane Doe",
    "email": "jane.doe@email.com",
    "phone": "+1234567890",
    "preferred_contact": "email",
    "class_id": "MATH101",
    "automation_enabled": true
  }'
```

**Via React Dashboard:**
- Navigate to Automation → Parents tab
- Click "Add Parent" button
- Fill in form and submit

### 2. Configure Settings

**Via React Dashboard:**
- Go to Automation → Settings tab
- Enable/disable channels (Email, SMS, Voice)
- Set grade thresholds
- Configure batch schedule
- Click "Save Settings"

### 3. Trigger Automatic Notification

When you make a prediction, automation triggers automatically:

```python
# In your prediction code:
result = predictor.predict_single(student_data)

# Trigger automation
from automation_orchestrator import orchestrator
notification_result = orchestrator.trigger_notification(
    student_id='STU001',
    student_name='John Doe',
    predicted_grade=result['predicted_grade'],
    confidence=result['confidence'],
    grade_letter=result['grade_letter'],
    feature_impact=result['feature_impact'],
    previous_grade=88.0,
    class_id='MATH101',
    triggered_by='auto'
)
```

### 4. Manual Test

**Test Email:**
```bash
curl -X POST http://localhost:5000/api/automation/test-email \
  -H "Content-Type: application/json" \
  -d '{"email": "your@email.com"}'
```

---

## 📊 Features

### Email Notifications

- Beautiful HTML templates with color-coded grades
- Responsive design for mobile
- Includes AI-generated suggestions
- Grade comparison with previous performance
- Plain text fallback for all email clients

**Example Email:**
```
Subject: Grade Prediction Update for John Doe

AI GRADE PREDICTION UPDATE
===========================

Dear Jane Doe,

Our AI system has generated a new grade prediction for John Doe in Mathematics.

PREDICTED GRADE: 85.0/100 (B)
Confidence: 95.3%
↑ Improved by 3.0 points from previous grade of 82.0

AI-GENERATED RECOMMENDATIONS:
John is performing well and showing improvement. To maintain this 
progress, consider these strategies:

1. Continue current study schedule - it's working!
2. Focus on quiz preparation in advance
3. Maintain excellent attendance record
4. Consider tutoring for challenging topics

Keep up the excellent work!
```

### SMS Notifications

Short, concise messages (160 chars):
```
🎓 Grade Update for John Doe: Predicted 85/100 (B). 
Check email for details. - School AI System
```

### Voice Calls

Automated text-to-speech calls with personalized message:
```
"Hello, this is an automated message from your school's AI 
prediction system. We're pleased to inform you that John Doe 
has a predicted grade of 85 out of 100, which is a letter 
grade of B. Keep up the excellent work! For detailed 
recommendations, please check the email we sent. Thank you!"
```

### AI Suggestions

Powered by GPT-4 or Claude, generates:
- Performance assessment
- 3-4 actionable recommendations
- Positive encouragement
- Specific advice based on feature analysis

Example:
```
John is demonstrating solid academic progress with an 85/100 
prediction. His attendance (94%) and assignment completion (92%) 
are strong foundations. To reach the next level:

1. Increase study time to 12-15 hours/week (currently 10)
2. Review previous quiz mistakes before new assessments
3. Join after-school tutoring for advanced topics
4. Participate more actively in class discussions

With these adjustments, John could reach A-level performance!
```

---

## ⏰ Scheduled Batch Processing

The system can automatically send notifications daily:

### How It Works

1. **Scheduler runs daily** at configured time (default: 6 PM)
2. **Fetches all students** in enabled classes
3. **Gets latest predictions** for each student
4. **Sends notifications** to parents automatically
5. **Logs all communications** to database

### Configuration

In `.env`:
```env
SCHEDULER_ENABLED=true
BATCH_SCHEDULE_HOUR=18  # 6 PM
BATCH_SCHEDULE_MINUTE=0
```

Or via API:
```bash
curl -X POST http://localhost:5000/api/automation/settings \
  -H "Content-Type: application/json" \
  -d '{
    "batch_enabled": true,
    "batch_hour": 18,
    "batch_minute": 0
  }'
```

---

## 📈 Monitoring

### View Communication Logs

**Via React Dashboard:**
- Go to Automation → Communication Logs tab
- See all sent emails, SMS, and calls
- Filter by student, date, or type
- Check delivery status and errors

**Via API:**
```bash
# All logs
curl http://localhost:5000/api/automation/logs

# Filter by student
curl "http://localhost:5000/api/automation/logs?student_id=STU001"

# Filter by type
curl "http://localhost:5000/api/automation/logs?type=email"
```

### Check System Status

```bash
curl http://localhost:5000/api/automation/status
```

Returns:
```json
{
  "config": {
    "email_configured": true,
    "sms_configured": true,
    "voice_configured": true,
    "ai_configured": true,
    "features": {
      "auto_email": true,
      "auto_sms": false,
      "auto_voice": false
    }
  },
  "scheduler": {
    "running": true,
    "jobs": [...]
  },
  "validation": {
    "email": true,
    "sms": true,
    "voice": true,
    "ai_suggestions": true
  }
}
```

---

## 🛡️ Security Best Practices

### Environment Variables

✅ **DO:** Store API keys in `.env` file  
✅ **DO:** Add `.env` to `.gitignore`  
❌ **DON'T:** Commit API keys to version control  
❌ **DON'T:** Hardcode credentials in code

### Rate Limiting

Configure in `.env`:
```env
MAX_EMAILS_PER_HOUR=100
MAX_SMS_PER_HOUR=50
MAX_CALLS_PER_HOUR=20
```

### HTTPS

For production:
```python
# Use HTTPS for API connections
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
```

---

## 💰 Cost Estimates

### Free Tier Limits

- **SendGrid:** 100 emails/day (free forever)
- **Twilio:** $15 trial credit
  - SMS: $0.0079/message
  - Voice: $0.013/minute
- **OpenAI GPT-4o-mini:** $0.15/1M input tokens (~1,000 suggestions = $0.30)
- **Anthropic Claude Sonnet:** $3/1M input tokens

### Example Monthly Cost (1000 students)

- **Email-only:** FREE (SendGrid)
- **Email + SMS alerts:** ~$8/month
- **Email + SMS + AI:** ~$10/month
- **All features + voice:** ~$25/month

---

## 🔧 Troubleshooting

### Email Not Sending

**Check:**
1. API key is correct in `.env`
2. Sender email is verified (SendGrid)
3. App password is 16 characters (Gmail)
4. Check logs: `tail -f backend/app.log`

**Test:**
```bash
curl -X POST http://localhost:5000/api/automation/test-email \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'
```

### SMS Failing

**Common Issues:**
- Phone numbers must be in E.164 format: `+1234567890`
- Trial accounts can only send to verified numbers
- Check Twilio console for error codes

### AI Suggestions Not Generating

**Check:**
1. `AI_SUGGESTIONS_ENABLED=true` in `.env`
2. API key is valid
3. Model name is correct
4. Check OpenAI/Anthropic billing status

### Scheduler Not Running

**Check:**
1. `SCHEDULER_ENABLED=true` in `.env`
2. Backend logs show "✓ Automation scheduler started"
3. Check status: `curl http://localhost:5000/api/automation/status`

---

## 📚 API Reference

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/automation/status` | GET | Get system status |
| `/api/automation/settings` | GET/POST | Get/update settings |
| `/api/automation/parents` | GET/POST | List/add parent contacts |
| `/api/automation/parents/<id>` | PUT/DELETE | Update/delete parent |
| `/api/automation/logs` | GET | Get communication logs |
| `/api/automation/trigger` | POST | Manually trigger notification |
| `/api/automation/test-email` | POST | Test email sending |

---

## 🎓 Example Workflow

### Complete Automation Flow

```python
# 1. Add parent contact
import requests

response = requests.post('http://localhost:5000/api/automation/parents', json={
    'student_id': 'STU001',
    'student_name': 'John Doe',
    'parent_name': 'Jane Doe',
    'email': 'jane@email.com',
    'phone': '+1234567890',
    'class_id': 'MATH101'
})

# 2. Make prediction
prediction_data = {
    'attendance_rate': 95.0,
    'study_hours_per_week': 12.0,
    'previous_grade': 82.0,
    # ... other features
}

prediction = requests.post('http://localhost:5000/api/predict-single', 
                           json=prediction_data).json()

# 3. Trigger automation (happens automatically in integrated system)
notification = requests.post('http://localhost:5000/api/automation/trigger', json={
    'student_id': 'STU001',
    'student_name': 'John Doe',
    'predicted_grade': prediction['predicted_grade'],
    'confidence': prediction['confidence'],
    'grade_letter': prediction['grade_letter'],
    'feature_impact': prediction['feature_impact'],
    'class_id': 'MATH101',
    'previous_grade': 82.0
}).json()

print(f"Notifications sent: {notification['notifications_sent']}")
print(f"Email: {notification['email']['sent']}")
print(f"SMS: {notification['sms']['sent']}")
```

---

## 🚀 Next Steps

1. **Configure API Keys:** Add all credentials to `.env`
2. **Test Email:** Send test email to verify configuration
3. **Add Parent Contacts:** Import parent data via API or CSV
4. **Configure Settings:** Set thresholds and preferences in dashboard
5. **Enable Automation:** Make predictions and watch notifications flow!

---

## 📞 Support

Need help? 
- Check logs: `backend/app.log`
- Review API documentation above
- Test individual services using test endpoints
- Verify API keys are active

---

**Automation system is ready! 🎉**

Your AI prediction system now automatically notifies parents with intelligent, personalized messages powered by advanced ML and LLM technology.
