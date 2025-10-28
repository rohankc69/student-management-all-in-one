import React, { useState, useEffect } from 'react';
import { 
  Settings, 
  Mail, 
  MessageSquare, 
  Phone, 
  Database, 
  Clock,
  AlertTriangle,
  Save,
  TestTube,
  CheckCircle,
  XCircle,
  Loader
} from 'lucide-react';

const SetupConfiguration = () => {
  // Email Service Configuration
  const [emailConfig, setEmailConfig] = useState({
    provider: 'sendgrid', // sendgrid or gmail
    sendgrid_api_key: '',
    sendgrid_from_email: '',
    gmail_user: '',
    gmail_app_password: ''
  });

  // SMS/Voice Service Configuration
  const [twilioConfig, setTwilioConfig] = useState({
    account_sid: '',
    auth_token: '',
    from_phone: '',
    voice_enabled: false
  });

  // School Management API Configuration
  const [apiConfig, setApiConfig] = useState({
    api_type: 'powerschool', // powerschool, infinite_campus, canvas, etc.
    api_url: '',
    api_key: '',
    api_secret: '',
    auto_fetch_enabled: false,
    fetch_interval_hours: 24
  });

  // AI Service Configuration
  const [aiConfig, setAiConfig] = useState({
    provider: 'openai', // openai or anthropic
    openai_api_key: '',
    anthropic_api_key: ''
  });

  // Automation Rules
  const [automationRules, setAutomationRules] = useState({
    call_start_hour: 8,
    call_end_hour: 20,
    low_grade_threshold: 70,
    absence_call_before_hour: 12,
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    enable_grade_alerts: true,
    enable_absence_alerts: true,
    enable_improvement_alerts: false
  });

  // Testing states
  const [testingEmail, setTestingEmail] = useState(false);
  const [testingSMS, setTestingSMS] = useState(false);
  const [testingAPI, setTestingAPI] = useState(false);
  const [testResults, setTestResults] = useState({});

  // Save states
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');

  // Load current configuration
  useEffect(() => {
    loadConfiguration();
  }, []);

  const loadConfiguration = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/automation/configuration');
      if (response.ok) {
        const data = await response.json();
        if (data.email) setEmailConfig(data.email);
        if (data.twilio) setTwilioConfig(data.twilio);
        if (data.api) setApiConfig(data.api);
        if (data.ai) setAiConfig(data.ai);
        if (data.rules) setAutomationRules(data.rules);
      }
    } catch (error) {
      console.error('Error loading configuration:', error);
    }
  };

  const saveConfiguration = async () => {
    setSaving(true);
    setSaveMessage('');
    
    try {
      const response = await fetch('http://localhost:5000/api/automation/save-configuration', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: emailConfig,
          twilio: twilioConfig,
          api: apiConfig,
          ai: aiConfig,
          rules: automationRules
        })
      });

      const data = await response.json();
      
      if (response.ok) {
        setSaveMessage('✓ Configuration saved successfully!');
      } else {
        setSaveMessage(`✗ Error: ${data.error}`);
      }
    } catch (error) {
      setSaveMessage(`✗ Error: ${error.message}`);
    } finally {
      setSaving(false);
      setTimeout(() => setSaveMessage(''), 5000);
    }
  };

  const testEmailService = async () => {
    setTestingEmail(true);
    setTestResults({ ...testResults, email: null });

    try {
      const response = await fetch('http://localhost:5000/api/automation/test-email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: emailConfig.sendgrid_from_email || emailConfig.gmail_user,
          include_calendar: false
        })
      });

      const data = await response.json();
      setTestResults({ 
        ...testResults, 
        email: data.success ? 'success' : 'error',
        emailMessage: data.success ? 'Email sent successfully!' : data.error
      });
    } catch (error) {
      setTestResults({ 
        ...testResults, 
        email: 'error',
        emailMessage: error.message
      });
    } finally {
      setTestingEmail(false);
    }
  };

  const testSMSService = async () => {
    setTestingSMS(true);
    setTestResults({ ...testResults, sms: null });

    try {
      const response = await fetch('http://localhost:5000/api/automation/test-sms', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          phone: twilioConfig.from_phone
        })
      });

      const data = await response.json();
      setTestResults({ 
        ...testResults, 
        sms: data.success ? 'success' : 'error',
        smsMessage: data.success ? 'SMS sent successfully!' : data.error
      });
    } catch (error) {
      setTestResults({ 
        ...testResults, 
        sms: 'error',
        smsMessage: error.message
      });
    } finally {
      setTestingSMS(false);
    }
  };

  const testAPIConnection = async () => {
    setTestingAPI(true);
    setTestResults({ ...testResults, api: null });

    try {
      const response = await fetch('http://localhost:5000/api/test-external-api', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(apiConfig)
      });

      const data = await response.json();
      setTestResults({ 
        ...testResults, 
        api: data.success ? 'success' : 'error',
        apiMessage: data.message || data.error
      });
    } catch (error) {
      setTestResults({ 
        ...testResults, 
        api: 'error',
        apiMessage: error.message
      });
    } finally {
      setTestingAPI(false);
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800 flex items-center gap-2">
          <Settings className="w-8 h-8" />
          System Configuration
        </h1>
        <p className="text-gray-600 mt-2">
          Configure email, SMS, voice calling, and school management API integration
        </p>
      </div>

      {/* Email Service Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Mail className="w-6 h-6 text-blue-600" />
          <h2 className="text-xl font-semibold">Email Service</h2>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Email Provider
            </label>
            <select
              value={emailConfig.provider}
              onChange={(e) => setEmailConfig({ ...emailConfig, provider: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="sendgrid">SendGrid</option>
              <option value="gmail">Gmail SMTP</option>
            </select>
          </div>

          {emailConfig.provider === 'sendgrid' ? (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  SendGrid API Key
                </label>
                <input
                  type="password"
                  value={emailConfig.sendgrid_api_key}
                  onChange={(e) => setEmailConfig({ ...emailConfig, sendgrid_api_key: e.target.value })}
                  placeholder="SG.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  From Email Address
                </label>
                <input
                  type="email"
                  value={emailConfig.sendgrid_from_email}
                  onChange={(e) => setEmailConfig({ ...emailConfig, sendgrid_from_email: e.target.value })}
                  placeholder="noreply@yourschool.com"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </>
          ) : (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Gmail Email Address
                </label>
                <input
                  type="email"
                  value={emailConfig.gmail_user}
                  onChange={(e) => setEmailConfig({ ...emailConfig, gmail_user: e.target.value })}
                  placeholder="your-email@gmail.com"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Gmail App Password
                </label>
                <input
                  type="password"
                  value={emailConfig.gmail_app_password}
                  onChange={(e) => setEmailConfig({ ...emailConfig, gmail_app_password: e.target.value })}
                  placeholder="xxxx xxxx xxxx xxxx"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                />
                <p className="text-xs text-gray-500 mt-1">
                  Generate an app password at: myaccount.google.com/apppasswords
                </p>
              </div>
            </>
          )}

          <button
            onClick={testEmailService}
            disabled={testingEmail}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
          >
            {testingEmail ? <Loader className="w-4 h-4 animate-spin" /> : <TestTube className="w-4 h-4" />}
            Test Email Service
          </button>

          {testResults.email && (
            <div className={`flex items-center gap-2 p-3 rounded-lg ${testResults.email === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
              {testResults.email === 'success' ? <CheckCircle className="w-5 h-5" /> : <XCircle className="w-5 h-5" />}
              {testResults.emailMessage}
            </div>
          )}
        </div>
      </div>

      {/* SMS/Voice Service Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <MessageSquare className="w-6 h-6 text-green-600" />
          <h2 className="text-xl font-semibold">SMS & Voice Calling (Twilio)</h2>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Twilio Account SID
            </label>
            <input
              type="password"
              value={twilioConfig.account_sid}
              onChange={(e) => setTwilioConfig({ ...twilioConfig, account_sid: e.target.value })}
              placeholder="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Twilio Auth Token
            </label>
            <input
              type="password"
              value={twilioConfig.auth_token}
              onChange={(e) => setTwilioConfig({ ...twilioConfig, auth_token: e.target.value })}
              placeholder="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Twilio Phone Number
            </label>
            <input
              type="tel"
              value={twilioConfig.from_phone}
              onChange={(e) => setTwilioConfig({ ...twilioConfig, from_phone: e.target.value })}
              placeholder="+1234567890"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={twilioConfig.voice_enabled}
              onChange={(e) => setTwilioConfig({ ...twilioConfig, voice_enabled: e.target.checked })}
              className="w-4 h-4 text-blue-600 rounded"
            />
            <label className="text-sm font-medium text-gray-700">
              Enable Voice Calling (AI-powered calls to parents)
            </label>
          </div>

          <button
            onClick={testSMSService}
            disabled={testingSMS}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400"
          >
            {testingSMS ? <Loader className="w-4 h-4 animate-spin" /> : <TestTube className="w-4 h-4" />}
            Test SMS Service
          </button>

          {testResults.sms && (
            <div className={`flex items-center gap-2 p-3 rounded-lg ${testResults.sms === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
              {testResults.sms === 'success' ? <CheckCircle className="w-5 h-5" /> : <XCircle className="w-5 h-5" />}
              {testResults.smsMessage}
            </div>
          )}
        </div>
      </div>

      {/* School Management API Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Database className="w-6 h-6 text-purple-600" />
          <h2 className="text-xl font-semibold">School Management API</h2>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API Type
            </label>
            <select
              value={apiConfig.api_type}
              onChange={(e) => setApiConfig({ ...apiConfig, api_type: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="powerschool">PowerSchool</option>
              <option value="infinite_campus">Infinite Campus</option>
              <option value="canvas">Canvas LMS</option>
              <option value="google_classroom">Google Classroom</option>
              <option value="custom">Custom API</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API URL
            </label>
            <input
              type="url"
              value={apiConfig.api_url}
              onChange={(e) => setApiConfig({ ...apiConfig, api_url: e.target.value })}
              placeholder="https://api.yourschool.com"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API Key
            </label>
            <input
              type="password"
              value={apiConfig.api_key}
              onChange={(e) => setApiConfig({ ...apiConfig, api_key: e.target.value })}
              placeholder="Your API Key"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API Secret (Optional)
            </label>
            <input
              type="password"
              value={apiConfig.api_secret}
              onChange={(e) => setApiConfig({ ...apiConfig, api_secret: e.target.value })}
              placeholder="Your API Secret (if required)"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={apiConfig.auto_fetch_enabled}
              onChange={(e) => setApiConfig({ ...apiConfig, auto_fetch_enabled: e.target.checked })}
              className="w-4 h-4 text-blue-600 rounded"
            />
            <label className="text-sm font-medium text-gray-700">
              Enable Automatic Data Fetching
            </label>
          </div>

          {apiConfig.auto_fetch_enabled && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Fetch Interval (hours)
              </label>
              <input
                type="number"
                min="1"
                max="168"
                value={apiConfig.fetch_interval_hours}
                onChange={(e) => setApiConfig({ ...apiConfig, fetch_interval_hours: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
              <p className="text-xs text-gray-500 mt-1">
                System will automatically fetch student data every {apiConfig.fetch_interval_hours} hours
              </p>
            </div>
          )}

          <button
            onClick={testAPIConnection}
            disabled={testingAPI}
            className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:bg-gray-400"
          >
            {testingAPI ? <Loader className="w-4 h-4 animate-spin" /> : <TestTube className="w-4 h-4" />}
            Test API Connection
          </button>

          {testResults.api && (
            <div className={`flex items-center gap-2 p-3 rounded-lg ${testResults.api === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
              {testResults.api === 'success' ? <CheckCircle className="w-5 h-5" /> : <XCircle className="w-5 h-5" />}
              {testResults.apiMessage}
            </div>
          )}
        </div>
      </div>

      {/* AI Service Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Phone className="w-6 h-6 text-indigo-600" />
          <h2 className="text-xl font-semibold">AI Service (for Suggestions & Voice Calls)</h2>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              AI Provider
            </label>
            <select
              value={aiConfig.provider}
              onChange={(e) => setAiConfig({ ...aiConfig, provider: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="openai">OpenAI (GPT-4)</option>
              <option value="anthropic">Anthropic (Claude)</option>
            </select>
          </div>

          {aiConfig.provider === 'openai' ? (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                OpenAI API Key
              </label>
              <input
                type="password"
                value={aiConfig.openai_api_key}
                onChange={(e) => setAiConfig({ ...aiConfig, openai_api_key: e.target.value })}
                placeholder="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
          ) : (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Anthropic API Key
              </label>
              <input
                type="password"
                value={aiConfig.anthropic_api_key}
                onChange={(e) => setAiConfig({ ...aiConfig, anthropic_api_key: e.target.value })}
                placeholder="sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
          )}
        </div>
      </div>

      {/* Automation Rules */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center gap-2 mb-4">
          <Clock className="w-6 h-6 text-orange-600" />
          <h2 className="text-xl font-semibold">Automation Rules</h2>
        </div>

        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Call Start Hour (8 AM default)
              </label>
              <input
                type="number"
                min="0"
                max="23"
                value={automationRules.call_start_hour}
                onChange={(e) => setAutomationRules({ ...automationRules, call_start_hour: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Call End Hour (8 PM default)
              </label>
              <input
                type="number"
                min="0"
                max="23"
                value={automationRules.call_end_hour}
                onChange={(e) => setAutomationRules({ ...automationRules, call_end_hour: parseInt(e.target.value) })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Low Grade Threshold (trigger alerts below this grade)
            </label>
            <input
              type="number"
              min="0"
              max="100"
              value={automationRules.low_grade_threshold}
              onChange={(e) => setAutomationRules({ ...automationRules, low_grade_threshold: parseFloat(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Absence Call Before (hour - 12 PM default)
            </label>
            <input
              type="number"
              min="0"
              max="23"
              value={automationRules.absence_call_before_hour}
              onChange={(e) => setAutomationRules({ ...automationRules, absence_call_before_hour: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">
              If a student is absent, make a call before this hour (e.g., 12 = call before noon)
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Timezone
            </label>
            <input
              type="text"
              value={automationRules.timezone}
              onChange={(e) => setAutomationRules({ ...automationRules, timezone: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              placeholder="America/New_York"
            />
          </div>

          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={automationRules.enable_grade_alerts}
                onChange={(e) => setAutomationRules({ ...automationRules, enable_grade_alerts: e.target.checked })}
                className="w-4 h-4 text-blue-600 rounded"
              />
              <label className="text-sm font-medium text-gray-700">
                Enable Low Grade Alerts (call when grade drops below threshold)
              </label>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={automationRules.enable_absence_alerts}
                onChange={(e) => setAutomationRules({ ...automationRules, enable_absence_alerts: e.target.checked })}
                className="w-4 h-4 text-blue-600 rounded"
              />
              <label className="text-sm font-medium text-gray-700">
                Enable Absence Alerts (call when student is absent)
              </label>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={automationRules.enable_improvement_alerts}
                onChange={(e) => setAutomationRules({ ...automationRules, enable_improvement_alerts: e.target.checked })}
                className="w-4 h-4 text-blue-600 rounded"
              />
              <label className="text-sm font-medium text-gray-700">
                Enable Improvement Alerts (notify when grades improve)
              </label>
            </div>
          </div>

          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 flex gap-2">
            <AlertTriangle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
            <div className="text-sm text-yellow-800">
              <p className="font-semibold mb-1">Important Notes:</p>
              <ul className="list-disc list-inside space-y-1">
                <li>Voice calls will only be made between {automationRules.call_start_hour}:00 and {automationRules.call_end_hour}:00 local time</li>
                <li>Absence calls will be made before {automationRules.absence_call_before_hour}:00 on the same day</li>
                <li>Low grade alerts trigger when predicted grade falls below {automationRules.low_grade_threshold}%</li>
                <li>All times are in timezone: {automationRules.timezone}</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <button
          onClick={saveConfiguration}
          disabled={saving}
          className="w-full flex items-center justify-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 font-semibold"
        >
          {saving ? (
            <>
              <Loader className="w-5 h-5 animate-spin" />
              Saving Configuration...
            </>
          ) : (
            <>
              <Save className="w-5 h-5" />
              Save All Configuration
            </>
          )}
        </button>

        {saveMessage && (
          <div className={`mt-4 p-3 rounded-lg text-center font-medium ${
            saveMessage.startsWith('✓') ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
          }`}>
            {saveMessage}
          </div>
        )}
      </div>
    </div>
  );
};

export default SetupConfiguration;
