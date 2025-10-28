import React, { useState, useEffect } from 'react';
import { 
  Plus, 
  Trash2, 
  Settings, 
  TestTube,
  CheckCircle,
  XCircle,
  Loader,
  Save,
  Copy,
  Globe,
  Key,
  Code,
  Database,
  Mail,
  MessageSquare,
  Brain,
  Zap
} from 'lucide-react';

// Simple inline Endpoint Editor component for generic APIs
const EndpointEditor = ({ newService, setNewService }) => {
  const [draft, setDraft] = useState({ name: '', method: 'GET', path: '/', body: '' });

  const endpointsObj = newService.config.endpoints || {};
  const endpointEntries = Object.entries(endpointsObj);

  const addEndpoint = () => {
    if (!draft.name) return;
    const payload = { method: draft.method, path: draft.path || '/', body: draft.body ? draft.body : undefined };
    setNewService(prev => ({
      ...prev,
      config: { ...prev.config, endpoints: { ...(prev.config.endpoints || {}), [draft.name]: payload } }
    }));
    setDraft({ name: '', method: 'GET', path: '/', body: '' });
  };

  const removeEndpoint = (name) => {
    const copy = { ...(newService.config.endpoints || {}) };
    delete copy[name];
    setNewService(prev => ({ ...prev, config: { ...prev.config, endpoints: copy } }));
  };

  return (
    <div className="space-y-3">
      <div className="grid grid-cols-1 md:grid-cols-5 gap-2 items-end">
        <div className="md:col-span-2">
          <label className="block text-sm text-gray-700 mb-1">Name</label>
          <input className="w-full px-3 py-2 border rounded" value={draft.name} onChange={(e)=> setDraft(d => ({...d, name: e.target.value}))} placeholder="ping" />
        </div>
        <div>
          <label className="block text-sm text-gray-700 mb-1">Method</label>
          <select className="w-full px-3 py-2 border rounded" value={draft.method} onChange={(e)=> setDraft(d=> ({...d, method: e.target.value}))}>
            {['GET','POST','PUT','PATCH','DELETE'].map(m=> <option key={m} value={m}>{m}</option>)}
          </select>
        </div>
        <div className="md:col-span-2">
          <label className="block text-sm text-gray-700 mb-1">Path</label>
          <input className="w-full px-3 py-2 border rounded" value={draft.path} onChange={(e)=> setDraft(d=> ({...d, path: e.target.value}))} placeholder="/v1/ping" />
        </div>
      </div>
      <div>
        <label className="block text-sm text-gray-700 mb-1">Body (JSON, optional)</label>
        <textarea className="w-full px-3 py-2 border rounded font-mono text-sm" rows={4} value={draft.body} onChange={(e)=> setDraft(d=> ({...d, body: e.target.value}))} placeholder='{"key":"value"}' />
      </div>
      <button type="button" onClick={addEndpoint} className="px-3 py-2 bg-gray-100 hover:bg-gray-200 rounded">Add Endpoint</button>

      {endpointEntries.length > 0 && (
        <div className="mt-3 border rounded">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50">
                <th className="text-left p-2">Name</th>
                <th className="text-left p-2">Method</th>
                <th className="text-left p-2">Path</th>
                <th className="p-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {endpointEntries.map(([name, ep]) => (
                <tr key={name} className="border-t">
                  <td className="p-2 font-mono">{name}</td>
                  <td className="p-2">{ep.method}</td>
                  <td className="p-2 font-mono">{ep.path}</td>
                  <td className="p-2 text-right">
                    <button type="button" onClick={() => removeEndpoint(name)} className="text-red-600 hover:underline">Remove</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

const UniversalServiceSetup = () => {
  const [services, setServices] = useState([]);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingService, setEditingService] = useState(null);
  const [testingService, setTestingService] = useState(null);
  const [testResults, setTestResults] = useState({});
  const [isUsingPreset, setIsUsingPreset] = useState(false); // Track if preset selected
  const [isIdentifying, setIsIdentifying] = useState(false); // Track if identifying key
  const [identificationResult, setIdentificationResult] = useState(null); // Store identified service info
  const [overrideBaseUrl, setOverrideBaseUrl] = useState(false); // Allow manual base URL when needed

  // Available services - just select from dropdown!
  const [availableServices] = useState({
    email: [
      { name: 'Custom (Generic)', value: 'custom' },
      { name: 'MailerSend', value: 'mailersend' },
      { name: 'Resend', value: 'resend' },
      { name: 'SendGrid', value: 'sendgrid' },
      { name: 'Mailgun', value: 'mailgun' },
      { name: 'AWS SES', value: 'aws_ses' },
      { name: 'Postmark', value: 'postmark' },
      { name: 'Brevo (Sendinblue)', value: 'brevo' },
      { name: 'SparkPost', value: 'sparkpost' },
      { name: 'Mailjet', value: 'mailjet' },
      { name: 'Elastic Email', value: 'elastic_email' }
    ],
    school: [
      { name: 'Custom (Generic)', value: 'custom' },
      { name: 'PowerSchool', value: 'powerschool' },
      { name: 'Canvas LMS', value: 'canvas' },
      { name: 'Blackboard Learn', value: 'blackboard' },
      { name: 'Google Classroom', value: 'google_classroom' },
      { name: 'Moodle', value: 'moodle' },
      { name: 'Infinite Campus', value: 'infinite_campus' },
      { name: 'Schoology', value: 'schoology' },
      { name: 'Edmodo', value: 'edmodo' },
      { name: 'D2L Brightspace', value: 'brightspace' }
    ],
    ai: [
      { name: 'Custom (Generic)', value: 'custom' },
      { name: 'OpenAI (GPT-4)', value: 'openai' },
      { name: 'Anthropic Claude', value: 'anthropic' },
      { name: 'Google AI (Gemini)', value: 'google_ai' },
      { name: 'Cohere', value: 'cohere' },
      { name: 'Hugging Face', value: 'huggingface' },
      { name: 'Azure OpenAI', value: 'azure_openai' },
      { name: 'AWS Bedrock', value: 'aws_bedrock' },
      { name: 'Mistral AI', value: 'mistral' },
      { name: 'Perplexity AI', value: 'perplexity' }
    ],
    sms: [
      { name: 'Custom (Generic)', value: 'custom' },
      { name: 'Twilio', value: 'twilio' },
      { name: 'Vonage (Nexmo)', value: 'vonage' },
      { name: 'AWS SNS', value: 'aws_sns' },
      { name: 'MessageBird', value: 'messagebird' },
      { name: 'Plivo', value: 'plivo' },
      { name: 'Bandwidth', value: 'bandwidth' },
      { name: 'Azure SMS', value: 'azure_sms' }
    ]
  });

  const [newService, setNewService] = useState({
    service_type: 'email',
    service_id: '',
    preset: '',
    config: {
      service_name: '',
      base_url: '',
      authentication: {
        type: 'api_key',
        api_key: '',
        key_name: 'X-API-Key',
        username: '',
        password: '',
        custom_headers: {}
      },
      request_format: 'json',
      response_format: 'json',
      endpoints: {},
      field_mapping: {},
      custom_headers: {},
      defaults: { from: '' }
    }
  });

  useEffect(() => {
    loadServices();
  }, []);

  const loadServices = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/universal/services');
      if (response.ok) {
        const data = await response.json();
        setServices(data.services || []);
      }
    } catch (error) {
      console.error('Error loading services:', error);
    }
  };

  const handleServiceSelect = (serviceName) => {
    // Auto-generate service ID from service name
    const autoId = `${serviceName}_${Date.now()}`;
    
    setNewService(prev => ({
      ...prev,
      preset: serviceName,  // Use selected service as preset
      service_id: autoId,
      config: {
        ...prev.config,
        // URL will be auto-configured on backend based on serviceName!
      }
    }));
    
    // 'custom' is a non-preset generic service; require user-provided base URL
    setIsUsingPreset(serviceName !== 'custom');  // Mark that URL is automatic only for known presets
    setOverrideBaseUrl(serviceName === 'custom');
  };

  // NEW: Automatically identify service from API key
  const identifyAPIKey = async (apiKey) => {
    if (!apiKey || apiKey.length < 8) {
      setIdentificationResult(null);
      return;
    }

    setIsIdentifying(true);
    
    try {
      const response = await fetch('http://localhost:5000/api/universal/identify-key', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ api_key: apiKey })
      });

      if (response.ok) {
        const result = await response.json();
        
        if (result.identified) {
          setIdentificationResult(result);
          
          // Auto-configure service based on identification
          const autoId = `${result.service}_${Date.now()}`;
          
          setNewService(prev => ({
            ...prev,
            service_type: result.category,
            preset: result.preset || result.service,
            service_id: autoId,
            config: {
              ...prev.config,
              service_name: result.name,
              base_url: result.base_url || '',
              authentication: {
                ...prev.config.authentication,
                api_key: apiKey
              }
            }
          }));
          
          setIsUsingPreset(true);
          // If base URL wasn't identified, allow user to add it
          setOverrideBaseUrl(!result.base_url);
        } else {
          setIdentificationResult({ identified: false, message: result.message });
          setOverrideBaseUrl(false);
        }
      }
    } catch (error) {
      console.error('Error identifying API key:', error);
      setIdentificationResult({ identified: false, message: 'Failed to identify API key' });
    } finally {
      setIsIdentifying(false);
    }
  };

  // Handle API key input with debouncing
  const handleAPIKeyChange = (apiKey) => {
    setNewService(prev => ({
      ...prev,
      config: {
        ...prev.config,
        authentication: {
          ...prev.config.authentication,
          api_key: apiKey
        }
      }
    }));

    // Debounce identification
    if (window.apiKeyIdentifyTimeout) {
      clearTimeout(window.apiKeyIdentifyTimeout);
    }

    window.apiKeyIdentifyTimeout = setTimeout(() => {
      identifyAPIKey(apiKey);
    }, 800); // Wait 800ms after user stops typing
  };

  const saveService = async () => {
    try {
      // If defaults.from is empty but user typed into a specific field, it's already in state
      const response = await fetch('http://localhost:5000/api/universal/services', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newService)
      });

      if (response.ok) {
        await loadServices();
        setShowAddModal(false);
        resetForm();
      } else {
        const error = await response.json();
        alert(`Error: ${error.error || 'Failed to save service'}`);
      }
    } catch (error) {
      console.error('Error saving service:', error);
      alert('Failed to save service');
    }
  };

  const deleteService = async (serviceType, serviceId) => {
    if (!confirm(`Delete ${serviceId}?`)) return;

    try {
      const response = await fetch(
        `http://localhost:5000/api/universal/services/${serviceType}/${serviceId}`,
        { method: 'DELETE' }
      );

      if (response.ok) {
        await loadServices();
      }
    } catch (error) {
      console.error('Error deleting service:', error);
    }
  };

  const testService = async (serviceType, serviceId) => {
    setTestingService(`${serviceType}_${serviceId}`);
    
    try {
      const response = await fetch(
        `http://localhost:5000/api/universal/services/${serviceType}/${serviceId}/test`,
        { method: 'POST' }
      );

      const result = await response.json();
      setTestResults(prev => ({
        ...prev,
        [`${serviceType}_${serviceId}`]: result
      }));

      setTimeout(() => {
        setTestingService(null);
      }, 3000);
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        [`${serviceType}_${serviceId}`]: { success: false, message: error.message }
      }));
      setTestingService(null);
    }
  };

  const resetForm = () => {
    setNewService({
      service_type: 'email',
      service_id: '',
      preset: '',
      config: {
        service_name: '',
        base_url: '', // Will be auto-filled from preset
        authentication: {
          type: 'api_key',
          api_key: '',
          key_name: 'X-API-Key',
          username: '',
          password: '',
          custom_headers: {}
        },
        request_format: 'json',
        response_format: 'json',
        endpoints: {},
        field_mapping: {},
        custom_headers: {},
        defaults: { from: '' }
      }
    });
    setIsUsingPreset(false); // Track if user selected a preset
    setOverrideBaseUrl(false);
  };

  const getServiceIcon = (type) => {
    switch (type) {
      case 'email': return <Mail className="w-5 h-5" />;
      case 'school': return <Database className="w-5 h-5" />;
      case 'ai': return <Brain className="w-5 h-5" />;
      case 'sms': return <MessageSquare className="w-5 h-5" />;
      default: return <Globe className="w-5 h-5" />;
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          Universal Service Integration
        </h1>
        <p className="text-gray-600">
          Connect ANY service on Earth with just an API key. Email, School Systems, AI, SMS, and more!
        </p>
      </div>

      {/* Add New Service Button */}
      <button
        onClick={() => setShowAddModal(true)}
        className="mb-6 flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
      >
        <Plus className="w-5 h-5" />
        Add New Service
      </button>

      {/* Services List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {services.map((service) => {
          const testKey = `${service.type}_${service.id}`;
          const testResult = testResults[testKey];
          const isTesting = testingService === testKey;

          return (
            <div key={testKey} className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-blue-100 rounded-lg">
                    {getServiceIcon(service.type)}
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-800">{service.name}</h3>
                    <p className="text-sm text-gray-500 capitalize">{service.type} Service</p>
                  </div>
                </div>
                <button
                  onClick={() => deleteService(service.type, service.id)}
                  className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-2 mb-4">
                <div className="text-sm">
                  <span className="text-gray-500">ID:</span>
                  <span className="ml-2 font-mono text-gray-700">{service.id}</span>
                </div>
                <div className="text-sm">
                  <span className="text-gray-500">URL:</span>
                  <span className="ml-2 text-gray-700 truncate block">{service.url}</span>
                </div>
                <div className="text-sm">
                  <span className="text-gray-500">Auth:</span>
                  <span className="ml-2 text-gray-700">{service.auth_type}</span>
                </div>
              </div>

              {/* Test Result */}
              {testResult && (
                <div className={`mb-4 p-3 rounded-lg ${testResult.success ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
                  <div className="flex items-center gap-2">
                    {testResult.success ? (
                      <CheckCircle className="w-4 h-4 text-green-600" />
                    ) : (
                      <XCircle className="w-4 h-4 text-red-600" />
                    )}
                    <span className={`text-sm ${testResult.success ? 'text-green-700' : 'text-red-700'}`}>
                      {testResult.message || (testResult.success ? 'Working!' : 'Failed')}
                    </span>
                  </div>
                </div>
              )}

              {/* Test Button */}
              <button
                onClick={() => testService(service.type, service.id)}
                disabled={isTesting}
                className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
              >
                {isTesting ? (
                  <>
                    <Loader className="w-4 h-4 animate-spin" />
                    Testing...
                  </>
                ) : (
                  <>
                    <TestTube className="w-4 h-4" />
                    Test Connection
                  </>
                )}
              </button>
            </div>
          );
        })}
      </div>

      {services.length === 0 && (
        <div className="text-center py-12 bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
          <Globe className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-700 mb-2">No Services Connected</h3>
          <p className="text-gray-500 mb-4">
            Add your first service to get started!
          </p>
          <button
            onClick={() => setShowAddModal(true)}
            className="inline-flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <Plus className="w-5 h-5" />
            Add Service
          </button>
        </div>
      )}

      {/* Add Service Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50 overflow-y-auto">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-gray-200 sticky top-0 bg-white">
              <h2 className="text-2xl font-bold text-gray-800">Add New Service</h2>
              <p className="text-gray-600 mt-1">Connect any service on Earth with just an API key</p>
            </div>

            <div className="p-6 space-y-6">
              {/* API KEY FIRST - Most Important! */}
              <div className="bg-gradient-to-r from-blue-50 to-indigo-50 p-6 rounded-xl border-2 border-blue-200">
                <label className="block text-lg font-bold text-gray-800 mb-3">
                  🔑 Paste Your API Key
                  <span className="text-sm font-normal text-gray-600 ml-3">
                    We'll identify the service automatically!
                  </span>
                </label>
                <input
                  type="text"
                  value={newService.config.authentication.api_key}
                  onChange={(e) => handleAPIKeyChange(e.target.value)}
                  placeholder="Paste any API key here... (e.g., re_xxx, sk-xxx, SG.xxx)"
                  className="w-full px-4 py-4 text-lg border-2 border-blue-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono"
                />
                
                {/* Identification Status */}
                {isIdentifying && (
                  <div className="mt-3 flex items-center gap-2 text-blue-600">
                    <Loader className="w-4 h-4 animate-spin" />
                    <span className="text-sm">Identifying service...</span>
                  </div>
                )}
                
                {identificationResult && identificationResult.identified && (
                  <div className="mt-3 p-4 bg-green-50 border-2 border-green-300 rounded-lg">
                    <div className="flex items-start gap-3">
                      <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0 mt-0.5" />
                      <div className="flex-1">
                        <p className="font-bold text-green-800 text-lg mb-1">
                          ✨ Identified: {identificationResult.name}
                        </p>
                        <div className="space-y-1 text-sm">
                          <p className="text-green-700">
                            <span className="font-semibold">Category:</span> {identificationResult.category}
                          </p>
                          <p className="text-green-700">
                            <span className="font-semibold">Confidence:</span> {identificationResult.confidence}% ({identificationResult.confidence_level})
                          </p>
                          {identificationResult.base_url && (
                            <p className="text-green-700 truncate">
                              <span className="font-semibold">Base URL:</span> {identificationResult.base_url}
                            </p>
                          )}
                        </div>
                        {identificationResult.alternatives && identificationResult.alternatives.length > 0 && (
                          <p className="text-xs text-green-600 mt-2">
                            <span className="font-semibold">Also possible:</span> {identificationResult.alternatives.map(a => a.name).join(', ')}
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                {/* Base URL input directly under API Key when not auto-detected or identification failed */}
                {(
                  (identificationResult && identificationResult.identified && !identificationResult.base_url) ||
                  (identificationResult && !identificationResult.identified) ||
                  (isUsingPreset && !newService.config.base_url)
                ) && (
                  <div className="mt-3">
                    <label className="block text-sm font-semibold text-gray-700 mb-1">Base URL</label>
                    <input
                      type="text"
                      value={newService.config.base_url}
                      onChange={(e) => setNewService(prev => ({
                        ...prev,
                        service_id: prev.service_id || `${prev.service_type || 'service'}_${Date.now()}`,
                        preset: prev.preset, // unchanged
                        config: { ...prev.config, base_url: e.target.value }
                      }))}
                      placeholder="https://api.service.com/v1"
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <p className="text-xs text-gray-600 mt-1">
                      We couldn’t detect a Base URL. Please enter the API base endpoint. You can still save and use this even without a preset.
                    </p>
                  </div>
                )}
                
                {identificationResult && !identificationResult.identified && (
                  <div className="mt-3 p-3 bg-yellow-50 border border-yellow-300 rounded-lg">
                    <div className="flex items-center gap-2 text-yellow-800">
                      <XCircle className="w-4 h-4" />
                      <span className="text-sm">
                        {identificationResult.message || 'Could not identify service. Please select manually below.'}
                      </span>
                    </div>
                  </div>
                )}
              </div>

              {/* Manual Selection (Optional - only if not auto-identified) */}
              {(!identificationResult || !identificationResult.identified) && (
                <>
                  {/* Service Type Selection */}
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">
                      Service Type
                      <span className="text-xs text-gray-500 ml-2">(Manual selection)</span>
                    </label>
                    <select
                      value={newService.service_type}
                      onChange={(e) => {
                        setNewService({ ...newService, service_type: e.target.value, preset: '', service_id: '' });
                        setIsUsingPreset(false);
                      }}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="email">📧 Email Service</option>
                      <option value="school">🏫 School Management System</option>
                      <option value="ai">🤖 AI Service</option>
                      <option value="sms">📱 SMS/Messaging Service</option>
                    </select>
                  </div>

                  {/* Service Selection - Simple Dropdown! */}
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">
                      Select Service
                      <span className="text-xs text-gray-500 ml-2">
                        URL is configured automatically!
                      </span>
                    </label>
                    <select
                      value={newService.preset}
                      onChange={(e) => handleServiceSelect(e.target.value)}
                      className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-base"
                    >
                      <option value="">-- Choose a service --</option>
                      {availableServices[newService.service_type]?.map((service) => (
                        <option key={service.value} value={service.value}>
                          {service.name}
                        </option>
                      ))}
                    </select>
                    {newService.preset && (
                      <div className="mt-2 p-3 bg-green-50 border border-green-200 rounded-lg">
                        <div className="flex items-center gap-2 text-green-700">
                          <CheckCircle className="w-4 h-4" />
                          <span className="text-sm font-semibold">
                            ✨ URL will be configured automatically for {availableServices[newService.service_type]?.find(s => s.value === newService.preset)?.name}
                          </span>
                        </div>
                      </div>
                    )}
                  </div>
                </>
              )}

              {/* Service ID - Auto-generated, read-only */}
              {(newService.preset || (identificationResult && identificationResult.identified)) && (
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Service ID
                    <span className="text-xs text-green-600 ml-2">
                      ✓ Auto-generated
                    </span>
                  </label>
                  <input
                    type="text"
                    value={newService.service_id}
                    readOnly
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-gray-50 text-gray-600 cursor-not-allowed"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    This unique ID identifies your service instance
                  </p>
                </div>
              )}

              {/* Default From Email for Email Services */}
              {newService.service_type === 'email' && (
                <div>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Default From Email (optional)
                  </label>
                  <input
                    type="email"
                    value={newService.config.defaults?.from || ''}
                    onChange={(e) => setNewService(s => ({
                      ...s,
                      config: {
                        ...s.config,
                        defaults: { ...(s.config.defaults || {}), from: e.target.value }
                      }
                    }))}
                    placeholder="notices@yourdomain.com"
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Used as the From address when sending via this provider. For Resend, this must be a verified domain.
                  </p>
                </div>
              )}

              {/* Advanced Configuration (Optional) */}
              <details className="border border-gray-200 rounded-lg">
                <summary className="px-4 py-3 bg-gray-50 cursor-pointer font-semibold text-gray-700 flex items-center gap-2">
                  <Code className="w-4 h-4" />
                  Advanced Configuration (Optional)
                </summary>
                
                <div className="p-4 space-y-4">
                  {/* Base URL - Only show for custom/non-preset services */}
                  {(isUsingPreset && !overrideBaseUrl) ? (
                    <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2 text-green-700">
                          <CheckCircle className="w-5 h-5" />
                          <span className="font-semibold">URL Auto-Configured</span>
                        </div>
                        <button
                          type="button"
                          onClick={() => setOverrideBaseUrl(true)}
                          className="text-xs px-2 py-1 border border-green-300 rounded text-green-700 hover:bg-green-100"
                        >
                          {newService.config.base_url ? 'Edit Base URL' : 'Add Base URL'}
                        </button>
                      </div>
                      <p className="text-sm text-green-600">
                        The system uses the official API endpoint for {newService.preset}. If you need a custom endpoint, click “{newService.config.base_url ? 'Edit Base URL' : 'Add Base URL'}”.
                      </p>
                      {newService.config.base_url && (
                        <p className="text-xs text-green-700 mt-2 truncate">
                          <span className="font-semibold">Current:</span> {newService.config.base_url}
                        </p>
                      )}
                    </div>
                  ) : (
                    <div>
                      <label className="block text-sm font-semibold text-gray-700 mb-2">
                        Base URL
                      </label>
                      <input
                        type="text"
                        value={newService.config.base_url}
                        onChange={(e) => setNewService({
                          ...newService,
                          config: { ...newService.config, base_url: e.target.value }
                        })}
                        placeholder="https://api.service.com/v1"
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      />
                      <div className="flex items-center justify-between mt-2">
                        <p className="text-xs text-gray-600">
                          Required for custom services or when auto-detection didn’t provide a URL
                        </p>
                        {isUsingPreset && (
                          <button
                            type="button"
                            onClick={() => setOverrideBaseUrl(false)}
                            className="text-xs text-gray-600 hover:text-gray-800"
                          >
                            Use Auto URL
                          </button>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Authentication Type */}
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">
                      Authentication Type
                    </label>
                    <select
                      value={newService.config.authentication.type}
                      onChange={(e) => setNewService({
                        ...newService,
                        config: {
                          ...newService.config,
                          authentication: {
                            ...newService.config.authentication,
                            type: e.target.value
                          }
                        }
                      })}
                      className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="api_key">API Key</option>
                      <option value="bearer">Bearer Token</option>
                      <option value="basic">Basic Auth</option>
                      <option value="oauth2">OAuth 2.0</option>
                      <option value="custom">Custom Headers</option>
                    </select>
                  </div>

                  {/* Auth Details */}
                  <div className="space-y-3">
                    {newService.config.authentication.type === 'api_key' && (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        <div>
                          <label className="block text-sm text-gray-700 mb-1">Header Name</label>
                          <input
                            type="text"
                            value={newService.config.authentication.key_name || 'X-API-Key'}
                            onChange={(e) => setNewService(prev => ({
                              ...prev,
                              config: {
                                ...prev.config,
                                authentication: { ...prev.config.authentication, key_name: e.target.value }
                              }
                            }))}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                        <div>
                          <label className="block text-sm text-gray-700 mb-1">API Key</label>
                          <input
                            type="text"
                            value={newService.config.authentication.api_key}
                            onChange={(e) => handleAPIKeyChange(e.target.value)}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                      </div>
                    )}
                    {newService.config.authentication.type === 'bearer' && (
                      <div>
                        <label className="block text-sm text-gray-700 mb-1">Bearer Token</label>
                        <input
                          type="text"
                          value={newService.config.authentication.api_key}
                          onChange={(e) => setNewService(prev => ({
                            ...prev,
                            config: { ...prev.config, authentication: { ...prev.config.authentication, api_key: e.target.value } }
                          }))}
                          className="w-full px-3 py-2 border rounded"
                        />
                      </div>
                    )}
                    {newService.config.authentication.type === 'basic' && (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        <div>
                          <label className="block text-sm text-gray-700 mb-1">Username</label>
                          <input
                            type="text"
                            value={newService.config.authentication.username}
                            onChange={(e) => setNewService(prev => ({
                              ...prev,
                              config: { ...prev.config, authentication: { ...prev.config.authentication, username: e.target.value } }
                            }))}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                        <div>
                          <label className="block text-sm text-gray-700 mb-1">Password</label>
                          <input
                            type="password"
                            value={newService.config.authentication.password}
                            onChange={(e) => setNewService(prev => ({
                              ...prev,
                              config: { ...prev.config, authentication: { ...prev.config.authentication, password: e.target.value } }
                            }))}
                            className="w-full px-3 py-2 border rounded"
                          />
                        </div>
                      </div>
                    )}
                    {newService.config.authentication.type === 'custom' && (
                      <div>
                        <label className="block text-sm text-gray-700 mb-1">Custom Auth Headers (JSON)</label>
                        <textarea
                          rows={4}
                          value={JSON.stringify(newService.config.authentication.custom_headers || {}, null, 2)}
                          onChange={(e) => {
                            try {
                              const obj = JSON.parse(e.target.value || '{}');
                              setNewService(prev => ({
                                ...prev,
                                config: { ...prev.config, authentication: { ...prev.config.authentication, custom_headers: obj } }
                              }));
                            } catch {}
                          }}
                          className="w-full px-3 py-2 border rounded font-mono text-sm"
                        />
                      </div>
                    )}
                  </div>

                  {/* Custom Headers */}
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Request Headers (JSON)</label>
                    <textarea
                      rows={4}
                      value={JSON.stringify(newService.config.custom_headers || {}, null, 2)}
                      onChange={(e) => {
                        try {
                          const obj = JSON.parse(e.target.value || '{}');
                          setNewService(prev => ({ ...prev, config: { ...prev.config, custom_headers: obj } }));
                        } catch {}
                      }}
                      className="w-full px-3 py-2 border rounded font-mono text-sm"
                    />
                  </div>

                  {/* Endpoints Editor */}
                  <div>
                    <label className="block text-sm font-semibold text-gray-700 mb-2">Endpoints</label>
                    <EndpointEditor newService={newService} setNewService={setNewService} />
                  </div>

                  {/* Request/Response Format */}
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-semibold text-gray-700 mb-2">
                        Request Format
                      </label>
                      <select
                        value={newService.config.request_format}
                        onChange={(e) => setNewService({
                          ...newService,
                          config: { ...newService.config, request_format: e.target.value }
                        })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="json">JSON</option>
                        <option value="xml">XML</option>
                        <option value="form">Form Data</option>
                        <option value="graphql">GraphQL</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-semibold text-gray-700 mb-2">
                        Response Format
                      </label>
                      <select
                        value={newService.config.response_format}
                        onChange={(e) => setNewService({
                          ...newService,
                          config: { ...newService.config, response_format: e.target.value }
                        })}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="json">JSON</option>
                        <option value="xml">XML</option>
                        <option value="text">Plain Text</option>
                      </select>
                    </div>
                  </div>
                </div>
              </details>

              {/* Help Text */}
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex items-start gap-3">
                  <Zap className="w-5 h-5 text-yellow-600 mt-0.5" />
                  <div>
                    <h4 className="font-semibold text-gray-800 mb-1">Quick Setup</h4>
                    <p className="text-sm text-gray-600">
                      Most services only need an API key! Select a preset and enter your API key. 
                      Advanced settings are auto-configured. Only modify them if you're using a custom endpoint.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="p-6 border-t border-gray-200 bg-gray-50 flex gap-3">
              <button
                onClick={() => {
                  setShowAddModal(false);
                  resetForm();
                }}
                className="flex-1 px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-100 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={saveService}
                disabled={!newService.service_id}
                className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                <Save className="w-5 h-5" />
                Add Service
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default UniversalServiceSetup;
