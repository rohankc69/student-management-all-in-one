# 🔧 Environment Variables - Complete Reference

## **ALL CONFIGURABLE VALUES**

Every single value in your system can now be controlled via environment variables. Here's the complete list:

---

## 📧 **Email Configuration**
```env
# Service provider (auto-detected from API key if not set)
EMAIL_SERVICE=resend
# Alternative: sendgrid, gmail, mailgun, sparkpost, etc.

# SendGrid (if using)
SENDGRID_API_KEY=SG.xxxxx
SENDGRID_FROM_EMAIL=noreply@school.com

# Gmail (if using)
GMAIL_USER=your-email@gmail.com
GMAIL_APP_PASSWORD=your-app-password
```

---

## 📱 **SMS/Voice Configuration**
```env
# Twilio (or any SMS provider via universal services)
TWILIO_ACCOUNT_SID=ACxxxxx
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_VOICE_ENABLED=true
```

---

## 🤖 **AI Configuration**
```env
# AI Provider (auto-detected from API key if not set)
LLM_PROVIDER=anthropic
# Alternative: openai, hugging_face, cohere, google_ai, etc.

# OpenAI (if using)
OPENAI_API_KEY=sk-xxxxx

# Anthropic (if using)
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Model selection
LLM_MODEL=gpt-4o-mini
# Alternative: claude-3-5-sonnet-20241022, gpt-4, etc.
```

---

## 🏫 **School API Configuration**
```env
# Default API type (used in configuration UI)
DEFAULT_API_TYPE=infinite_campus
# Alternative: powerschool, canvas, google_classroom, skyward, etc.
```

---

## 📞 **Call & Notification Rules**
```env
# Calling hours (24-hour format)
CALL_START_HOUR=9          # Start making calls at 9 AM
CALL_END_HOUR=18           # Stop making calls at 6 PM

# Grade thresholds
LOW_GRADE_THRESHOLD=70.0   # Grades below this trigger alerts
WARNING_GRADE_THRESHOLD=80.0  # Grades below this show warnings

# Absence rules
ABSENCE_CALL_BEFORE_HOUR=12  # Call about absences before noon

# Timezone
TIMEZONE=America/New_York
# Alternative: America/Los_Angeles, Europe/London, Asia/Tokyo, etc.
```

---

## 🔔 **Alert Toggles**
```env
# Enable/disable different alert types
ENABLE_GRADE_ALERTS=true
ENABLE_ABSENCE_ALERTS=true
ENABLE_IMPROVEMENT_ALERTS=false
```

---

## ⏰ **Scheduler Configuration**
```env
# Batch notification schedule
SCHEDULER_ENABLED=true
BATCH_SCHEDULE_HOUR=18     # Send batch notifications at 6 PM
BATCH_SCHEDULE_MINUTE=0

# Auto-fetch from school API
FETCH_INTERVAL_HOURS=24    # Fetch student data every 24 hours
```

---

## 🚦 **Rate Limiting**
```env
MAX_EMAILS_PER_HOUR=100
MAX_SMS_PER_HOUR=50
MAX_CALLS_PER_HOUR=20
```

---

## 🎯 **Feature Toggles**
```env
# Enable/disable automation features
AUTO_EMAIL_ENABLED=true
AUTO_SMS_ENABLED=false
AUTO_VOICE_ENABLED=false
AI_SUGGESTIONS_ENABLED=true
```

---

## 🗄️ **Database Configuration**
```env
DATABASE_URL=sqlite:///automation.db
# Alternative: postgresql://user:pass@localhost/dbname
```

---

## 🏢 **School Information**
```env
SCHOOL_NAME=Lincoln High School
```

---

## 📝 **Example .env File**

Create a `.env` file in your backend directory:

```env
# School Info
SCHOOL_NAME=My School

# Email Service (Resend)
EMAIL_SERVICE=resend
SENDGRID_API_KEY=re_abc123...

# AI Service (Anthropic Claude)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-abc123...
LLM_MODEL=claude-3-5-sonnet-20241022

# SMS Service (Twilio)
TWILIO_ACCOUNT_SID=ACxxxxx
TWILIO_AUTH_TOKEN=xxxxx
TWILIO_PHONE_NUMBER=+1234567890

# Call Rules (Pacific Time)
TIMEZONE=America/Los_Angeles
CALL_START_HOUR=10
CALL_END_HOUR=19
LOW_GRADE_THRESHOLD=65

# Auto-fetch every 12 hours
FETCH_INTERVAL_HOURS=12

# Enable all alerts
ENABLE_GRADE_ALERTS=true
ENABLE_ABSENCE_ALERTS=true
ENABLE_IMPROVEMENT_ALERTS=true

# Scheduler
BATCH_SCHEDULE_HOUR=17
```

---

## 🔄 **Priority Order**

The system loads values in this order:

1. **Universal Service Registry** (highest priority)
   - Services added via Universal Service Setup UI
   
2. **Environment Variables** (.env file)
   - Custom configuration via environment
   
3. **API Key Detection**
   - Automatic detection from API keys present
   
4. **Fallback** (lowest priority)
   - Graceful fallback to 'None' or safe defaults

---

## 🎯 **Quick Start**

### **Option 1: No Configuration (Auto-Detect)**
Just add services via Universal Service Setup - system auto-detects everything!

### **Option 2: Environment Variables Only**
```bash
# Set your preferred defaults
export TIMEZONE=America/Chicago
export LOW_GRADE_THRESHOLD=75
export CALL_START_HOUR=8
export CALL_END_HOUR=20
```

### **Option 3: Full Control**
Create `.env` file with all your custom values above.

---

## ✅ **Verification**

Check current configuration:
```bash
# View all loaded environment variables
curl http://localhost:5000/api/automation/configuration

# Check automation status
curl http://localhost:5000/api/automation/status
```

---

## 🚀 **Docker Support**

Perfect for containerized deployments:

```dockerfile
ENV TIMEZONE=America/New_York
ENV LOW_GRADE_THRESHOLD=70
ENV CALL_START_HOUR=9
ENV CALL_END_HOUR=18
ENV FETCH_INTERVAL_HOURS=24
```

Or pass via docker-compose:
```yaml
environment:
  - TIMEZONE=America/New_York
  - LOW_GRADE_THRESHOLD=70
  - EMAIL_SERVICE=resend
  - LLM_PROVIDER=anthropic
```

---

**EVERY VALUE IS CONFIGURABLE. ZERO HARDCODED DEFAULTS!** 🎉
