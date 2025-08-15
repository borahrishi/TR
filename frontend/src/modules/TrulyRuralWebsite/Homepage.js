import React, { useState, useEffect } from 'react';
import { useModule } from '../ModuleSystem';
import { ChevronRight, Heart, Users, Globe, Award, ArrowRight } from 'lucide-react';
import ContactForm from '../../components/ui/ContactForm';
import NewsletterSignup from '../../components/ui/NewsletterSignup';

const TrulyRuralHomepage = () => {
  const { moduleConfig, activeWebsite } = useModule();
  const [config, setConfig] = useState({});

  useEffect(() => {
    // Load website-specific configuration
    loadConfiguration();
  }, [moduleConfig]);

  const loadConfiguration = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/truly-rural/config`);
      if (response.ok) {
        const data = await response.json();
        setConfig(data);
      }
    } catch (error) {
      console.error('Failed to load Truly Rural configuration:', error);
    }
  };

  const branding = config.branding || {};
  const companyName = branding.company_name || 'Truly Rural';
  const tagline = branding.tagline || 'Empowering rural communities';
  const primaryColor = branding.primary_color || '#10b981';

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <div className="text-2xl font-bold" style={{ color: primaryColor }}>
                {companyName}
              </div>
            </div>
            <div className="hidden md:block">
              <div className="ml-10 flex items-baseline space-x-8">
                <a href="#about" className="text-gray-600 hover:text-gray-900 px-3 py-2 text-sm font-medium">About</a>
                <a href="#impact" className="text-gray-600 hover:text-gray-900 px-3 py-2 text-sm font-medium">Our Impact</a>
                <a href="#brands" className="text-gray-600 hover:text-gray-900 px-3 py-2 text-sm font-medium">Our Brands</a>
                <a href="#contact" className="text-gray-600 hover:text-gray-900 px-3 py-2 text-sm font-medium">Contact</a>
                <a href="/admin" className="text-gray-600 hover:text-gray-900 px-3 py-2 text-sm font-medium">Admin</a>
                <a href="/store" className="bg-emerald-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-emerald-700">
                  Shop Now
                </a>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative overflow-hidden" style={{ backgroundColor: `${primaryColor}10` }}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <div className="text-center">
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
              Empowering Rural
              <span className="block" style={{ color: primaryColor }}>Communities</span>
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Through ethical sourcing, sustainable practices, and meaningful partnerships 
              that create lasting positive change in rural communities worldwide.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <a 
                href="/store"
                className={`inline-flex items-center px-8 py-4 text-white font-semibold rounded-lg transition-colors`}
                style={{ backgroundColor: primaryColor }}
              >
                Explore Our Brands
                <ArrowRight className="ml-2 h-5 w-5" />
              </a>
              <a 
                href="#about"
                className="inline-flex items-center px-8 py-4 border-2 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-colors"
                style={{ borderColor: primaryColor }}
              >
                Learn Our Story
              </a>
            </div>
          </div>
        </div>
      </section>

      {/* Impact Section */}
      <section id="impact" className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Creating Meaningful Change
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Our approach to rural empowerment through ethical business practices 
              and sustainable community development.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow">
              <div className="text-4xl mb-4">🌱</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Sustainable Sourcing</h3>
              <p className="text-gray-600">
                We work directly with rural artisans and farmers, ensuring fair prices and 
                sustainable practices that benefit both communities and the environment.
              </p>
            </div>

            <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow">
              <div className="text-4xl mb-4">🤝</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Community Partnerships</h3>
              <p className="text-gray-600">
                Building long-term relationships with rural communities, providing training, 
                resources, and market access to help them thrive.
              </p>
            </div>

            <div className="bg-white rounded-2xl p-8 shadow-sm hover:shadow-md transition-shadow">
              <div className="text-4xl mb-4">🎨</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Preserving Heritage</h3>
              <p className="text-gray-600">
                Supporting traditional craftsmanship and cultural heritage while helping 
                artisans reach global markets with their authentic creations.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Brands Section */}
      <section id="brands" className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Our Brands
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Discover our portfolio of ethical brands, each with a unique mission 
              to support rural communities and sustainable practices.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
            <a 
              href="/store"
              className="group bg-gradient-to-br from-emerald-50 to-emerald-100 rounded-2xl p-8 hover:shadow-lg transition-all"
            >
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-2xl font-bold text-emerald-900">Heritage Craft Co.</h3>
                <ChevronRight className="h-6 w-6 text-emerald-600 group-hover:translate-x-1 transition-transform" />
              </div>
              <p className="text-emerald-700 mb-4">
                Authentic handcrafted treasures from skilled artisans worldwide. 
                Each piece tells a story of tradition and cultural heritage.
              </p>
              <div className="flex items-center text-emerald-600">
                <span className="font-semibold">Shop Collection</span>
                <ArrowRight className="ml-2 h-4 w-4" />
              </div>
            </a>

            <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl p-8 border-2 border-dashed border-gray-300">
              <div className="text-center">
                <div className="text-4xl mb-4">🚀</div>
                <h3 className="text-xl font-semibold text-gray-700 mb-3">More Brands Coming Soon</h3>
                <p className="text-gray-600">
                  We're constantly expanding our portfolio of ethical brands. 
                  Stay tuned for exciting new partnerships.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Statistics Section */}
      <section className="py-20" style={{ backgroundColor: `${primaryColor}10` }}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold mb-2" style={{ color: primaryColor }}>500+</div>
              <div className="text-gray-600">Artisan Partners</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2" style={{ color: primaryColor }}>50+</div>
              <div className="text-gray-600">Rural Communities</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2" style={{ color: primaryColor }}>10,000+</div>
              <div className="text-gray-600">Products Sold</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2" style={{ color: primaryColor }}>$2M+</div>
              <div className="text-gray-600">Community Impact</div>
            </div>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <ContactForm />
      
      {/* Newsletter Section */}
      <NewsletterSignup />
      
      {/* Footer */}
      <footer className="bg-gray-900 text-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8">
            <div className="col-span-2">
              <div className="text-2xl font-bold mb-4" style={{ color: primaryColor }}>
                {companyName}
              </div>
              <p className="text-gray-300 mb-6 max-w-md">
                {tagline} through ethical sourcing, sustainable practices, 
                and meaningful partnerships that create lasting positive change.
              </p>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Our Brands</h4>
              <ul className="space-y-2">
                <li><a href="/store" className="text-gray-400 hover:text-emerald-400 transition-colors">Heritage Craft Co.</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Quick Links</h4>
              <ul className="space-y-2">
                <li><a href="#contact" className="text-gray-400 hover:text-emerald-400 transition-colors">Contact Us</a></li>
                <li><a href="/admin" className="text-gray-400 hover:text-emerald-400 transition-colors">Admin Portal</a></li>
                <li><a href="#about" className="text-gray-400 hover:text-emerald-400 transition-colors">About Us</a></li>
                <li><a href="#impact" className="text-gray-400 hover:text-emerald-400 transition-colors">Our Impact</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-12 pt-8 text-center text-gray-400">
            <p>&copy; 2024 {companyName}. All rights reserved. | Built with ❤️ for rural empowerment</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default TrulyRuralHomepage;