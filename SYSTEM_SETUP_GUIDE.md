# System Setup & Configuration Guide

## 🎯 Overview

The **System Setup** page provides a comprehensive interface to configure all services needed for automated student monitoring and parent notifications.

## 🔗 Access the Setup Page

**URL:** http://localhost:3000/setup

Navigate to **"System Setup"** in the sidebar menu (gear icon).

---

## 📧 Email Service Configuration

### Option 1: SendGrid (Recommended for Production)
1. **Get SendGrid API Key:**
   - Sign up at https://sendgrid.com
   - Go to Settings → API Keys
   - Create a new API key with "Mail Send" permission
   
2. **Configure in Setup Page:**
   - Provider: Select "SendGrid"
   - API Key: Paste your SendGrid API key
   - From Email: Enter your verified sender email (e.g., noreply@yourschool.com)
   - Click "Test Email Service" to verify

### Option 2: Gmail SMTP (For Testing)
1. **Generate App Password:**
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and generate a 16-character password
   
2. **Configure in Setup Page:**
   - Provider: Select "Gmail"
   - Email Address: Your Gmail address
   - App Password: Paste the 16-character password (no spaces)
   - Click "Test Email Service" to verify

---

## 📱 SMS & Voice Calling (Twilio)

### Setup Twilio Account
1. **Sign up:** https://www.twilio.com/try-twilio
2. **Get your credentials:**
   - Account SID (starts with AC...)
   - Auth Token
   - Phone Number (purchase from Twilio console)

### Configure in Setup Page
1. **Account SID:** Paste your Twilio Account SID
2. **Auth Token:** Paste your Twilio Auth Token
3. **Phone Number:** Enter your Twilio phone number (+1234567890 format)
4. **Enable Voice Calling:** Check this box to allow AI-powered phone calls
5. Click "Test SMS Service" to verify

### Voice Calling Features
- AI-powered natural voice calls to parents
- Automated low grade notifications
- Absence alerts
- Restricted to configured hours only

---

## 🏫 School Management API Integration

### Supported Systems
- **PowerSchool** - Leading K-12 student information system
- **Infinite Campus** - Comprehensive student data platform
- **Canvas LMS** - Learning management system
- **Google Classroom** - Google's education platform
- **Custom API** - Any REST API with student data

### Configuration Steps

1. **Select API Type:** Choose your school management system
2. **API URL:** Enter the base URL (e.g., https://api.yourschool.com)
3. **API Key:** Enter your API authentication key
4. **API Secret:** (Optional) Enter secret key if required
5. **Enable Auto-Fetch:** Check to enable automatic data fetching
6. **Fetch Interval:** Set how often to fetch data (in hours)
7. Click "Test API Connection" to verify

### Automatic Data Fetching

When enabled, the system will:
- Automatically fetch student data every X hours
- Make grade predictions for all students
- Trigger alerts based on automation rules
- Respect time restrictions (8 AM - 8 PM by default)

---

## 🤖 AI Service Configuration

### Purpose
- Generate personalized suggestions for parents
- Power AI voice calls with natural language
- Analyze student performance patterns

### Option 1: OpenAI (GPT-4)
1. Get API key from https://platform.openai.com/api-keys
2. Select "OpenAI" as provider
3. Paste API key
4. Recommended for: Natural conversations, detailed suggestions

### Option 2: Anthropic (Claude)
1. Get API key from https://console.anthropic.com/
2. Select "Anthropic" as provider
3. Paste API key
4. Recommended for: Safety-focused content, longer context

---

## ⏰ Automation Rules

### Time Restrictions

#### Call Hours (8 AM - 8 PM Default)
- **Call Start Hour:** Earliest hour to make calls (24-hour format)
- **Call End Hour:** Latest hour to make calls (24-hour format)
- **Purpose:** Respect parent availability and privacy
- **Example:** 8 AM to 8 PM = calls only between 8:00 and 20:00

#### Absence Alerts
- **Call Before Hour:** Make absence calls before this time (default: 12 PM)
- **Example:** If student is absent, call parent before noon
- **Purpose:** Early notification for same-day action

### Alert Thresholds

#### Low Grade Threshold (Default: 70%)
- Triggers alert when predicted grade falls below this value
- **Example:** Set to 70 = Alert when grade < 70%
- Customize based on your school's grading standards

### Alert Types

#### ✅ Enable Low Grade Alerts
- **When:** Predicted grade drops below threshold
- **Action:** Send email, SMS, or voice call (based on parent preference)
- **Time:** Only during configured calling hours (8 AM - 8 PM)
- **Example:** Student predicted to get 65% → Parent receives alert

#### ✅ Enable Absence Alerts
- **When:** Student is marked absent (fetched from school API)
- **Action:** Make urgent call to parent
- **Time:** Before configured hour (default: before 12 PM same day)
- **Example:** Student absent at 9 AM → Parent called before noon

#### ⬜ Enable Improvement Alerts
- **When:** Grade improves by 5+ points
- **Action:** Send positive notification
- **Time:** During configured calling hours
- **Example:** Student improves from 70% to 78% → Parent receives congratulations

### Timezone Configuration
- **Default:** System detects your timezone automatically
- **Manual:** Enter timezone (e.g., "America/New_York", "America/Los_Angeles")
- **Important:** All time-based rules use this timezone

---

## 🔄 How Automated Fetching Works

### Workflow

```
1. System wakes up every X hours (configured interval)
   ↓
2. Fetches student data from school management API
   ↓
3. Makes grade predictions for all students
   ↓
4. Checks current time against rules:
   - Is it between 8 AM - 8 PM? (calling hours)
   - Is it before 12 PM? (for absence alerts)
   ↓
5. For each student, checks:
   - Is student absent? → Trigger absence alert
   - Is grade below 70%? → Trigger low grade alert
   - Did grade improve by 5+? → Trigger improvement alert
   ↓
6. Sends notifications via:
   - Email (always)
   - SMS (if configured)
   - Voice call (if enabled and within hours)
   ↓
7. Logs all communications to database
```

### Example Scenarios

#### Scenario 1: Low Grade Alert
```
Time: 10:00 AM (within 8 AM - 8 PM)
Student: John Doe
Current Grade: 85%
Predicted Grade: 68%
Threshold: 70%

Action:
✓ Send email to parent with grade prediction
✓ Send SMS (if Twilio configured)
✓ Make AI voice call (if voice enabled)
✓ Include AI-generated suggestions
✓ Log communication
```

#### Scenario 2: Absence Alert
```
Time: 9:30 AM (before 12 PM cutoff)
Student: Jane Smith
Status: Absent today
Alert Type: Absence

Action:
✓ Make urgent phone call to parent
✓ Send SMS notification
✓ Send email with absence details
✓ Log communication
```

#### Scenario 3: After Hours (No Call)
```
Time: 9:00 PM (outside 8 AM - 8 PM)
Student: Bob Johnson
Predicted Grade: 65% (below threshold)

Action:
✓ Send email notification
✓ Send SMS notification
✗ NO voice call (outside calling hours)
✓ Schedule call for next day 8 AM
✓ Log communication
```

---

## 💾 Saving Configuration

### What Happens When You Save?

1. **Saves to JSON file** (`backend/system_config.json`)
2. **Updates .env file** (persists across restarts)
3. **Updates runtime environment** (immediate effect)
4. **Schedules auto-fetch job** (if enabled)
5. **Validates all settings**

### Configuration Files

- **system_config.json** - Full configuration backup
- **.env** - Environment variables for services
- **automation.db** - Communication logs and parent contacts

---

## 🧪 Testing Your Setup

### Test Each Service

1. **Email Service:**
   - Click "Test Email Service" button
   - Check inbox for test email
   - Verify email received successfully

2. **SMS Service:**
   - Click "Test SMS Service" button
   - Check phone for test SMS
   - Verify message received

3. **API Connection:**
   - Click "Test API Connection" button
   - Verify connection successful
   - Check student count in response

### Manual Trigger Test

1. Go to **Automation Dashboard** (`/automation`)
2. Add a parent contact
3. Use "Manual Trigger" to send test notification
4. Verify all channels work (email, SMS, voice)

---

## 🔐 Security Best Practices

### API Keys
- ✅ Use environment variables (.env file)
- ✅ Never commit API keys to version control
- ✅ Rotate keys regularly
- ✅ Use separate keys for testing and production

### Time Restrictions
- ✅ Always set calling hours (respect privacy)
- ✅ Set absence alert cutoff (timely notifications)
- ✅ Configure timezone correctly

### Data Privacy
- ✅ All communications are logged
- ✅ Parent contacts stored securely
- ✅ API credentials encrypted in transit
- ✅ Comply with FERPA/COPPA regulations

---

## 🚨 Troubleshooting

### Email Not Sending
- ✅ Verify API key is correct
- ✅ Check sender email is verified (SendGrid)
- ✅ For Gmail: Ensure app password is correct
- ✅ Check error message in test result

### SMS/Voice Failing
- ✅ Verify Twilio credentials
- ✅ Ensure phone number is in E.164 format (+1234567890)
- ✅ Check Twilio account balance
- ✅ Verify phone number is purchased in Twilio

### API Connection Failed
- ✅ Check API URL is correct and accessible
- ✅ Verify API key has proper permissions
- ✅ Test API endpoint manually (Postman/curl)
- ✅ Check firewall/network settings

### Calls Made Outside Hours
- ✅ Verify timezone is set correctly
- ✅ Check call start/end hours
- ✅ Ensure server time is accurate
- ✅ Review automation logs

---

## 📊 Monitoring & Logs

### Communication Logs
- View in **Automation Dashboard** → **Logs** tab
- Shows all emails, SMS, and voice calls
- Includes success/failure status
- Filters by student, type, date

### Auto-Fetch Logs
- Check backend console output
- Look for "[Auto Fetch]" prefix
- Shows fetched student count
- Lists triggered alerts

### Scheduler Status
- View in **Automation Dashboard** → **Status** tab
- Shows next scheduled run
- Lists active jobs
- Displays configuration

---

## 🎓 Example Configuration

### Small School Setup
```
Email: SendGrid (free tier - 100 emails/day)
SMS: Twilio ($1/month + $0.0075 per SMS)
Voice: Disabled (email + SMS only)
API: PowerSchool
Fetch Interval: 24 hours (daily)
Call Hours: 8 AM - 6 PM
Low Grade: 70%
Absence Alert: Before 11 AM
```

### Large District Setup
```
Email: SendGrid (paid plan)
SMS: Twilio (volume pricing)
Voice: Enabled (AI calls)
API: Infinite Campus
Fetch Interval: 6 hours (4x daily)
Call Hours: 7 AM - 8 PM
Low Grade: 75%
Absence Alert: Before 12 PM
```

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review backend console logs
3. Test each service individually
4. Verify configuration in Setup page
5. Check automation logs for details

---

## ✅ Quick Start Checklist

- [ ] Configure Email Service (SendGrid or Gmail)
- [ ] Test email by clicking "Test Email Service"
- [ ] Configure Twilio (if using SMS/Voice)
- [ ] Test SMS by clicking "Test SMS Service"
- [ ] Add School Management API credentials
- [ ] Test API connection
- [ ] Configure AI service (OpenAI or Anthropic)
- [ ] Set automation rules (hours, thresholds)
- [ ] Enable auto-fetch if desired
- [ ] Click "Save All Configuration"
- [ ] Go to Automation Dashboard
- [ ] Add parent contacts
- [ ] Test manual notification
- [ ] Monitor logs for activity

---

## 🚀 You're All Set!

Your system is now configured to:
- ✅ Automatically fetch student data
- ✅ Make grade predictions
- ✅ Alert parents of low grades (only 8 AM - 8 PM)
- ✅ Call about absences (before 12 PM)
- ✅ Send personalized AI suggestions
- ✅ Log all communications
- ✅ Respect time restrictions and thresholds

**Next Step:** Go to http://localhost:3000/setup and configure your services!
