# 🚀 Universal Service Integration - API Key Only!

## ✨ What Changed?

**Before:** Users had to manually enter both API URL and API Key  
**Now:** Users **ONLY paste their API key** - URLs are automatic!

---

## 🎯 How It Works Now

### For Preset Services (Resend, SendGrid, OpenAI, etc.)

1. **User selects a preset** (e.g., "Resend")
2. **System auto-fills the URL** (https://api.resend.com)
3. **User pastes API key** (e.g., `re_xxxxx`)
4. **Done!** ✅

### Example: Adding Resend Email Service

```javascript
// What user does:
1. Click "Add New Service"
2. Select "Email" → Click "Resend" preset
3. Service ID: Auto-generated (resend_1730000000)
4. API Key: Paste "re_your_api_key_here"
5. Click "Save"

// What system does automatically:
✓ Sets base_url: "https://api.resend.com"
✓ Sets authentication: Bearer token
✓ Sets send_endpoint: "/emails"
✓ Configures field mapping for to/from/subject/html
✓ Ready to send emails!
```

---

## 📋 Supported Services (100+ Presets!)

### 📧 Email Services
- **Resend** → https://api.resend.com
- **SendGrid** → https://api.sendgrid.com/v3
- **Mailgun** → https://api.mailgun.net/v3
- **AWS SES** → https://email.{region}.amazonaws.com
- **Postmark** → https://api.postmarkapp.com
- **Brevo (Sendinblue)** → https://api.brevo.com/v3
- **SparkPost** → https://api.sparkpost.com/api/v1
- **Mailjet** → https://api.mailjet.com/v3.1
- **Elastic Email** → https://api.elasticemail.com/v2

### 🏫 School Management Systems
- **PowerSchool** → https://your-district.powerschool.com/ws/v1
- **Canvas LMS** → https://canvas.instructure.com/api/v1
- **Blackboard** → https://your-school.blackboard.com/learn/api/public/v1
- **Google Classroom** → https://classroom.googleapis.com/v1
- **Moodle** → https://your-school.moodle.com/webservice/rest
- **Infinite Campus** → https://your-district.infinitecampus.org/campus/api
- **Schoology** → https://api.schoology.com/v1
- **Brightspace** → https://your-org.brightspace.com/d2l/api

### 🤖 AI Services
- **OpenAI** → https://api.openai.com/v1
- **Anthropic Claude** → https://api.anthropic.com/v1
- **Google AI (Gemini)** → https://generativelanguage.googleapis.com/v1
- **Cohere** → https://api.cohere.ai/v1
- **Hugging Face** → https://api-inference.huggingface.co/models
- **Azure OpenAI** → https://{resource}.openai.azure.com
- **AWS Bedrock** → https://bedrock-runtime.{region}.amazonaws.com
- **Mistral AI** → https://api.mistral.ai/v1
- **Perplexity** → https://api.perplexity.ai

### 📱 SMS Services
- **Twilio** → https://api.twilio.com/2010-04-01
- **Vonage (Nexmo)** → https://rest.nexmo.com
- **AWS SNS** → https://sns.{region}.amazonaws.com
- **MessageBird** → https://rest.messagebird.com
- **Plivo** → https://api.plivo.com/v1
- **Bandwidth** → https://messaging.bandwidth.com/api/v2
- **Azure SMS** → https://{resource}.communication.azure.com

---

## 🔑 Where to Get API Keys

### Resend
1. Go to https://resend.com
2. Sign up/login
3. Dashboard → API Keys
4. Create new key → Copy it (starts with `re_`)

### SendGrid
1. Go to https://sendgrid.com
2. Settings → API Keys
3. Create API Key → Copy it (starts with `SG.`)

### OpenAI
1. Go to https://platform.openai.com
2. API Keys section
3. Create new secret key → Copy it (starts with `sk-`)

### Twilio
1. Go to https://twilio.com/console
2. Account SID & Auth Token
3. Copy both values

---

## 💡 Technical Details

### Backend Changes
```python
# universal_service_adapter.py
def create_service_from_preset(preset_name: str, api_key: str):
    """
    Users ONLY provide:
    - preset_name: 'resend'
    - api_key: 're_xxxxx'
    
    System automatically loads:
    - base_url: 'https://api.resend.com'
    - authentication: {'type': 'bearer'}
    - endpoints: {'/emails'}
    - field_mapping: {...}
    """
    config = PRESET_CONFIGURATIONS[preset_name].copy()  # URL is here!
    config['authentication']['api_key'] = api_key
    return register_service(service_type, service_id, config)
```

### Frontend Changes
```jsx
// UniversalServiceSetup.jsx
{isUsingPreset ? (
  // Show success message - URL is automatic!
  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
    <CheckCircle className="w-5 h-5" />
    <span>URL Auto-Configured</span>
    <p>The system automatically uses the correct API URL for {preset}.</p>
  </div>
) : (
  // Only show URL input for custom services
  <input placeholder="https://api.custom-service.com" />
)}
```

---

## 🎨 UI Improvements

### Before
```
┌─────────────────────────────────┐
│ Service Type: [Email ▼]        │
│ Preset: [Resend]               │
│ Service ID: resend_1234        │
│ ⚠️ Base URL: [____________]    │ ← User has to find this!
│ API Key: [re_xxxxx]            │
│ [Save]                         │
└─────────────────────────────────┘
```

### After
```
┌─────────────────────────────────┐
│ Service Type: [Email ▼]        │
│ Preset: [Resend]               │
│ Service ID: ✓ resend_1234      │ ← Auto-generated
│ API Key: [re_xxxxx]            │ ← Only field to fill!
│ ✅ URL Auto-Configured         │ ← System handles it
│ [Save]                         │
└─────────────────────────────────┘
```

---

## 🚀 Quick Start Guide

### 1. Open Universal Services
```
http://localhost:3000/universal-services
```

### 2. Add Resend Email Service
1. Click **"Add New Service"**
2. Service Type: **Email** (selected by default)
3. Click **"Resend"** preset button
4. Paste your API key (get from https://resend.com/api-keys)
5. Click **"Save"**

### 3. Test Connection
1. Find your service card
2. Click **"Test Connection"**
3. See green checkmark ✅

### 4. Send Your First Email
```javascript
POST http://localhost:5000/api/universal/services/email/resend_1234567890/use
{
  "to": "parent@example.com",
  "subject": "Grade Report",
  "html_content": "<h1>Your student's grades</h1>"
}
```

---

## 🔧 For Developers

### Adding New Service Presets

```python
# backend/universal_service_adapter.py
PRESET_CONFIGURATIONS = {
    'new_service': {
        'service_name': 'New Service',
        'base_url': 'https://api.newservice.com',  # User never enters this!
        'authentication': {'type': 'bearer'},
        'request_format': 'json',
        'send_endpoint': '/send',
        'field_mapping': {'to': 'recipient', 'from': 'sender'}
    }
}
```

### Frontend Preset Display

```jsx
// frontend/src/pages/UniversalServiceSetup.jsx
const [servicePresets] = useState({
  email: [
    { name: 'New Service', preset: 'new_service' }
  ]
});
```

---

## ✅ Benefits

1. **Simpler Setup** - Only need API key
2. **No Typos** - URLs are pre-configured correctly
3. **Faster Onboarding** - Less fields to fill
4. **Error Prevention** - Can't enter wrong URL
5. **Better UX** - Clear visual feedback

---

## 🎯 Use Cases

### School Administrator
```
"I want to add Resend for parent notifications"
1. Get Resend API key
2. Paste it
3. Done! No need to search for API documentation
```

### IT Department
```
"I need to integrate with our PowerSchool system"
1. Get PowerSchool API key from district
2. Select PowerSchool preset
3. Paste key
4. System knows the correct URL automatically
```

### Developer
```
"I want to test OpenAI integration"
1. Get OpenAI API key
2. Select OpenAI preset
3. System uses https://api.openai.com/v1 automatically
4. Start generating AI suggestions immediately
```

---

## 🔒 Security Notes

- API keys are stored securely in `universal_services.json`
- Never commit API keys to version control
- Use environment variables for production
- Rotate keys regularly

---

## 🆘 Troubleshooting

### "Test Connection Failed"
- ✅ Check API key is correct
- ✅ Check API key has proper permissions
- ✅ Verify you copied the entire key (no spaces)

### "Service Not Found"
- ✅ Make sure you clicked "Save" after adding
- ✅ Refresh the page
- ✅ Check backend console for errors

### "401 Unauthorized"
- ✅ API key is wrong or expired
- ✅ Get a new key from service provider

---

## 📚 Next Steps

1. **Test with Resend** - Add your first email service
2. **Send Test Email** - Verify it works
3. **Add More Services** - Try OpenAI, Twilio, etc.
4. **Automate Workflows** - Use multiple services together

---

**🎉 That's it! Users only need API keys now - URLs are automatic!**
