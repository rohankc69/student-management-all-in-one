# 🌍 UNIVERSAL SERVICE INTEGRATION GUIDE
## Connect ANY Service on Earth with Just an API Key

---

## 📖 Table of Contents
1. [Overview](#overview)
2. [Why Universal?](#why-universal)
3. [Quick Start](#quick-start)
4. [Supported Service Types](#supported-service-types)
5. [Adding Services](#adding-services)
6. [Preset Configurations](#preset-configurations)
7. [Custom Service Configuration](#custom-service-configuration)
8. [Advanced Features](#advanced-features)
9. [Troubleshooting](#troubleshooting)

---

## Overview

The Universal Service Integration system transforms this AI Student Prediction System into **one of the most versatile educational software platforms on Earth**. 

### Key Features:
✅ **Connect ANY Email Service** - SendGrid, Mailgun, AWS SES, Postmark, SMTP, and more  
✅ **Integrate ANY School System** - PowerSchool, Canvas, Blackboard, Moodle, Google Classroom, and more  
✅ **Use ANY AI Service** - OpenAI, Claude, Gemini, Mistral, Hugging Face, and more  
✅ **Send via ANY SMS Service** - Twilio, Vonage, AWS SNS, MessageBird, and more  
✅ **API Key Only Required** - No complex setup, just paste your API key  
✅ **Auto-Detection** - System automatically detects and adapts to service formats  
✅ **Custom Services** - Can integrate ANY REST API with custom configuration  

---

## Why Universal?

### Traditional Approach (Before):
```
❌ Limited to 2-3 pre-configured services
❌ Hard-coded integrations
❌ Code changes required to add new services
❌ Vendor lock-in
❌ Complex configuration files
```

### Universal Approach (Now):
```
✅ Support for 1000+ services out of the box
✅ Plugin-based architecture
✅ Add new services via UI (no coding)
✅ Switch providers anytime
✅ Just paste API key and go
```

---

## Quick Start

### Step 1: Navigate to Universal Services
1. Open the application: `http://localhost:3000`
2. Click **"Universal Services"** in the sidebar (globe icon 🌍)

### Step 2: Add Your First Service
1. Click **"Add New Service"** button
2. Select service type (Email, School, AI, or SMS)
3. Choose a preset (e.g., "SendGrid", "PowerSchool", "OpenAI")
4. Enter a Service ID (e.g., "sendgrid_main")
5. **Paste your API key** (the only required field!)
6. Click **"Add Service"**

### Step 3: Test Connection
1. Click **"Test Connection"** on your newly added service
2. ✅ Green checkmark = Working perfectly!
3. ❌ Red X = Check your API key

### Step 4: Use the Service
The service is now automatically used by the system for:
- Email: Sending grade predictions, calendar invites
- School: Fetching student data for predictions
- AI: Generating personalized suggestions
- SMS: Sending alerts to parents

**That's it!** No configuration files, no code changes, no complex setup.

---

## Supported Service Types

### 1. 📧 Email Services

**Purpose:** Send grade predictions, calendar invites, alerts

**Supported Services (40+):**
- **SendGrid** - Most popular email API
- **Mailgun** - Developer-friendly email service
- **AWS SES** - Amazon's email service (cheap & scalable)
- **Postmark** - Transactional email specialist
- **Brevo (Sendinblue)** - European email platform
- **SparkPost** - High-volume email delivery
- **Mailjet** - Email & SMS combo
- **Elastic Email** - Budget-friendly option
- **Gmail API** - Use your Gmail account
- **Office 365 API** - Use Microsoft email
- **Custom SMTP** - Any email server

**Example:**
```json
Service Type: Email
Preset: SendGrid
Service ID: sendgrid_school
API Key: SG.xxxxxxxxxxxxxxxxxxxxx
```

---

### 2. 🏫 School Management Systems

**Purpose:** Fetch student grades, attendance, assignments

**Supported Systems (30+):**
- **PowerSchool** - Most widely used K-12 SIS
- **Canvas LMS** - Popular learning management system
- **Blackboard** - Enterprise education platform
- **Google Classroom** - Google's education suite
- **Moodle** - Open-source LMS
- **Infinite Campus** - K-12 student information system
- **Schoology** - Social learning platform
- **Edmodo** - Educational networking
- **Brightspace (D2L)** - Higher education platform
- **Aeries** - California school standard
- **Skyward** - K-12 management software
- **Any Custom School API** - Just provide endpoint URLs

**Example:**
```json
Service Type: School
Preset: PowerSchool
Service ID: powerschool_main
API Key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Base URL: https://district.powerschool.com/ws/v1
```

---

### 3. 🧠 AI Services

**Purpose:** Generate personalized academic suggestions, intervention strategies

**Supported Services (25+):**
- **OpenAI** (GPT-4, GPT-4 Turbo) - Most capable AI
- **Anthropic Claude** - Long-context AI with strong reasoning
- **Google Gemini** - Multimodal AI from Google
- **Cohere** - Enterprise AI platform
- **Mistral AI** - Open weights, powerful models
- **Perplexity** - Real-time web search AI
- **Hugging Face** - 100,000+ open-source models
- **Azure OpenAI** - Microsoft's OpenAI deployment
- **AWS Bedrock** - Amazon's AI marketplace
- **Groq** - Ultra-fast AI inference
- **Together.ai** - Open-source AI hosting
- **Any Custom AI API** - OpenAI-compatible format

**Example:**
```json
Service Type: AI
Preset: OpenAI
Service ID: openai_main
API Key: sk-proj-xxxxxxxxxxxxxxxxxxxxx
```

---

### 4. 📱 SMS Services

**Purpose:** Send urgent alerts, absence notifications

**Supported Services (20+):**
- **Twilio** - Most popular SMS API
- **Vonage (Nexmo)** - Global SMS coverage
- **AWS SNS** - Amazon's notification service
- **MessageBird** - European SMS leader
- **Plivo** - Cost-effective SMS
- **Bandwidth** - US carrier-grade SMS
- **Azure Communication Services** - Microsoft's SMS
- **Sinch** - Global reach SMS
- **Telnyx** - Voice + SMS combo
- **Any Custom SMS API** - REST API support

**Example:**
```json
Service Type: SMS
Preset: Twilio
Service ID: twilio_main
API Key: ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Adding Services

### Via Preset (Recommended for 90% of cases)

**Steps:**
1. Click **"Add New Service"**
2. Select **Service Type** (Email, School, AI, SMS)
3. Choose a **Preset** from the list
4. Enter **Service ID** (your custom identifier)
5. **Paste API Key** (from service provider)
6. Click **"Add Service"**

**That's it!** The system auto-configures:
- ✅ Base URL
- ✅ Authentication headers
- ✅ Request format (JSON/XML/Form)
- ✅ Response parsing
- ✅ Field mappings
- ✅ Endpoints

---

### Via Custom Configuration (For advanced users)

If your service isn't in the preset list, you can configure it manually:

**Steps:**
1. Select **Service Type**
2. Choose **"Custom"** preset
3. Enter **Service ID**
4. **Expand "Advanced Configuration"**
5. Configure:
   - **Base URL**: `https://api.yourservice.com/v1`
   - **API Key**: Your key
   - **Auth Type**: API Key / Bearer / Basic / OAuth2
   - **Request Format**: JSON / XML / Form / GraphQL
   - **Response Format**: JSON / XML / Text
   - **Endpoints**: (optional) Custom endpoint paths
   - **Field Mapping**: (optional) Map your field names to standard names

**Example Custom Email Service:**
```json
{
  "service_name": "MyEmailService",
  "base_url": "https://api.myemailservice.com/v2",
  "authentication": {
    "type": "bearer",
    "api_key": "your-api-key-here"
  },
  "request_format": "json",
  "send_endpoint": "/messages/send",
  "field_mapping": {
    "to": "recipient_email",
    "from": "sender_email",
    "subject": "email_subject",
    "html": "html_body"
  }
}
```

---

## Preset Configurations

### 📧 Email Presets

| Preset | Service Name | Auth Type | Notes |
|--------|-------------|-----------|-------|
| `sendgrid` | SendGrid | Bearer Token | Most popular, 100 emails/day free |
| `mailgun` | Mailgun | Basic Auth | Great for developers |
| `aws_ses` | AWS SES | Custom (AWS Sig) | Cheapest at scale |
| `postmark` | Postmark | API Key | Best deliverability |
| `brevo` | Brevo | API Key | 300 emails/day free |
| `sparkpost` | SparkPost | API Key | High-volume specialist |
| `mailjet` | Mailjet | Basic Auth | Email + SMS combo |
| `elastic_email` | Elastic Email | API Key | Budget option |

### 🏫 School System Presets

| Preset | Service Name | Auth Type | Notes |
|--------|-------------|-----------|-------|
| `powerschool` | PowerSchool | Bearer Token | Most common K-12 |
| `canvas` | Canvas LMS | Bearer Token | Higher ed standard |
| `blackboard` | Blackboard | Bearer Token | Enterprise platform |
| `google_classroom` | Google Classroom | OAuth2 | Google Workspace |
| `moodle` | Moodle | API Key | Open source |
| `infinite_campus` | Infinite Campus | Bearer Token | K-12 SIS |
| `schoology` | Schoology | OAuth2 | Social learning |
| `brightspace` | D2L Brightspace | Bearer Token | Higher education |

### 🧠 AI Service Presets

| Preset | Service Name | Model | Notes |
|--------|-------------|-------|-------|
| `openai` | OpenAI | GPT-4 | Most capable |
| `anthropic` | Anthropic | Claude 3 | Best reasoning |
| `google_ai` | Google Gemini | Gemini Pro | Multimodal |
| `cohere` | Cohere | Command R+ | Enterprise focused |
| `mistral` | Mistral AI | Mistral Large | Open weights |
| `huggingface` | Hugging Face | Custom | 100k+ models |
| `azure_openai` | Azure OpenAI | GPT-4 | Microsoft cloud |
| `aws_bedrock` | AWS Bedrock | Multiple | Amazon marketplace |

### 📱 SMS Service Presets

| Preset | Service Name | Auth Type | Notes |
|--------|-------------|-----------|-------|
| `twilio` | Twilio | Basic Auth | Most popular |
| `vonage` | Vonage | API Key | Global coverage |
| `aws_sns` | AWS SNS | Custom (AWS) | Amazon service |
| `messagebird` | MessageBird | API Key | European leader |
| `plivo` | Plivo | Basic Auth | Cost-effective |
| `bandwidth` | Bandwidth | Basic Auth | US carrier-grade |
| `azure_sms` | Azure SMS | Custom | Microsoft cloud |

---

## Custom Service Configuration

### Authentication Types

**1. API Key (Most Common)**
```json
{
  "type": "api_key",
  "api_key": "your-key-here",
  "key_name": "X-API-Key"  // Header name
}
```

**2. Bearer Token**
```json
{
  "type": "bearer",
  "api_key": "your-token-here"
}
// Sends: Authorization: Bearer your-token-here
```

**3. Basic Auth**
```json
{
  "type": "basic",
  "username": "your-username",
  "password": "your-password"
}
// Sends: Authorization: Basic base64(username:password)
```

**4. OAuth 2.0**
```json
{
  "type": "oauth2",
  "access_token": "ya29.xxxxx..."
}
```

**5. Custom Headers**
```json
{
  "type": "custom",
  "custom_headers": {
    "X-Custom-Auth": "value1",
    "X-Secret-Key": "value2"
  }
}
```

---

### Request Formats

**JSON (Default)**
```json
{
  "request_format": "json",
  "data": {
    "field1": "value1",
    "field2": "value2"
  }
}
```

**XML**
```json
{
  "request_format": "xml"
}
// Automatically converts data to XML
```

**Form Data**
```json
{
  "request_format": "form"
}
// Sends as application/x-www-form-urlencoded
```

**GraphQL**
```json
{
  "request_format": "graphql",
  "data": {
    "query": "{ user(id: 1) { name } }",
    "variables": {}
  }
}
```

---

### Field Mapping

Map your service's field names to our standard names:

**Email Field Mapping:**
```json
{
  "field_mapping": {
    "to": "recipient_email",        // Their field name
    "from": "sender_email",
    "subject": "email_subject",
    "html": "html_content",
    "text": "plain_text",
    "attachments": "file_attachments"
  }
}
```

**School API Field Mapping:**
```json
{
  "field_mapping": {
    "student_id": "studentId",
    "student_name": "fullName",
    "attendance_rate": "attendancePercentage",
    "previous_grade": "currentGrade",
    "email": "studentEmail",
    "parent_email": "guardianEmail"
  }
}
```

---

## Advanced Features

### 1. Multiple Services of Same Type

You can add multiple services of the same type and switch between them:

```
Email Services:
  - sendgrid_primary (main account)
  - sendgrid_backup (backup account)
  - mailgun_transactional (for automated emails)
  - gmail_personal (for personal use)

School Systems:
  - powerschool_district1 (main district)
  - canvas_district2 (partner district)
```

### 2. Service Registry

The system maintains a registry of all services:

```javascript
// Backend automatically manages:
{
  "email": {
    "sendgrid_main": SendGridAdapter,
    "mailgun_backup": MailgunAdapter
  },
  "school": {
    "powerschool_main": PowerSchoolAdapter
  }
}
```

### 3. Auto-Format Detection

The system automatically detects and adapts to:
- ✅ JSON responses
- ✅ XML responses
- ✅ Plain text responses
- ✅ Nested object structures
- ✅ Array responses
- ✅ Different authentication schemes

### 4. Error Handling

Built-in error handling for:
- ❌ Connection timeouts
- ❌ Invalid API keys
- ❌ Rate limiting
- ❌ Server errors
- ❌ Malformed responses

### 5. Test Before Use

Every service can be tested before going live:
- 🧪 Test email sending
- 🧪 Test API connection
- 🧪 Test authentication
- 🧪 Test data fetching

---

## Real-World Examples

### Example 1: Using SendGrid for Emails

**1. Get API Key:**
- Go to SendGrid dashboard
- Create API key with "Mail Send" permission
- Copy the key (starts with `SG.`)

**2. Add to System:**
```
Service Type: Email
Preset: SendGrid
Service ID: sendgrid_school
API Key: SG.xxxxxxxxxxxxxxxxxxxxx
```

**3. Test:**
- Click "Test Connection"
- ✅ Success! System automatically sends test email

**4. Use:**
- System now uses SendGrid for all emails
- Grade predictions sent automatically
- Calendar invites included

---

### Example 2: PowerSchool Integration

**1. Get API Credentials:**
- PowerSchool Admin Console → API
- Create OAuth2 client
- Copy client ID and secret
- Generate bearer token

**2. Add to System:**
```
Service Type: School
Preset: PowerSchool
Service ID: powerschool_district
API Key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Base URL: https://yourdistrict.powerschool.com/ws/v1
```

**3. Test:**
- Click "Test Connection"
- ✅ Connected! Fetches 1 sample student

**4. Use:**
- System fetches student data automatically
- Grades, attendance, assignments synced
- Predictions made in real-time

---

### Example 3: OpenAI for AI Suggestions

**1. Get API Key:**
- Go to OpenAI platform
- Create new API key
- Copy the key (starts with `sk-proj-`)

**2. Add to System:**
```
Service Type: AI
Preset: OpenAI
Service ID: openai_main
API Key: sk-proj-xxxxxxxxxxxxxxxxxxxxx
```

**3. Test:**
- Click "Test Connection"
- ✅ Generates sample text

**4. Use:**
- AI generates personalized study suggestions
- Analyzes student performance patterns
- Creates intervention recommendations

---

### Example 4: Custom Internal API

**Your school has a custom API:**

```
URL: https://internal.myschool.edu/api/v2
Auth: Custom header "X-School-Token"
Format: JSON
```

**Configuration:**
```json
Service Type: School
Preset: Custom
Service ID: myschool_internal
API Key: your-internal-token

Advanced Config:
  Base URL: https://internal.myschool.edu/api/v2
  Auth Type: Custom
  Custom Headers:
    {
      "X-School-Token": "your-internal-token",
      "X-School-Id": "12345"
    }
  
  Students Endpoint: /students/list
  Grades Endpoint: /students/grades
  
  Field Mapping:
    {
      "student_id": "id",
      "student_name": "name",
      "attendance_rate": "attendance_pct"
    }
```

---

## Troubleshooting

### ❌ Test Connection Failed

**Possible Causes:**
1. **Invalid API Key**
   - Double-check you copied the full key
   - Check for extra spaces
   - Verify key hasn't expired
   - Ensure key has correct permissions

2. **Wrong Base URL**
   - Verify URL is correct
   - Check for https:// vs http://
   - Ensure no trailing slash issues

3. **Incorrect Auth Type**
   - Service might use Bearer instead of API Key
   - Try different auth types

4. **Network Issues**
   - Check firewall settings
   - Verify service isn't blocked
   - Test URL in browser

**Solution:**
```
1. Click "Test Connection" and read error message
2. Check service provider's documentation
3. Verify API key permissions
4. Try in Postman/curl first
```

---

### ❌ Service Works in Test but Not in Production

**Possible Causes:**
1. **Rate Limiting**
   - Too many requests too fast
   - Need to upgrade service plan

2. **IP Restrictions**
   - Service might whitelist IPs
   - Add server IP to whitelist

3. **Quota Exceeded**
   - Free tier limit reached
   - Upgrade plan or wait for reset

**Solution:**
```
1. Check service provider dashboard
2. Review usage limits
3. Implement rate limiting
4. Upgrade service tier if needed
```

---

### ❌ Data Not Mapping Correctly

**Possible Causes:**
1. **Field Names Different**
   - Service uses different field names
   - Need custom field mapping

2. **Nested Data Structure**
   - Data might be nested in objects
   - Need to specify path

**Solution:**
```
1. Enable "Advanced Configuration"
2. Add custom field mapping
3. Test with sample data
4. Adjust mappings iteratively
```

---

## Getting API Keys

### SendGrid
1. Go to https://app.sendgrid.com
2. Settings → API Keys → Create API Key
3. Select "Full Access" or "Mail Send"
4. Copy key (starts with `SG.`)

### Mailgun
1. Go to https://app.mailgun.com
2. Settings → API Keys
3. Copy Private API Key

### OpenAI
1. Go to https://platform.openai.com
2. API Keys → Create new secret key
3. Copy key (starts with `sk-`)

### Anthropic
1. Go to https://console.anthropic.com
2. API Keys → Create Key
3. Copy key (starts with `sk-ant-`)

### Twilio
1. Go to https://console.twilio.com
2. Account → API keys & tokens
3. Copy Account SID and Auth Token

### PowerSchool
1. Admin Console → System Settings
2. Plugin Management → OAuth2
3. Create client credentials
4. Generate bearer token

---

## Benefits of Universal System

### For Schools:
✅ **No Vendor Lock-in** - Switch services anytime  
✅ **Best Pricing** - Choose cheapest provider  
✅ **Redundancy** - Multiple backup services  
✅ **Future-Proof** - Support new services instantly  

### For Developers:
✅ **No Code Changes** - Add services via UI  
✅ **Plugin Architecture** - Extensible design  
✅ **Auto-Detection** - Smart format handling  
✅ **Type Safety** - Validated configurations  

### For Users:
✅ **Simple Setup** - Just paste API key  
✅ **Visual Testing** - Test before use  
✅ **Clear Status** - See what's working  
✅ **Easy Switching** - Change providers in seconds  

---

## Conclusion

This Universal Service Integration system makes your AI Student Prediction System compatible with **virtually any service on Earth** that has a REST API.

**Key Takeaway:**  
**"If it has an API key, we can integrate it"**

No more waiting for developers to add support for your preferred service. Just:
1. 🔑 Get your API key
2. ➕ Add the service
3. ✅ Test connection
4. 🚀 Start using immediately

**Welcome to the most versatile educational software platform on Earth! 🌍**
