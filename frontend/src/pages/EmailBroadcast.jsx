import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Megaphone, ChevronDown, ArrowLeft, Upload, FileSpreadsheet, Save } from 'lucide-react';

const EmailBroadcast = () => {
  const navigate = useNavigate();
  const [classes, setClasses] = useState([]);
  const [selectedClass, setSelectedClass] = useState('');
  const [recipients, setRecipients] = useState([]);
  const [loadingRecipients, setLoadingRecipients] = useState(false);
  const [broadcastSubject, setBroadcastSubject] = useState('Grade Update');
  const [includeCalendar, setIncludeCalendar] = useState(false);
  const [broadcastSending, setBroadcastSending] = useState(false);
  const [broadcastResult, setBroadcastResult] = useState(null);
  const [parentsFallback, setParentsFallback] = useState([]);

  // New: upload + templates state
  const [activeTab, setActiveTab] = useState('byClass'); // byClass | byUpload
  const [uploadFileName, setUploadFileName] = useState('');
  const [uploadPreview, setUploadPreview] = useState([]);
  const [uploadTotal, setUploadTotal] = useState(0);
  const [customSubject, setCustomSubject] = useState('');
  const [customBodyHtml, setCustomBodyHtml] = useState('');
  const [customSending, setCustomSending] = useState(false);
  const [customResult, setCustomResult] = useState(null);
  const [templates, setTemplates] = useState([]);
  const [selectedTemplate, setSelectedTemplate] = useState('');

  useEffect(() => {
    // Load classes; fall back to deriving from parent list
    (async () => {
      try {
        const [classesRes, parentsRes, templatesRes] = await Promise.all([
          fetch('http://localhost:5000/api/automation/classes'),
          fetch('http://localhost:5000/api/automation/parents'),
          fetch('http://localhost:5000/api/automation/templates/email')
        ]);
        const parentsData = await parentsRes.json();
        setParentsFallback(parentsData.parents || []);

        if (classesRes.ok) {
          const classesData = await classesRes.json();
          setClasses(classesData.classes || []);
        } else {
          const map = new Map();
          (parentsData.parents || []).forEach(p => {
            const key = p.class_id || p.class_name || 'Unspecified';
            if (!map.has(key)) map.set(key, { class_id: p.class_id || '', class_name: p.class_name || 'Unspecified', parent_count: 0 });
            map.get(key).parent_count += 1;
          });
          setClasses(Array.from(map.values()));
        }

        if (templatesRes.ok) {
          const tplData = await templatesRes.json();
          setTemplates(tplData.templates || []);
        }
      } catch (e) {
        const map = new Map();
        (parentsFallback || []).forEach(p => {
          const key = p.class_id || p.class_name || 'Unspecified';
          if (!map.has(key)) map.set(key, { class_id: p.class_id || '', class_name: p.class_name || 'Unspecified', parent_count: 0 });
          map.get(key).parent_count += 1;
        });
        setClasses(Array.from(map.values()));
      }
    })();
  }, []);

  const loadRecipients = async (clsId) => {
    try {
      setLoadingRecipients(true);
      setRecipients([]);
      const url = new URL('http://localhost:5000/api/automation/recipients');
      if (clsId) url.searchParams.set('class_id', clsId);
      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        setRecipients(data.recipients || []);
      } else {
        // Fallback: filter parents locally
        const list = (parentsFallback || []).filter(p => !clsId || p.class_id === clsId);
        setRecipients(list.filter(p => p.email));
      }
    } catch (e) {
      const list = (parentsFallback || []).filter(p => !clsId || p.class_id === clsId);
      setRecipients(list.filter(p => p.email));
    } finally {
      setLoadingRecipients(false);
    }
  };

  useEffect(() => {
    loadRecipients(selectedClass);
  }, [selectedClass]);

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
          include_calendar: includeCalendar
        })
      });
      const data = await res.json();
      setBroadcastResult(data);
    } catch (e) {
      setBroadcastResult({ success: false, error: e.message });
    } finally {
      setBroadcastSending(false);
    }
  };

  const recipientsCount = useMemo(() => recipients.length, [recipients]);

  // Upload handlers
  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    setUploadPreview([]);
    setUploadTotal(0);
    setCustomResult(null);
    if (!file) return;
    setUploadFileName(file.name);
    const form = new FormData();
    form.append('file', file);
    try {
      const res = await fetch('http://localhost:5000/api/automation/broadcast/preview-upload', { method: 'POST', body: form });
      const data = await res.json();
      if (!res.ok || !data.success) {
        setCustomResult({ success: false, error: data.error || 'Failed to parse file' });
        return;
      }
      setUploadPreview(data.preview || []);
      setUploadTotal(data.total || 0);
    } catch (err) {
      setCustomResult({ success: false, error: err.message });
    }
  };

  const applyTemplateToEditor = (tplId) => {
    setSelectedTemplate(tplId);
    const tpl = templates.find(t => t.id === tplId);
    if (!tpl) return;
    setCustomSubject(prev => prev || tpl.subject || '');
    if (!customBodyHtml) setCustomBodyHtml(tpl.html || tpl.text || '');
  };

  const saveCurrentAsTemplate = async () => {
    const name = prompt('Template name');
    if (!name) return;
    try {
      const res = await fetch('http://localhost:5000/api/automation/templates/email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, subject: customSubject, html: customBodyHtml })
      });
      const data = await res.json();
      if (res.ok && data.success) {
        const list = await fetch('http://localhost:5000/api/automation/templates/email').then(r => r.json());
        setTemplates(list.templates || []);
        setSelectedTemplate(data.id);
      } else {
        alert(data.error || 'Failed to save template');
      }
    } catch (e) {
      alert(e.message);
    }
  };

  const sendCustomBroadcast = async () => {
    if (uploadPreview.length === 0) {
      setCustomResult({ success: false, error: 'No recipients parsed from file' });
      return;
    }
    if (!customSubject && !selectedTemplate) {
      setCustomResult({ success: false, error: 'Subject is required (or select a template)' });
      return;
    }
    setCustomSending(true);
    setCustomResult(null);
    try {
      const res = await fetch('http://localhost:5000/api/automation/broadcast/send-custom', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject: customSubject,
          html: customBodyHtml,
          template_id: selectedTemplate || undefined,
          recipients: uploadPreview
        })
      });
      if (res.ok) {
        const data = await res.json();
        setCustomResult(data);
      } else {
        // Fallback: send via universal email service one-by-one
        const services = await fetch('http://localhost:5000/api/universal/services').then(r => r.json());
        const emailServices = (services.services || []).filter(s => s.type === 'email');
        if (emailServices.length === 0) {
          setCustomResult({ success: false, error: 'No email service configured (universal services).' });
          return;
        }
        const serviceId = emailServices[0].id;
        let sent = 0; const failures = [];
        for (const r of uploadPreview) {
          try {
            const resp = await fetch(`http://localhost:5000/api/universal/services/email/${serviceId}/use`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                to: r.email,
                subject: customSubject,
                html_content: customBodyHtml,
              })
            });
            const d = await resp.json();
            if (resp.ok && d.success) sent++; else failures.push({ email: r.email, error: d.error || 'send failed' });
          } catch (err) {
            failures.push({ email: r.email, error: err.message });
          }
        }
        setCustomResult({ success: failures.length === 0, requested: uploadPreview.length, sent, failed: failures.length, failures });
      }
    } catch (e) {
      setCustomResult({ success: false, error: e.message });
    } finally {
      setCustomSending(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        <button onClick={() => navigate('/automation')} className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4">
          <ArrowLeft className="w-4 h-4"/> Back to Automation
        </button>

        <div className="flex items-center gap-3 mb-6">
          <Megaphone className="w-7 h-7 text-blue-600" />
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Email Broadcast</h1>
            <p className="text-gray-600">Send personalized emails by class or upload an Excel/CSV to send a custom message.</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-2 bg-white rounded-lg shadow-sm p-6">
            <div className="flex gap-4 border-b mb-4">
              <button onClick={() => setActiveTab('byClass')} className={`pb-2 ${activeTab==='byClass' ? 'border-b-2 border-blue-600 text-blue-700' : 'text-gray-600'}`}>By Class (API)</button>
              <button onClick={() => setActiveTab('byUpload')} className={`pb-2 ${activeTab==='byUpload' ? 'border-b-2 border-blue-600 text-blue-700' : 'text-gray-600'}`}>Upload Excel/CSV</button>
            </div>
            <div className="space-y-4">
              {activeTab === 'byClass' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Class</label>
                <div className="relative">
                  <select
                    className="w-full appearance-none px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent"
                    value={selectedClass}
                    onChange={(e) => setSelectedClass(e.target.value)}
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
              )}

              {activeTab === 'byClass' && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Email Subject</label>
                <input
                  type="text"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent"
                  value={broadcastSubject}
                  onChange={(e) => setBroadcastSubject(e.target.value)}
                  placeholder="Grade Update"
                />
                <p className="text-xs text-gray-500 mt-1">Each email is personalized with the student’s grade; we never mix student data.</p>
              </div>
              )}

              {activeTab === 'byClass' && (
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  className="h-4 w-4 text-purple-600 focus:ring-purple-500 border-gray-300 rounded"
                  checked={includeCalendar}
                  onChange={(e) => setIncludeCalendar(e.target.checked)}
                />
                <span className="text-gray-700">Include calendar invite (3 days from now at 2 PM)</span>
              </label>
              )}

              {activeTab === 'byClass' && (
              <div className="flex items-center gap-3">
                <button
                  onClick={() => loadRecipients(selectedClass)}
                  className="px-4 py-2 border rounded-lg text-gray-700 hover:bg-gray-50"
                >
                  Refresh Recipients
                </button>
                <button
                  onClick={sendBroadcast}
                  disabled={broadcastSending || recipientsCount === 0}
                  className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  {broadcastSending ? 'Sending…' : 'Send Broadcast'}
                </button>
              </div>
              )}

              {activeTab === 'byClass' && broadcastResult && (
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

              {activeTab === 'byUpload' && (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Upload Excel or CSV</label>
                  <div className="flex items-center gap-3">
                    <label className="px-4 py-2 border rounded-lg cursor-pointer hover:bg-gray-50 inline-flex items-center gap-2">
                      <Upload className="w-4 h-4"/> Choose File
                      <input type="file" accept=".csv,.xlsx,.xls" className="hidden" onChange={handleFileChange} />
                    </label>
                    {uploadFileName && (
                      <span className="text-sm text-gray-600 inline-flex items-center gap-1"><FileSpreadsheet className="w-4 h-4"/> {uploadFileName}</span>
                    )}
                  </div>
                  <p className="text-xs text-gray-500 mt-1">Required column: email or parent_email. Optional columns become template variables.</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Subject</label>
                    <input value={customSubject} onChange={e=>setCustomSubject(e.target.value)} className="w-full px-3 py-2 border rounded-lg" placeholder="e.g., Welcome to Term 2"/>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Template</label>
                    <div className="flex gap-2">
                      <select value={selectedTemplate} onChange={e=>applyTemplateToEditor(e.target.value)} className="flex-1 px-3 py-2 border rounded-lg">
                        <option value="">None</option>
                        {templates.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
                      </select>
                      <button onClick={saveCurrentAsTemplate} className="px-3 py-2 border rounded-lg inline-flex items-center gap-2"><Save className="w-4 h-4"/> Save as Template</button>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">Use variables like ${'{student_name}'} or ${'{parent_name}'} from your file.</p>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Email Body (HTML allowed)</label>
                  <textarea value={customBodyHtml} onChange={e=>setCustomBodyHtml(e.target.value)} rows={10} className="w-full px-3 py-2 border rounded-lg font-mono" placeholder="Hi ${'{parent_name}'},\n\nWelcome ..."></textarea>
                </div>

                <div className="flex items-center gap-3">
                  <button onClick={sendCustomBroadcast} disabled={customSending || uploadPreview.length===0} className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed">
                    {customSending ? 'Sending…' : `Send to ${uploadTotal} recipients`}
                  </button>
                </div>

                {customResult && (
                  <div className={`p-4 rounded-lg ${customResult.success ? 'bg-green-50 border border-green-200 text-green-900' : 'bg-red-50 border border-red-200 text-red-900'}`}>
                    {customResult.success ? (
                      <div>
                        <p className="font-semibold">Broadcast complete</p>
                        <p>Requested: {customResult.requested} • Sent: {customResult.sent} • Failed: {customResult.failed}</p>
                      </div>
                    ) : (
                      <p>Error: {customResult.error}</p>
                    )}
                  </div>
                )}

                <div>
                  <h4 className="text-sm font-semibold text-gray-800 mb-2">Upload Preview ({uploadPreview.length} shown)</h4>
                  <div className="max-h-64 overflow-auto border rounded-lg">
                    <table className="w-full text-sm">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="text-left px-3 py-2">Email</th>
                          <th className="text-left px-3 py-2">Parent</th>
                          <th className="text-left px-3 py-2">Student</th>
                          <th className="text-left px-3 py-2">Class</th>
                        </tr>
                      </thead>
                      <tbody>
                        {uploadPreview.map((r, idx) => (
                          <tr key={idx} className="border-t">
                            <td className="px-3 py-2">{r.email}</td>
                            <td className="px-3 py-2">{r.parent_name || '-'}</td>
                            <td className="px-3 py-2">{r.student_name || '-'}</td>
                            <td className="px-3 py-2">{r.class_name || r.class_id || '-'}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
              )}
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Recipients Preview</h3>
            <div className="text-sm text-gray-600 mb-2">{activeTab==='byClass' ? (loadingRecipients ? 'Loading…' : `${recipientsCount} recipients`) : `${uploadTotal} recipients in file`}</div>
            <div className="max-h-80 overflow-auto border rounded-lg">
              <ul className="divide-y">
                {(activeTab==='byClass' ? recipients : uploadPreview).map((r, i) => (
                  <li key={`${r.student_id || i}-${r.email}`} className="px-3 py-2 text-sm">
                    <div className="font-medium text-gray-900">{r.parent_name || '-'}</div>
                    <div className="text-gray-600">{r.email}</div>
                    <div className="text-gray-500">{r.student_name || '-'} {r.student_id ? `• ${r.student_id}` : ''}{(r.class_name || r.class_id) ? ` • ${r.class_name || r.class_id}` : ''}</div>
                  </li>
                ))}
              </ul>
            </div>
            <p className="text-xs text-gray-500 mt-2">By Class: we filter parents with valid emails and automation enabled. Upload: we send exactly what you provide.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EmailBroadcast;
