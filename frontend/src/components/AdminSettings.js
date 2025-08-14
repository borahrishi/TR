import React, { useState, useEffect } from 'react';
import { 
  Settings, Save, Building, Mail, CreditCard, Globe, 
  Eye, EyeOff, Upload, Image, Palette, Type, 
  Shield, Zap, Bell, Check, AlertCircle, RefreshCw
} from 'lucide-react';

const AdminSettings = () => {
  const [settings, setSettings] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState('company');
  const [unsavedChanges, setUnsavedChanges] = useState({});

  const settingsTabs = [
    { id: 'company', name: 'Company Info', icon: Building },
    { id: 'email', name: 'Email Settings', icon: Mail },
    { id: 'payment', name: 'Payment', icon: CreditCard },
    { id: 'seo', name: 'SEO', icon: Globe },
    { id: 'social', name: 'Social Media', icon: Globe },
    { id: 'analytics', name: 'Analytics', icon: Zap },
    { id: 'shipping', name: 'Shipping', icon: Package },
    { id: 'system', name: 'System', icon: Shield }
  ];

  const fetchSettings = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/settings`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        }
      });
      
      if (response.ok) {
        const result = await response.json();
        setSettings(result.data || {});
      }
    } catch (error) {
      console.error('Error fetching settings:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  const handleSettingChange = (category, key, value) => {
    setUnsavedChanges(prev => ({
      ...prev,
      [category]: {
        ...prev[category],
        [key]: value
      }
    }));
  };

  const handleSaveCategory = async (category) => {
    if (!unsavedChanges[category]) return;

    setSaving(true);
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/admin/settings`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('admin_token')}`
        },
        body: JSON.stringify({
          category: category,
          settings: unsavedChanges[category]
        })
      });

      if (response.ok) {
        // Update local settings
        setSettings(prev => ({
          ...prev,
          [category]: {
            ...prev[category],
            ...Object.keys(unsavedChanges[category]).reduce((acc, key) => {
              acc[key] = { ...prev[category]?.[key], value: unsavedChanges[category][key] };
              return acc;
            }, {})
          }
        }));

        // Clear unsaved changes for this category
        setUnsavedChanges(prev => {
          const updated = { ...prev };
          delete updated[category];
          return updated;
        });

        alert('Settings saved successfully!');
      } else {
        alert('Failed to save settings');
      }
    } catch (error) {
      console.error('Error saving settings:', error);
      alert('Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const SettingField = ({ category, settingKey, setting, type = 'text' }) => {
    const currentValue = unsavedChanges[category]?.[settingKey] ?? setting?.value ?? '';
    const hasChanges = unsavedChanges[category]?.[settingKey] !== undefined;

    return (
      <div className="space-y-2">
        <label className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">
            {setting?.description || settingKey}
          </span>
          {hasChanges && (
            <span className="text-xs text-orange-600 bg-orange-100 px-2 py-1 rounded">
              Modified
            </span>
          )}
        </label>
        
        {type === 'textarea' ? (
          <textarea
            value={currentValue}
            onChange={(e) => handleSettingChange(category, settingKey, e.target.value)}
            rows="3"
            className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            placeholder={setting?.description || `Enter ${settingKey}`}
          />
        ) : type === 'select' ? (
          <select
            value={currentValue}
            onChange={(e) => handleSettingChange(category, settingKey, e.target.value)}
            className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value="">Select...</option>
            {/* Add options based on the field */}
          </select>
        ) : type === 'boolean' ? (
          <div className="flex items-center space-x-3">
            <label className="flex items-center">
              <input
                type="radio"
                name={`${category}_${settingKey}`}
                checked={currentValue === true}
                onChange={() => handleSettingChange(category, settingKey, true)}
                className="text-emerald-600 focus:ring-emerald-500"
              />
              <span className="ml-2 text-sm">Enabled</span>
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                name={`${category}_${settingKey}`}
                checked={currentValue === false}
                onChange={() => handleSettingChange(category, settingKey, false)}
                className="text-emerald-600 focus:ring-emerald-500"
              />
              <span className="ml-2 text-sm">Disabled</span>
            </label>
          </div>
        ) : (
          <input
            type={type}
            value={currentValue}
            onChange={(e) => handleSettingChange(category, settingKey, e.target.value)}
            className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            placeholder={setting?.description || `Enter ${settingKey}`}
          />
        )}
        
        {setting?.description && (
          <p className="text-xs text-gray-500">{setting.description}</p>
        )}
      </div>
    );
  };

  const CompanySettings = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4 flex items-center">
          <Building className="h-5 w-5 mr-2" />
          Company Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <SettingField
            category="company"
            settingKey="name"
            setting={settings.company?.name}
          />
          <SettingField
            category="company"
            settingKey="email"
            setting={settings.company?.email}
            type="email"
          />
          <SettingField
            category="company"
            settingKey="phone"
            setting={settings.company?.phone}
            type="tel"
          />
          <SettingField
            category="company"
            settingKey="address"
            setting={settings.company?.address}
            type="textarea"
          />
        </div>
        
        {unsavedChanges.company && (
          <div className="mt-6 flex justify-end">
            <button
              onClick={() => handleSaveCategory('company')}
              disabled={saving}
              className="flex items-center space-x-2 bg-emerald-600 text-white px-6 py-3 rounded-lg hover:bg-emerald-700 disabled:opacity-50"
            >
              {saving ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              <span>Save Company Info</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );

  const EmailSettings = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4 flex items-center">
          <Mail className="h-5 w-5 mr-2" />
          Email Configuration
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <SettingField
            category="email"
            settingKey="smtp_host"
            setting={settings.email?.smtp_host}
          />
          <SettingField
            category="email"
            settingKey="smtp_port"
            setting={settings.email?.smtp_port}
            type="number"
          />
          <SettingField
            category="email"
            settingKey="smtp_username"
            setting={settings.email?.smtp_username}
          />
          <SettingField
            category="email"
            settingKey="from_email"
            setting={settings.email?.from_email}
            type="email"
          />
          <SettingField
            category="email"
            settingKey="support_email"
            setting={settings.email?.support_email}
            type="email"
          />
        </div>

        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
          <h4 className="font-medium text-blue-900 mb-2">Email Testing</h4>
          <p className="text-sm text-blue-700 mb-3">
            Send a test email to verify your SMTP configuration is working correctly.
          </p>
          <button className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">
            Send Test Email
          </button>
        </div>
        
        {unsavedChanges.email && (
          <div className="mt-6 flex justify-end">
            <button
              onClick={() => handleSaveCategory('email')}
              disabled={saving}
              className="flex items-center space-x-2 bg-emerald-600 text-white px-6 py-3 rounded-lg hover:bg-emerald-700 disabled:opacity-50"
            >
              {saving ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              <span>Save Email Settings</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );

  const PaymentSettings = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4 flex items-center">
          <CreditCard className="h-5 w-5 mr-2" />
          Payment Configuration
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <SettingField
            category="payment"
            settingKey="stripe_publishable_key"
            setting={settings.payment?.stripe_publishable_key}
          />
          <SettingField
            category="payment"
            settingKey="default_currency"
            setting={settings.payment?.default_currency}
          />
        </div>

        <div className="mt-6 p-4 bg-yellow-50 rounded-lg">
          <h4 className="font-medium text-yellow-900 mb-2">⚠️ Security Notice</h4>
          <p className="text-sm text-yellow-700">
            Secret keys should be configured via environment variables in production. 
            Only public keys should be entered here.
          </p>
        </div>
        
        {unsavedChanges.payment && (
          <div className="mt-6 flex justify-end">
            <button
              onClick={() => handleSaveCategory('payment')}
              disabled={saving}
              className="flex items-center space-x-2 bg-emerald-600 text-white px-6 py-3 rounded-lg hover:bg-emerald-700 disabled:opacity-50"
            >
              {saving ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              <span>Save Payment Settings</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );

  const renderTabContent = () => {
    switch (activeTab) {
      case 'company':
        return <CompanySettings />;
      case 'email':
        return <EmailSettings />;
      case 'payment':
        return <PaymentSettings />;
      default:
        return (
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">
              {settingsTabs.find(tab => tab.id === activeTab)?.name} Settings
            </h3>
            <p className="text-gray-600">Settings for {activeTab} will be implemented here.</p>
          </div>
        );
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">System Settings</h2>
          <p className="text-gray-600 mt-1">
            Configure your platform settings and preferences
          </p>
        </div>
        
        {Object.keys(unsavedChanges).length > 0 && (
          <div className="bg-orange-100 text-orange-800 px-4 py-2 rounded-lg text-sm">
            You have unsaved changes in {Object.keys(unsavedChanges).length} section(s)
          </div>
        )}
      </div>

      <div className="flex gap-6">
        {/* Settings Navigation */}
        <div className="w-64 bg-white rounded-lg shadow p-4">
          <nav className="space-y-2">
            {settingsTabs.map(tab => {
              const Icon = tab.icon;
              const hasUnsavedChanges = unsavedChanges[tab.id];
              
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg text-left transition-colors ${
                    activeTab === tab.id
                      ? 'bg-emerald-100 text-emerald-700'
                      : 'text-gray-600 hover:bg-gray-50'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span className="flex-1">{tab.name}</span>
                  {hasUnsavedChanges && (
                    <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Settings Content */}
        <div className="flex-1">
          {renderTabContent()}
        </div>
      </div>
    </div>
  );
};

export default AdminSettings;