import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Save, Bell, Mail, Phone, MessageSquare, Settings, Users, Activity, Calendar, Send, Megaphone, ChevronDown } from 'lucide-react';

const AutomationDashboard = () => {
  const [automationStatus, setAutomationStatus] = useState(null);
  const [settings, setSettings] = useState(null);
  const [parents, setParents] = useState([]);
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('status');
  const [saveMessage, setSaveMessage] = useState('');
  const [testEmail, setTestEmail] = useState('');
  const [includeCalendar, setIncludeCalendar] = useState(false);
  const [testingEmail, setTestingEmail] = useState(false);
  const [testResult, setTestResult] = useState('');
  // Broadcast state
  const [classes, setClasses] = useState([]);
  const [selectedClass, setSelectedClass] = useState('');
  const [recipients, setRecipients] = useState([]);
  const [loadingRecipients, setLoadingRecipients] = useState(false);
  const [broadcastSubject, setBroadcastSubject] = useState('Grade Update');
  const [broadcastSending, setBroadcastSending] = useState(false);
  const [broadcastResult, setBroadcastResult] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchAutomationData();
  }, []);

  const fetchAutomationData = async () => {
    try {
      const [statusRes, settingsRes, parentsRes, logsRes] = await Promise.all([
        fetch('http://localhost:5000/api/automation/status'),
        fetch('http://localhost:5000/api/automation/settings'),
        fetch('http://localhost:5000/api/automation/parents'),
        fetch('http://localhost:5000/api/automation/logs?limit=50')
      ]);

      const statusData = await statusRes.json();
      const settingsData = await settingsRes.json();
      const parentsData = await parentsRes.json();
      const logsData = await logsRes.json();

      setAutomationStatus(statusData);
      setSettings(settingsData);
      setParents(parentsData.parents || []);
      setLogs(logsData.logs || []);
      setLoading(false);
      // Fetch classes for broadcast
      try {
        const classesRes = await fetch('http://localhost:5000/api/automation/classes');
        if (classesRes.ok) {
          const classesData = await classesRes.json();
          setClasses(classesData.classes || []);
        } else {
          // Fallback: derive classes from parent list if endpoint not available
          const map = new Map();
          (parentsData.parents || []).forEach(p => {
            const key = p.class_id || p.class_name || 'Unspecified';
            if (!map.has(key)) map.set(key, { class_id: p.class_id || '', class_name: p.class_name || 'Unspecified', parent_count: 0 });
            map.get(key).parent_count += 1;
          });
          setClasses(Array.from(map.values()));
        }
      } catch (e) {
        // Fallback on error
        const map = new Map();
        (parentsData.parents || []).forEach(p => {
          const key = p.class_id || p.class_name || 'Unspecified';
          if (!map.has(key)) map.set(key, { class_id: p.class_id || '', class_name: p.class_name || 'Unspecified', parent_count: 0 });
          map.get(key).parent_count += 1;
        });
        setClasses(Array.from(map.values()));
      }
    } catch (error) {
      console.error('Error fetching automation data:', error);
      setLoading(false);
    }
  };

  const saveSettings = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/automation/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      });

      if (response.ok) {
        setSaveMessage('✓ Settings saved successfully!');
        setTimeout(() => setSaveMessage(''), 3000);
        fetchAutomationData();
      }
    } catch (error) {
      setSaveMessage('✗ Error saving settings');
    }
  };

  const updateSetting = (field, value) => {
    setSettings(prev => ({ ...prev, [field]: value }));
  };

  const testEmailWithCalendar = async () => {
    if (!testEmail) {
      setTestResult('❌ Please enter an email address');
      return;
    }

    setTestingEmail(true);
    setTestResult('');

    try {
      const response = await fetch('http://localhost:5000/api/automation/test-email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: testEmail,
          include_calendar: includeCalendar
        })
      });

      const data = await response.json();

      if (data.success) {
        setTestResult(`✅ Test email sent successfully! ${includeCalendar ? 'Check your email for the calendar invite.' : ''}`);
      } else {
        setTestResult(`❌ Error: ${data.error || 'Failed to send email'}`);
      }
    } catch (error) {
      setTestResult(`❌ Error: ${error.message}`);
    } finally {
      setTestingEmail(false);
    }
  };

  const loadRecipients = async (clsId) => {
    try {
      setLoadingRecipients(true);
      setRecipients([]);
      const url = new URL('http://localhost:5000/api/automation/recipients');
      if (clsId) url.searchParams.set('class_id', clsId);
      const res = await fetch(url);
      const data = await res.json();
      setRecipients(data.recipients || []);
    } catch (e) {
      console.error('Failed to load recipients', e);
    } finally {
      setLoadingRecipients(false);
    }
  };

  const sendBroadcast = async () => {
    setBroadcastSending(true);
    setBroadcastResult(null);
    try {
      const res = await fetch('http://localhost:5000/api/automation/broadcast/email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          class_id: selectedClass || undefined,
          subject: broadcastSubject || undefined,
          include_calendar: false
        })
      });
      const data = await res.json();
      setBroadcastResult(data);
    } catch (e) {
      setBroadcastResult({ success: false, error: e.message });
    } finally {
      setBroadcastSending(false);
      fetchAutomationData();
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-purple-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">🤖 Automation Control Center</h1>
          <p className="text-gray-600">Manage automated parent notifications and communication</p>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-sm mb-6">
          <div className="border-b border-gray-200">
            <nav className="flex -mb-px">
              {[
                { id: 'status', label: 'Status', icon: Activity },
                { id: 'settings', label: 'Settings', icon: Settings },
                { id: 'parents', label: 'Parents', icon: Users },
                { id: 'logs', label: 'Communication Logs', icon: MessageSquare }
              ].map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-6 py-4 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-purple-600 text-purple-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <tab.icon className="w-4 h-4" />
                  {tab.label}
                </button>
              ))}
            </nav>
          </div>
        </div>

        {/* Status Tab */}
        {activeTab === 'status' && automationStatus && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Email Status */}
            <div
              className="bg-white rounded-lg shadow-sm p-6 cursor-pointer hover:shadow-md transition"
              onClick={() => navigate('/automation/email-broadcast')}
              title="Open Email Broadcast"
            >
              <div className="flex items-center justify-between mb-4">
                <Mail className="w-8 h-8 text-blue-600" />
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  automationStatus.configured_services?.email?.length > 0 || automationStatus.validation.email ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {automationStatus.configured_services?.email?.length > 0 || automationStatus.validation.email ? 'Configured' : 'Not Configured'}
                </span>
              </div>
              <h3 className="text-lg font-semibold text-gray-900">Email</h3>
              {automationStatus.configured_services?.email?.length > 0 ? (
                <>
                  <p className="text-sm text-gray-500 mt-1">
                    Service: {automationStatus.configured_services.email[0].name}
                  </p>
                  {automationStatus.configured_services.email.length > 1 && (
                    <p className="text-xs text-gray-400 mt-1">
                      +{automationStatus.configured_services.email.length - 1} more
                    </p>
                  )}
                </>
              ) : (
                <p className="text-sm text-gray-500 mt-1">
                  Service: {automationStatus.config.email_service || 'None'}
                </p>
              )}
              <p className="text-sm text-gray-500">
                Status: {automationStatus.config.features.auto_email ? 'Enabled' : 'Disabled'}
              </p>
              <div className="pt-3">
                <button
                  onClick={(e) => { e.stopPropagation(); navigate('/automation/email-broadcast'); }}
                  className="text-blue-700 hover:text-blue-900 underline text-sm"
                >
                  Open Email Broadcast
                </button>
              </div>
            </div>

            {/* SMS Status */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <MessageSquare className="w-8 h-8 text-green-600" />
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  automationStatus.configured_services?.sms?.length > 0 || automationStatus.validation.sms ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {automationStatus.configured_services?.sms?.length > 0 || automationStatus.validation.sms ? 'Configured' : 'Not Configured'}
                </span>
              </div>
              <h3 className="text-lg font-semibold text-gray-900">SMS</h3>
              {automationStatus.configured_services?.sms?.length > 0 ? (
                <>
                  <p className="text-sm text-gray-500 mt-1">
                    Service: {automationStatus.configured_services.sms[0].name}
                  </p>
                  {automationStatus.configured_services.sms.length > 1 && (
                    <p className="text-xs text-gray-400 mt-1">
                      +{automationStatus.configured_services.sms.length - 1} more
                    </p>
                  )}
                </>
              ) : (
                <p className="text-sm text-gray-500 mt-1">
                  Service: {automationStatus.config.sms_service || 'None'}
                </p>
              )}
              <p className="text-sm text-gray-500">
                Status: {automationStatus.config.features.auto_sms ? 'Enabled' : 'Disabled'}
              </p>
            </div>

            {/* Voice Status */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <Phone className="w-8 h-8 text-purple-600" />
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  automationStatus.configured_services?.sms?.length > 0 || automationStatus.validation.voice ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {automationStatus.configured_services?.sms?.length > 0 || automationStatus.validation.voice ? 'Configured' : 'Not Configured'}
                </span>
              </div>
              <h3 className="text-lg font-semibold text-gray-900">Voice Calls</h3>
              {automationStatus.configured_services?.sms?.length > 0 ? (
                <>
                  <p className="text-sm text-gray-500 mt-1">
                    Service: {automationStatus.configured_services.sms[0].name}
                  </p>
                  {automationStatus.configured_services.sms.length > 1 && (
                    <p className="text-xs text-gray-400 mt-1">
                      +{automationStatus.configured_services.sms.length - 1} more
                    </p>
                  )}
                </>
              ) : (
                <p className="text-sm text-gray-500 mt-1">
                  Service: {automationStatus.config.voice_service || 'None'}
                </p>
              )}
              <p className="text-sm text-gray-500">
                Status: {automationStatus.config.features.auto_voice ? 'Enabled' : 'Disabled'}
              </p>
            </div>

            {/* AI Status */}
            <div className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <Bell className="w-8 h-8 text-orange-600" />
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  automationStatus.configured_services?.ai?.length > 0 || automationStatus.validation.ai_suggestions ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                }`}>
                  {automationStatus.configured_services?.ai?.length > 0 || automationStatus.validation.ai_suggestions ? 'Configured' : 'Not Configured'}
                </span>
              </div>
              <h3 className="text-lg font-semibold text-gray-900">AI Suggestions</h3>
              {automationStatus.configured_services?.ai?.length > 0 ? (
                <>
                  <p className="text-sm text-gray-500 mt-1">
                    Provider: {automationStatus.configured_services.ai[0].name}
                  </p>
                  {automationStatus.configured_services.ai.length > 1 && (
                    <p className="text-xs text-gray-400 mt-1">
                      +{automationStatus.configured_services.ai.length - 1} more
                    </p>
                  )}
                </>
              ) : (
                <>
                  <p className="text-sm text-gray-500 mt-1">
                    Provider: {automationStatus.config.llm_provider}
                  </p>
                  <p className="text-sm text-gray-500">
                    Model: {automationStatus.config.llm_model}
                  </p>
                </>
              )}
            </div>

            {/* Scheduler Info */}
            <div className="col-span-full bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg shadow-sm p-6 text-white">
              <h3 className="text-xl font-semibold mb-2">📅 Batch Schedule</h3>
              <p className="text-purple-100">
                Daily notifications at {automationStatus.config.batch_time}
              </p>
              <p className="text-sm text-purple-100 mt-2">
                Scheduler Status: {automationStatus.scheduler.running ? '✓ Running' : '✗ Stopped'}
              </p>
            </div>

            {/* Test Email with Calendar */}
            <div className="col-span-full bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-center gap-3 mb-4">
                <Calendar className="w-6 h-6 text-purple-600" />
                <h3 className="text-xl font-semibold text-gray-900">📧 Test Email & Calendar Integration</h3>
              </div>
              
              <div className="max-w-2xl">
                <p className="text-gray-600 mb-4">
                  Send a test email to yourself to see how notifications look. 
                  {' '}Optionally include a calendar invite to test universal calendar integration.
                </p>

                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Your Email Address
                    </label>
                    <input
                      type="email"
                      value={testEmail}
                      onChange={(e) => setTestEmail(e.target.value)}
                      placeholder="your.email@example.com"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent"
                    />
                  </div>

                  <div className="flex items-center gap-3">
                    <input
                      type="checkbox"
                      id="includeCalendar"
                      checked={includeCalendar}
                      onChange={(e) => setIncludeCalendar(e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <label htmlFor="includeCalendar" className="text-gray-700 flex items-center gap-2">
                      <Calendar className="w-4 h-4" />
                      Include Calendar Invite (meeting scheduled 3 days from now at 2 PM)
                    </label>
                  </div>

                  {includeCalendar && (
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                      <p className="text-sm text-blue-900">
                        <strong>📅 Calendar Features:</strong>
                      </p>
                      <ul className="text-sm text-blue-800 mt-2 ml-4 list-disc space-y-1">
                        <li>Works with ALL email systems (Gmail, Outlook, Apple Mail, Yahoo, etc.)</li>
                        <li>Works with ALL calendar apps (Google Calendar, Outlook, Apple Calendar, etc.)</li>
                        <li>One-click to add to your calendar</li>
                        <li>Automatic reminders on all devices</li>
                        <li>Cross-device sync (add on phone → shows on computer)</li>
                      </ul>
                    </div>
                  )}

                  <button
                    onClick={testEmailWithCalendar}
                    disabled={testingEmail || !testEmail}
                    className="flex items-center gap-2 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
                  >
                    {testingEmail ? (
                      <>
                        <div className="animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white"></div>
                        Sending...
                      </>
                    ) : (
                      <>
                        <Send className="w-4 h-4" />
                        Send Test Email
                      </>
                    )}
                  </button>

                  {testResult && (
                    <div className={`p-4 rounded-lg ${
                      testResult.startsWith('✅') 
                        ? 'bg-green-50 border border-green-200 text-green-900' 
                        : 'bg-red-50 border border-red-200 text-red-900'
                    }`}>
                      {testResult}
                    </div>
                  )}

                  {/* Quick link to broadcast panel */}
                  <div className="pt-2 text-sm">
                    <button
                      className="text-purple-700 hover:text-purple-900 underline"
                      onClick={() => setActiveTab('broadcast')}
                    >
                      Or send a broadcast to parents by class →
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Settings Tab */}
        {activeTab === 'settings' && settings && (
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="max-w-2xl">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Automation Settings</h2>

              {/* Communication Channels */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Communication Channels</h3>
                <div className="space-y-4">
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.email_enabled}
                      onChange={(e) => updateSetting('email_enabled', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Enable Email Notifications</span>
                  </label>

                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.sms_enabled}
                      onChange={(e) => updateSetting('sms_enabled', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Enable SMS Notifications</span>
                  </label>

                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.voice_enabled}
                      onChange={(e) => updateSetting('voice_enabled', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Enable Voice Call Notifications</span>
                  </label>

                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.ai_suggestions_enabled}
                      onChange={(e) => updateSetting('ai_suggestions_enabled', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Include AI-Generated Suggestions</span>
                  </label>
                </div>
              </div>

              {/* Notification Triggers */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Notification Triggers</h3>
                <div className="space-y-4">
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.notify_on_prediction}
                      onChange={(e) => updateSetting('notify_on_prediction', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Notify on Every Prediction</span>
                  </label>

                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={settings.notify_on_low_grade}
                      onChange={(e) => updateSetting('notify_on_low_grade', e.target.checked)}
                      className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                    />
                    <span className="ml-3 text-gray-700">Notify on Low Grade (Below Threshold)</span>
                  </label>
                </div>
              </div>

              {/* Thresholds */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Grade Thresholds</h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Low Grade Threshold
                    </label>
                    <input
                      type="number"
                      value={settings.low_grade_threshold}
                      onChange={(e) => updateSetting('low_grade_threshold', parseFloat(e.target.value))}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                      min="0"
                      max="100"
                      step="1"
                    />
                    <p className="text-xs text-gray-500 mt-1">Grades below this trigger urgent notifications</p>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Batch Schedule Hour (24-hour format)
                    </label>
                    <input
                      type="number"
                      value={settings.batch_hour}
                      onChange={(e) => updateSetting('batch_hour', parseInt(e.target.value))}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                      min="0"
                      max="23"
                    />
                    <p className="text-xs text-gray-500 mt-1">Daily batch notifications will be sent at this hour</p>
                  </div>
                </div>
              </div>

              {/* Save Button */}
              <div className="flex items-center gap-4">
                <button
                  onClick={saveSettings}
                  className="flex items-center gap-2 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
                >
                  <Save className="w-4 h-4" />
                  Save Settings
                </button>
                {saveMessage && (
                  <span className={`text-sm ${saveMessage.includes('✓') ? 'text-green-600' : 'text-red-600'}`}>
                    {saveMessage}
                  </span>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Parents Tab */}
        {activeTab === 'parents' && (
          <div className="bg-white rounded-lg shadow-sm p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Parent Contacts ({parents.length})</h2>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Student
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Parent
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Email
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Phone
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {parents.map((parent) => (
                    <tr key={parent.id}>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="text-sm font-medium text-gray-900">{parent.student_name}</div>
                        <div className="text-sm text-gray-500">{parent.student_id}</div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {parent.parent_name}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {parent.email || 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {parent.phone || 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          parent.automation_enabled
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {parent.automation_enabled ? 'Enabled' : 'Disabled'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Broadcast Tab */}
        {activeTab === 'broadcast' && (
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center gap-3 mb-6">
              <Megaphone className="w-6 h-6 text-blue-600" />
              <h2 className="text-2xl font-bold text-gray-900">Broadcast to Parents</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="md:col-span-2">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Class</label>
                    <div className="relative">
                      <select
                        className="w-full appearance-none px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent"
                        value={selectedClass}
                        onChange={(e) => { setSelectedClass(e.target.value); loadRecipients(e.target.value); }}
                      >
                        <option value="">All Classes</option>
                        {classes.map(c => (
                          <option key={c.class_id || c.class_name} value={c.class_id || ''}>
                            {c.class_name} {c.parent_count ? `(${c.parent_count})` : ''}
                          </option>
                        ))}
                      </select>
                      <ChevronDown className="w-4 h-4 text-gray-400 absolute right-3 top-3 pointer-events-none" />
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Email Subject</label>
                    <input
                      type="text"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent"
                      value={broadcastSubject}
                      onChange={(e) => setBroadcastSubject(e.target.value)}
                      placeholder="Grade Update"
                    />
                  </div>
                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => loadRecipients(selectedClass)}
                      className="px-4 py-2 border rounded-lg text-gray-700 hover:bg-gray-50"
                    >
                      Refresh Recipients
                    </button>
                    <button
                      onClick={sendBroadcast}
                      disabled={broadcastSending || (recipients.length === 0 && !selectedClass)}
                      className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                    >
                      {broadcastSending ? 'Sending…' : 'Send Broadcast'}
                    </button>
                  </div>
                  {broadcastResult && (
                    <div className={`p-4 rounded-lg ${broadcastResult.success ? 'bg-green-50 border border-green-200 text-green-900' : 'bg-red-50 border border-red-200 text-red-900'}`}>
                      {broadcastResult.success ? (
                        <div>
                          <p className="font-semibold">Broadcast complete</p>
                          <p>Requested: {broadcastResult.requested} • Sent: {broadcastResult.sent} • Failed: {broadcastResult.failed}</p>
                        </div>
                      ) : (
                        <p>Error: {broadcastResult.error}</p>
                      )}
                    </div>
                  )}
                </div>
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Recipients Preview</h3>
                <div className="text-sm text-gray-600 mb-2">{loadingRecipients ? 'Loading…' : `${recipients.length} recipients`}</div>
                <div className="max-h-64 overflow-auto border rounded-lg">
                  <ul className="divide-y">
                    {recipients.map(r => (
                      <li key={`${r.student_id}-${r.email}`} className="px-3 py-2 text-sm">
                        <div className="font-medium text-gray-900">{r.parent_name}</div>
                        <div className="text-gray-600">{r.email}</div>
                        <div className="text-gray-500">{r.student_name} • {r.student_id}</div>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Logs Tab */}
        {activeTab === 'logs' && (
          <div className="bg-white rounded-lg shadow-sm p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Communication Logs ({logs.length})</h2>
            <div className="space-y-4">
              {logs.map((log) => (
                <div key={log.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className={`px-2 py-1 text-xs font-semibold rounded ${
                          log.type === 'email' ? 'bg-blue-100 text-blue-800' :
                          log.type === 'sms' ? 'bg-green-100 text-green-800' :
                          'bg-purple-100 text-purple-800'
                        }`}>
                          {log.type.toUpperCase()}
                        </span>
                        <span className={`px-2 py-1 text-xs font-semibold rounded ${
                          log.status === 'sent' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                        }`}>
                          {log.status}
                        </span>
                      </div>
                      <h3 className="font-semibold text-gray-900">{log.student_name}</h3>
                      <p className="text-sm text-gray-600">
                        Grade: {log.predicted_grade?.toFixed(1)} ({log.grade_letter})
                      </p>
                      <p className="text-sm text-gray-500">
                        To: {log.recipient}
                      </p>
                      {log.error_message && (
                        <p className="text-sm text-red-600 mt-1">Error: {log.error_message}</p>
                      )}
                    </div>
                    <div className="text-right text-sm text-gray-500">
                      {new Date(log.sent_at).toLocaleString()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AutomationDashboard;
