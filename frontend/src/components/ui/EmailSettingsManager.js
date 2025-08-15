import React, { useState, useEffect } from 'react';
import { Mail, Settings, Send, AlertCircle, CheckCircle, Save, Eye, Edit, Trash2 } from 'lucide-react';

const EmailSettingsManager = () => {
  const [emailConfig, setEmailConfig] = useState({
    sendgrid_api_key: '',
    sender_email: '',
    sender_name: '',
    reply_to: '',
    contact_recipients: [''],
    auto_respond: true,
    response_time: '24 hours'
  });
  
  const [templates, setTemplates] = useState([]);
  const [activeTab, setActiveTab] = useState('settings');
  const [saving, setSaving] = useState(false);
  const [testEmail, setTestEmail] = useState('');
  const [testResult, setTestResult] = useState(null);
  const [selectedTemplate, setSelectedTemplate] = useState(null);

  useEffect(() => {
    loadEmailSettings();
    loadEmailTemplates();
  }, []);

  const loadEmailSettings = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/email-settings/truly_rural`);
      if (response.ok) {
        const data = await response.json();
        setEmailConfig(data.config || emailConfig);
      }
    } catch (error) {
      console.error('Error loading email settings:', error);
    }
  };

  const loadEmailTemplates = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/email-templates/truly_rural`);
      if (response.ok) {
        const data = await response.json();
        setTemplates(data.templates || []);
      }
    } catch (error) {
      console.error('Error loading email templates:', error);
    }
  };

  const saveEmailSettings = async () => {
    setSaving(true);
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/email-settings/truly_rural`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ config: emailConfig }),
      });

      if (response.ok) {
        setTestResult({ type: 'success', message: 'Email settings saved successfully!' });
      } else {
        setTestResult({ type: 'error', message: 'Failed to save email settings' });
      }
    } catch (error) {
      setTestResult({ type: 'error', message: 'Error saving email settings' });
    } finally {
      setSaving(false);
    }
  };

  const testEmailConfiguration = async () => {
    if (!testEmail) {
      setTestResult({ type: 'error', message: 'Please enter a test email address' });
      return;
    }

    setSaving(true);
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/test-email`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          email: testEmail,
          website_id: 'truly_rural'
        }),
      });

      if (response.ok) {
        setTestResult({ type: 'success', message: 'Test email sent successfully! Check your inbox.' });
      } else {
        setTestResult({ type: 'error', message: 'Failed to send test email' });
      }
    } catch (error) {
      setTestResult({ type: 'error', message: 'Error sending test email' });
    } finally {
      setSaving(false);
    }
  };

  const addRecipient = () => {
    setEmailConfig({
      ...emailConfig,
      contact_recipients: [...emailConfig.contact_recipients, '']
    });
  };

  const updateRecipient = (index, value) => {
    const newRecipients = [...emailConfig.contact_recipients];
    newRecipients[index] = value;
    setEmailConfig({
      ...emailConfig,
      contact_recipients: newRecipients
    });
  };

  const removeRecipient = (index) => {
    const newRecipients = emailConfig.contact_recipients.filter((_, i) => i !== index);
    setEmailConfig({
      ...emailConfig,
      contact_recipients: newRecipients
    });
  };

  return (
    <div className="bg-white rounded-lg shadow-lg">
      {/* Header */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <Mail className="h-6 w-6 text-blue-600 mr-3" />
            <h2 className="text-2xl font-bold text-gray-900">Email Settings</h2>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => setActiveTab('settings')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === 'settings'
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Settings className="h-4 w-4 inline mr-2" />
              Settings
            </button>
            <button
              onClick={() => setActiveTab('templates')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                activeTab === 'templates'
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              <Edit className="h-4 w-4 inline mr-2" />
              Templates
            </button>
          </div>
        </div>
      </div>

      {/* Settings Tab */}
      {activeTab === 'settings' && (
        <div className="p-6">
          <div className="space-y-6">
            {/* SendGrid Configuration */}
            <div className="bg-gray-50 p-4 rounded-lg">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">SendGrid Configuration</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    SendGrid API Key *
                  </label>
                  <input
                    type="password"
                    value={emailConfig.sendgrid_api_key}
                    onChange={(e) => setEmailConfig({...emailConfig, sendgrid_api_key: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="SG.xxxxx..."
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Get your API key from SendGrid Dashboard → Settings → API Keys
                  </p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Sender Email *
                  </label>
                  <input
                    type="email"
                    value={emailConfig.sender_email}
                    onChange={(e) => setEmailConfig({...emailConfig, sender_email: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="hello@trulyrural.com"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Sender Name *
                  </label>
                  <input
                    type="text"
                    value={emailConfig.sender_name}
                    onChange={(e) => setEmailConfig({...emailConfig, sender_name: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="Truly Rural Team"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Reply To Email
                  </label>
                  <input
                    type="email"
                    value={emailConfig.reply_to}
                    onChange={(e) => setEmailConfig({...emailConfig, reply_to: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    placeholder="support@trulyrural.com"
                  />
                </div>
              </div>
            </div>

            {/* Contact Form Settings */}
            <div className="bg-gray-50 p-4 rounded-lg">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">Contact Form Settings</h3>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Contact Recipients
                  </label>
                  {emailConfig.contact_recipients.map((recipient, index) => (
                    <div key={index} className="flex items-center space-x-2 mb-2">
                      <input
                        type="email"
                        value={recipient}
                        onChange={(e) => updateRecipient(index, e.target.value)}
                        className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                        placeholder="admin@trulyrural.com"
                      />
                      {emailConfig.contact_recipients.length > 1 && (
                        <button
                          onClick={() => removeRecipient(index)}
                          className="p-2 text-red-600 hover:text-red-800"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  ))}
                  <button
                    onClick={addRecipient}
                    className="text-blue-600 hover:text-blue-800 text-sm"
                  >
                    + Add another recipient
                  </button>
                </div>

                <div className="flex items-center space-x-4">
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={emailConfig.auto_respond}
                      onChange={(e) => setEmailConfig({...emailConfig, auto_respond: e.target.checked})}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                    />
                    <span className="ml-2 text-sm text-gray-700">Send auto-response to customers</span>
                  </label>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Response Time Promise
                  </label>
                  <select
                    value={emailConfig.response_time}
                    onChange={(e) => setEmailConfig({...emailConfig, response_time: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  >
                    <option value="1 hour">1 hour</option>
                    <option value="4 hours">4 hours</option>
                    <option value="24 hours">24 hours</option>
                    <option value="48 hours">48 hours</option>
                  </select>
                </div>
              </div>
            </div>

            {/* Test Email */}
            <div className="bg-blue-50 p-4 rounded-lg">
              <h3 className="text-lg font-semibold text-gray-800 mb-4">Test Email Configuration</h3>
              
              <div className="flex items-center space-x-4">
                <input
                  type="email"
                  value={testEmail}
                  onChange={(e) => setTestEmail(e.target.value)}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Enter your email to test"
                />
                <button
                  onClick={testEmailConfiguration}
                  disabled={saving || !testEmail}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
                >
                  {saving ? (
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  ) : (
                    <Send className="h-4 w-4 mr-2" />
                  )}
                  Send Test
                </button>
              </div>
            </div>

            {/* Status Messages */}
            {testResult && (
              <div className={`p-4 rounded-lg flex items-center ${
                testResult.type === 'success' 
                  ? 'bg-green-50 text-green-800 border border-green-200' 
                  : 'bg-red-50 text-red-800 border border-red-200'
              }`}>
                {testResult.type === 'success' ? (
                  <CheckCircle className="h-5 w-5 mr-3" />
                ) : (
                  <AlertCircle className="h-5 w-5 mr-3" />
                )}
                {testResult.message}
              </div>
            )}

            {/* Save Button */}
            <div className="flex justify-end pt-4 border-t">
              <button
                onClick={saveEmailSettings}
                disabled={saving}
                className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
              >
                {saving ? (
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                ) : (
                  <Save className="h-4 w-4 mr-2" />
                )}
                Save Settings
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Templates Tab */}
      {activeTab === 'templates' && (
        <div className="p-6">
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold text-gray-800">Email Templates</h3>
              <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                + New Template
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {templates.map((template) => (
                <div key={template.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-medium text-gray-900">{template.name}</h4>
                    <span className={`px-2 py-1 text-xs rounded-full ${
                      template.is_active 
                        ? 'bg-green-100 text-green-800' 
                        : 'bg-gray-100 text-gray-800'
                    }`}>
                      {template.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  
                  <p className="text-sm text-gray-600 mb-3">Type: {template.type}</p>
                  <p className="text-sm text-gray-500 mb-4 line-clamp-2">{template.subject}</p>
                  
                  <div className="flex space-x-2">
                    <button 
                      onClick={() => setSelectedTemplate(template)}
                      className="flex-1 px-3 py-1 text-sm bg-gray-100 text-gray-700 rounded hover:bg-gray-200"
                    >
                      <Eye className="h-3 w-3 inline mr-1" />
                      Preview
                    </button>
                    <button className="flex-1 px-3 py-1 text-sm bg-blue-100 text-blue-700 rounded hover:bg-blue-200">
                      <Edit className="h-3 w-3 inline mr-1" />
                      Edit
                    </button>
                  </div>
                </div>
              ))}
            </div>

            {templates.length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <Mail className="h-12 w-12 mx-auto mb-4 text-gray-400" />
                <p>No email templates found. Create your first template to get started.</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Template Preview Modal */}
      {selectedTemplate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full m-4 max-h-[80vh] overflow-hidden">
            <div className="p-6 border-b">
              <div className="flex justify-between items-center">
                <h3 className="text-lg font-semibold">{selectedTemplate.name}</h3>
                <button
                  onClick={() => setSelectedTemplate(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  ×
                </button>
              </div>
            </div>
            <div className="p-6 overflow-y-auto">
              <div className="mb-4">
                <strong>Subject:</strong> {selectedTemplate.subject}
              </div>
              <div className="border rounded p-4 bg-gray-50">
                <div dangerouslySetInnerHTML={{ __html: selectedTemplate.html_content }} />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EmailSettingsManager;