/**
 * Frontend Module System
 * Enables modular frontend architecture with dynamic loading
 */

import React, { createContext, useContext, useState, useEffect } from 'react';

// Module Context
const ModuleContext = createContext();

export const useModule = () => {
  const context = useContext(ModuleContext);
  if (!context) {
    throw new Error('useModule must be used within a ModuleProvider');
  }
  return context;
};

// Module Registry
class ModuleRegistry {
  constructor() {
    this.modules = new Map();
    this.websiteModules = new Map();
    this.activeWebsite = null;
  }

  registerModule(moduleId, moduleConfig) {
    this.modules.set(moduleId, {
      ...moduleConfig,
      id: moduleId,
      registeredAt: new Date()
    });
    console.log(`Module registered: ${moduleId}`);
  }

  registerWebsiteModule(websiteId, websiteConfig) {
    this.websiteModules.set(websiteId, {
      ...websiteConfig,
      id: websiteId,
      registeredAt: new Date()
    });
    console.log(`Website module registered: ${websiteId}`);
  }

  getModule(moduleId) {
    return this.modules.get(moduleId);
  }

  getWebsiteModule(websiteId) {
    return this.websiteModules.get(websiteId);
  }

  getActiveModules() {
    const activeWebsite = this.getWebsiteModule(this.activeWebsite);
    if (!activeWebsite) return [];

    return activeWebsite.modules?.map(moduleId => this.getModule(moduleId)).filter(Boolean) || [];
  }

  setActiveWebsite(websiteId) {
    this.activeWebsite = websiteId;
    console.log(`Active website set to: ${websiteId}`);
  }

  getAllWebsites() {
    return Array.from(this.websiteModules.values());
  }

  getAllModules() {
    return Array.from(this.modules.values());
  }
}

// Global registry instance
const moduleRegistry = new ModuleRegistry();

// Module Provider Component
export const ModuleProvider = ({ children }) => {
  const [activeWebsite, setActiveWebsite] = useState(null);
  const [moduleConfig, setModuleConfig] = useState({});
  const [loading, setLoading] = useState(true);

  // Initialize modules on startup
  useEffect(() => {
    initializeModules();
  }, []);

  const initializeModules = async () => {
    // Set overall initialization timeout
    const initTimeout = setTimeout(() => {
      console.warn('Module initialization timeout - continuing with basic setup');
      setLoading(false);
    }, 10000); // 10 second overall timeout
    
    try {
      // Register core modules
      registerCoreModules();
      
      // Register website modules
      registerWebsiteModules();
      
      // Load configuration from backend (with individual timeouts)
      await loadModuleConfiguration();
      
      // Set default active website
      const websites = moduleRegistry.getAllWebsites();
      if (websites.length > 0 && !activeWebsite) {
        const defaultWebsite = websites.find(w => w.isDefault) || websites[0];
        setActiveWebsite(defaultWebsite.id);
        moduleRegistry.setActiveWebsite(defaultWebsite.id);
      }
      
      clearTimeout(initTimeout);
      setLoading(false);
    } catch (error) {
      console.error('Failed to initialize modules:', error);
      clearTimeout(initTimeout);
      setLoading(false);
    }
  };

  const registerCoreModules = () => {
    // Analytics Module
    moduleRegistry.registerModule('analytics', {
      name: 'Analytics',
      version: '1.0.0',
      type: 'feature',
      dependencies: [],
      components: {
        AnalyticsDashboard: () => import('../components/AnalyticsDashboard'),
        EventTracker: () => import('../components/EventTracker')
      },
      hooks: {
        useAnalytics: () => import('../hooks/useAnalytics')
      }
    });

    // Payment Module
    moduleRegistry.registerModule('payment', {
      name: 'Payment Processing',
      version: '1.0.0',
      type: 'feature',
      dependencies: ['analytics'],
      components: {
        PaymentGateway: () => import('../components/PaymentGateway'),
        CheckoutForm: () => import('../components/CheckoutForm')
      }
    });

    // Content Management Module
    moduleRegistry.registerModule('content_management', {
      name: 'Content Management',
      version: '1.0.0',
      type: 'feature',
      dependencies: [],
      components: {
        ContentManager: () => import('../components/ContentManager'),
        PageBuilder: () => import('../components/PageBuilder')
      }
    });

    // User Management Module
    moduleRegistry.registerModule('user_management', {
      name: 'User Management',
      version: '1.0.0',
      type: 'feature',
      dependencies: [],
      components: {
        AdminUserManagement: () => import('../components/AdminUserManagement'),
        UserProfile: () => import('../components/UserProfile')
      }
    });
  };

  const registerWebsiteModules = () => {
    // Truly Rural Website
    moduleRegistry.registerWebsiteModule('truly_rural', {
      name: 'Truly Rural',
      type: 'main_site',
      domain: 'trulyrural.com',
      isDefault: true,
      modules: ['analytics', 'content_management'],
      routes: [
        { path: '/', component: () => import('./TrulyRuralWebsite/Homepage') },
        { path: '/about', component: () => import('./TrulyRuralWebsite/About') },
        { path: '/impact', component: () => import('./TrulyRuralWebsite/Impact') },
        { path: '/contact', component: () => import('./TrulyRuralWebsite/Contact') }
      ],
      theme: {
        primaryColor: '#10b981',
        secondaryColor: '#064e3b',
        fontFamily: 'Inter'
      }
    });

    // D2C Store Website
    moduleRegistry.registerWebsiteModule('heritage_craft_store', {
      name: 'Heritage Craft Co.',
      type: 'd2c_store',
      domain: 'store.trulyrural.com',
      modules: ['analytics', 'payment', 'content_management'],
      routes: [
        { path: '/store', component: () => import('./D2CStore/Homepage') },
        { path: '/store/products', component: () => import('./D2CStore/Products') },
        { path: '/store/product/:id', component: () => import('./D2CStore/ProductDetail') },
        { path: '/store/cart', component: () => import('./D2CStore/Cart') },
        { path: '/store/checkout', component: () => import('./D2CStore/Checkout') }
      ],
      theme: {
        primaryColor: '#10b981',
        secondaryColor: '#064e3b',
        fontFamily: 'Inter'
      }
    });

    // Admin Website
    moduleRegistry.registerWebsiteModule('admin_portal', {
      name: 'Admin Portal',
      type: 'admin',
      domain: 'admin.trulyrural.com',
      modules: ['analytics', 'content_management', 'user_management', 'payment'],
      routes: [
        { path: '/admin', component: () => import('./AdminPortal/Dashboard') },
        { path: '/admin/analytics', component: () => import('./AdminPortal/Analytics') },
        { path: '/admin/content', component: () => import('./AdminPortal/ContentManager') },
        { path: '/admin/users', component: () => import('./AdminPortal/UserManagement') },
        { path: '/admin/settings', component: () => import('./AdminPortal/Settings') }
      ],
      theme: {
        primaryColor: '#059669',
        secondaryColor: '#047857',
        fontFamily: 'Inter'
      }
    });
  };

  const loadModuleConfiguration = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      
      // Load website configurations
      const websites = moduleRegistry.getAllWebsites();
      for (const website of websites) {
        try {
          // Add timeout to fetch request
          const controller = new AbortController();
          const timeoutId = setTimeout(() => controller.abort(), 5000); // 5 second timeout
          
          const response = await fetch(`${backendUrl}/api/${website.type === 'main_site' ? 'truly-rural' : website.type === 'd2c_store' ? 'd2c' : 'admin'}/config`, {
            signal: controller.signal
          });
          
          clearTimeout(timeoutId);
          
          if (response.ok) {
            const config = await response.json();
            setModuleConfig(prev => ({
              ...prev,
              [website.id]: config
            }));
          } else {
            console.warn(`Config API returned ${response.status} for ${website.id}`);
          }
        } catch (error) {
          if (error.name === 'AbortError') {
            console.warn(`Config loading timeout for ${website.id}`);
          } else {
            console.warn(`Failed to load config for ${website.id}:`, error);
          }
        }
      }
    } catch (error) {
      console.error('Failed to load module configuration:', error);
    }
  };

  const switchWebsite = (websiteId) => {
    setActiveWebsite(websiteId);
    moduleRegistry.setActiveWebsite(websiteId);
  };

  const getModuleComponent = async (moduleId, componentName) => {
    const module = moduleRegistry.getModule(moduleId);
    if (!module || !module.components[componentName]) {
      throw new Error(`Component ${componentName} not found in module ${moduleId}`);
    }
    
    const componentLoader = module.components[componentName];
    const component = await componentLoader();
    return component.default || component;
  };

  const contextValue = {
    // Registry access
    moduleRegistry,
    
    // Active website
    activeWebsite,
    setActiveWebsite: switchWebsite,
    
    // Configuration
    moduleConfig: moduleConfig[activeWebsite] || {},
    
    // Utilities
    getModuleComponent,
    getActiveModules: () => moduleRegistry.getActiveModules(),
    getAllWebsites: () => moduleRegistry.getAllWebsites(),
    
    // State
    loading
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-600"></div>
        <span className="ml-2">Loading modules...</span>
      </div>
    );
  }

  return (
    <ModuleContext.Provider value={contextValue}>
      {children}
    </ModuleContext.Provider>
  );
};

// Higher-Order Component for module-aware components
export const withModule = (WrappedComponent, requiredModules = []) => {
  return function ModuleAwareComponent(props) {
    const { getActiveModules } = useModule();
    const activeModules = getActiveModules();
    
    // Check if required modules are available
    const hasRequiredModules = requiredModules.every(moduleId =>
      activeModules.some(module => module.id === moduleId)
    );
    
    if (!hasRequiredModules) {
      return (
        <div className="p-4 bg-yellow-50 border border-yellow-200 rounded">
          <p className="text-yellow-800">
            This component requires modules: {requiredModules.join(', ')}
          </p>
        </div>
      );
    }
    
    return <WrappedComponent {...props} />;
  };
};

// Component loader utility
export const ModuleComponent = ({ moduleId, componentName, fallback = null, ...props }) => {
  const [Component, setComponent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const { getModuleComponent } = useModule();

  useEffect(() => {
    loadComponent();
  }, [moduleId, componentName]);

  const loadComponent = async () => {
    try {
      setLoading(true);
      const LoadedComponent = await getModuleComponent(moduleId, componentName);
      setComponent(() => LoadedComponent);
      setError(null);
    } catch (err) {
      setError(err.message);
      console.error(`Failed to load component ${componentName} from module ${moduleId}:`, err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return fallback || <div className="animate-pulse bg-gray-200 h-20 rounded"></div>;
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 border border-red-200 rounded">
        <p className="text-red-800">Failed to load component: {error}</p>
      </div>
    );
  }

  if (!Component) {
    return fallback;
  }

  return <Component {...props} />;
};

export default moduleRegistry;