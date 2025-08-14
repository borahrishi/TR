import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ModuleProvider, useModule } from './modules/ModuleSystem';
import TrulyRuralHomepage from './modules/TrulyRuralWebsite/Homepage';
import D2CStoreHomepage from './modules/D2CStore/Homepage';
import AdminDashboard from './admin';
import './App.css';

// Main App Router Component
const AppRouter = () => {
  const { getAllWebsites, moduleRegistry } = useModule();
  
  return (
    <Router>
      <Routes>
        {/* Truly Rural Website Routes */}
        <Route path="/" element={<TrulyRuralHomepage />} />
        <Route path="/about" element={<TrulyRuralHomepage />} />
        <Route path="/impact" element={<TrulyRuralHomepage />} />
        <Route path="/contact" element={<TrulyRuralHomepage />} />
        
        {/* D2C Store Routes */}
        <Route path="/store" element={<D2CStoreHomepage />} />
        <Route path="/store/*" element={<D2CStoreHomepage />} />
        
        {/* Admin Portal Routes */}
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/*" element={<AdminDashboard />} />
        
        {/* Future routes will be dynamically registered by modules */}
      </Routes>
    </Router>
  );
};

// Main App Component
const App = () => {
  return (
    <ModuleProvider>
      <div className="App">
        <AppRouter />
      </div>
    </ModuleProvider>
  );
};

export default App;