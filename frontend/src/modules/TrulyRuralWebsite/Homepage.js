import React, { useState, useEffect } from 'react';
import { useModule } from '../ModuleSystem';
import { ChevronRight, Heart, Users, Globe, Award, ArrowRight, Play, MapPin, Star } from 'lucide-react';
import ContactForm from '../../components/ui/ContactForm';
import NewsletterSignup from '../../components/ui/NewsletterSignup';

const TrulyRuralHomepage = () => {
  const { moduleConfig, activeWebsite } = useModule();
  const [config, setConfig] = useState({});
  const [currentSlide, setCurrentSlide] = useState(0);
  const [countUp, setCountUp] = useState({ artisans: 0, communities: 0, revenue: 0, countries: 0 });

  // Hero carousel slides
  const heroSlides = [
    {
      image: "https://images.unsplash.com/photo-1609137144813-7d9921338f24?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
      title: "Empowering Rural Artisans",
      subtitle: "Connecting traditional craftsmanship with global markets",
      cta: "Discover Our Impact"
    },
    {
      image: "https://images.unsplash.com/photo-1594736797933-d0401ba2fe65?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
      title: "Sustainable Agriculture",
      subtitle: "Supporting farmers with ethical sourcing and fair trade practices",
      cta: "Meet Our Farmers"
    },
    {
      image: "https://images.unsplash.com/photo-1578662996442-48f60103fc96?ixlib=rb-4.0.3&auto=format&fit=crop&w=2000&q=80",
      title: "Cultural Heritage",
      subtitle: "Preserving traditions while creating modern opportunities",
      cta: "Explore Traditions"
    }
  ];

  useEffect(() => {
    // Load website-specific configuration
    loadConfiguration();
    
    // Auto-rotate carousel
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % heroSlides.length);
    }, 6000);
    
    // Count-up animation for statistics
    const countTimer = setTimeout(() => {
      setCountUp({
        artisans: 1250,
        communities: 85,
        revenue: 2.8,
        countries: 15
      });
    }, 2000);
    
    return () => {
      clearInterval(timer);
      clearTimeout(countTimer);
    };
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
      {/* Enhanced Navigation */}
      <nav className="bg-white/95 backdrop-blur-sm shadow-lg border-b fixed w-full z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-20">
            <div className="flex items-center">
              <div className="text-3xl font-bold" style={{ color: primaryColor }}>
                {companyName}
              </div>
              <span className="ml-3 text-sm text-gray-500 hidden md:block">Empowering Communities Worldwide</span>
            </div>
            <div className="hidden md:block">
              <div className="ml-10 flex items-baseline space-x-6">
                <a href="#about" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">About</a>
                <a href="#ecosystem" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Ecosystem</a>
                <a href="#impact" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Impact</a>
                <a href="#brands" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Brands</a>
                <a href="#stories" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Stories</a>
                <a href="#contact" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Contact</a>
                <a href="/admin" className="text-gray-600 hover:text-emerald-600 px-3 py-2 text-sm font-medium transition-colors">Admin</a>
                <a href="/store" className="bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-6 py-3 rounded-full text-sm font-semibold hover:from-emerald-700 hover:to-teal-700 transition-all transform hover:scale-105 shadow-lg">
                  Shop Now
                </a>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Carousel Section */}
      <section className="relative h-screen overflow-hidden">
        {heroSlides.map((slide, index) => (
          <div
            key={index}
            className={`absolute inset-0 transition-all duration-1000 ease-in-out ${
              index === currentSlide ? 'opacity-100 scale-100' : 'opacity-0 scale-105'
            }`}
          >
            <div 
              className="absolute inset-0 bg-cover bg-center transform transition-transform duration-1000"
              style={{ backgroundImage: `url(${slide.image})` }}
            />
            <div className="absolute inset-0 bg-gradient-to-r from-black/60 via-black/40 to-black/60" />
          </div>
        ))}
        
        <div className="relative z-10 flex items-center justify-center h-full text-center text-white px-4">
          <div className="max-w-6xl mx-auto">
            <div className="animate-fade-in-up">
              <h1 className="text-6xl md:text-8xl font-bold mb-6 leading-tight">
                {heroSlides[currentSlide].title}
              </h1>
              <p className="text-2xl md:text-3xl mb-8 max-w-4xl mx-auto font-light opacity-90">
                {heroSlides[currentSlide].subtitle}
              </p>
              <div className="flex flex-col sm:flex-row gap-6 justify-center items-center">
                <a 
                  href="#ecosystem" 
                  className="bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-10 py-5 rounded-full text-xl font-semibold hover:from-emerald-700 hover:to-teal-700 transition-all transform hover:scale-105 shadow-2xl flex items-center"
                >
                  Explore Our Ecosystem
                  <ArrowRight className="ml-3 h-6 w-6" />
                </a>
                <a 
                  href="#impact" 
                  className="border-2 border-white text-white px-10 py-5 rounded-full text-xl font-semibold hover:bg-white hover:text-gray-900 transition-all transform hover:scale-105 flex items-center backdrop-blur-sm"
                >
                  <Play className="mr-3 h-6 w-6" />
                  {heroSlides[currentSlide].cta}
                </a>
              </div>
            </div>
          </div>
        </div>

        {/* Carousel Indicators */}
        <div className="absolute bottom-10 left-1/2 transform -translate-x-1/2 flex space-x-3">
          {heroSlides.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentSlide(index)}
              className={`w-4 h-4 rounded-full transition-all duration-300 ${
                index === currentSlide 
                  ? 'bg-white shadow-lg scale-125' 
                  : 'bg-white/50 hover:bg-white/70'
              }`}
            />
          ))}
        </div>

        {/* Scroll indicator */}
        <div className="absolute bottom-10 right-10 text-white animate-bounce">
          <div className="flex flex-col items-center">
            <span className="text-sm mb-2">Scroll</span>
            <div className="w-px h-8 bg-white/50"></div>
          </div>
        </div>
      </section>

      {/* Global Impact Statistics */}
      <section className="py-20 bg-gradient-to-r from-emerald-600 via-teal-600 to-blue-600 text-white relative overflow-hidden">
        <div className="absolute inset-0 bg-black/10"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-5xl font-bold mb-6">Our Global Impact</h2>
            <p className="text-2xl opacity-90 max-w-3xl mx-auto">
              Real numbers, real change, real communities empowered across the globe
            </p>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            <div className="text-center group">
              <div className="text-6xl md:text-8xl font-bold mb-4 bg-gradient-to-br from-white to-emerald-100 bg-clip-text text-transparent">
                {countUp.artisans.toLocaleString()}+
              </div>
              <div className="text-xl opacity-90">Artisans Empowered</div>
              <div className="text-sm opacity-70 mt-2">Across 5 continents</div>
            </div>
            <div className="text-center group">
              <div className="text-6xl md:text-8xl font-bold mb-4 bg-gradient-to-br from-white to-emerald-100 bg-clip-text text-transparent">
                {countUp.communities}+
              </div>
              <div className="text-xl opacity-90">Communities Reached</div>
              <div className="text-sm opacity-70 mt-2">Rural villages supported</div>
            </div>
            <div className="text-center group">
              <div className="text-6xl md:text-8xl font-bold mb-4 bg-gradient-to-br from-white to-emerald-100 bg-clip-text text-transparent">
                ${countUp.revenue}M+
              </div>
              <div className="text-xl opacity-90">Revenue Generated</div>
              <div className="text-sm opacity-70 mt-2">Directly to communities</div>
            </div>
            <div className="text-center group">
              <div className="text-6xl md:text-8xl font-bold mb-4 bg-gradient-to-br from-white to-emerald-100 bg-clip-text text-transparent">
                {countUp.countries}+
              </div>
              <div className="text-xl opacity-90">Countries Impacted</div>
              <div className="text-sm opacity-70 mt-2">And growing</div>
            </div>
          </div>
        </div>
      </section>

      {/* Business Ecosystem Section */}
      <section id="ecosystem" className="py-24 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-20">
            <h2 className="text-5xl font-bold text-gray-900 mb-6">Our Business Ecosystem</h2>
            <p className="text-2xl text-gray-600 max-w-4xl mx-auto leading-relaxed">
              A comprehensive approach to rural empowerment through diverse business verticals, 
              each designed to create sustainable impact and meaningful change.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 xl:grid-cols-4 gap-8">
            {/* Fashion & Handicrafts - Active */}
            <div className="bg-white rounded-3xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-4 group">
              <div className="h-56 bg-gradient-to-br from-pink-400 via-rose-500 to-red-600 relative overflow-hidden">
                <div className="absolute inset-0 bg-black/20"></div>
                <div className="absolute top-4 right-4 bg-white/20 backdrop-blur-sm rounded-full p-2">
                  <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
                </div>
                <div className="absolute bottom-4 left-4 text-white">
                  <div className="text-sm opacity-80">Live Now</div>
                </div>
              </div>
              <div className="p-8">
                <div className="w-16 h-16 bg-gradient-to-br from-pink-100 to-rose-100 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                  <span className="text-3xl">👗</span>
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Fashion & Handicrafts</h3>
                <p className="text-gray-600 mb-6 leading-relaxed">
                  Sustainable fashion and traditional handicrafts connecting artisans with global markets through ethical practices.
                </p>
                <a href="/store" className="text-pink-600 font-bold hover:text-pink-700 flex items-center group-hover:translate-x-2 transition-transform">
                  Explore Collection
                  <ArrowRight className="ml-2 h-5 w-5" />
                </a>
              </div>
            </div>

            {/* Home & Decor */}
            <div className="bg-white rounded-3xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-4 group">
              <div className="h-56 bg-gradient-to-br from-blue-400 via-indigo-500 to-purple-600 relative overflow-hidden">
                <div className="absolute inset-0 bg-black/20"></div>
                <div className="absolute top-4 right-4 bg-white/20 backdrop-blur-sm rounded-full p-2">
                  <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
                </div>
                <div className="absolute bottom-4 left-4 text-white">
                  <div className="text-sm opacity-80">Q2 2024</div>
                </div>
              </div>
              <div className="p-8">
                <div className="w-16 h-16 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                  <span className="text-3xl">🏠</span>
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Home & Decor</h3>
                <p className="text-gray-600 mb-6 leading-relaxed">
                  Handcrafted home decor items that bring rural artistry into modern spaces with authentic craftsmanship.
                </p>
                <span className="text-blue-600 font-bold px-4 py-2 bg-blue-50 rounded-full text-sm">
                  Coming Soon
                </span>
              </div>
            </div>

            {/* Agriculture & Food */}
            <div className="bg-white rounded-3xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-4 group">
              <div className="h-56 bg-gradient-to-br from-green-400 via-emerald-500 to-teal-600 relative overflow-hidden">
                <div className="absolute inset-0 bg-black/20"></div>
                <div className="absolute top-4 right-4 bg-white/20 backdrop-blur-sm rounded-full p-2">
                  <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
                </div>
                <div className="absolute bottom-4 left-4 text-white">
                  <div className="text-sm opacity-80">Q3 2024</div>
                </div>
              </div>
              <div className="p-8">
                <div className="w-16 h-16 bg-gradient-to-br from-green-100 to-emerald-100 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                  <span className="text-3xl">🌾</span>
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Agriculture & Food</h3>
                <p className="text-gray-600 mb-6 leading-relaxed">
                  Organic produce and traditional food products directly from rural farmers with fair trade certification.
                </p>
                <span className="text-green-600 font-bold px-4 py-2 bg-green-50 rounded-full text-sm">
                  Coming Soon
                </span>
              </div>
            </div>

            {/* Consulting Services */}
            <div className="bg-white rounded-3xl shadow-xl overflow-hidden hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-4 group">
              <div className="h-56 bg-gradient-to-br from-purple-400 via-violet-500 to-indigo-600 relative overflow-hidden">
                <div className="absolute inset-0 bg-black/20"></div>
                <div className="absolute top-4 right-4 bg-white/20 backdrop-blur-sm rounded-full p-2">
                  <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></div>
                </div>
                <div className="absolute bottom-4 left-4 text-white">
                  <div className="text-sm opacity-80">Available</div>
                </div>
              </div>
              <div className="p-8">
                <div className="w-16 h-16 bg-gradient-to-br from-purple-100 to-violet-100 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                  <span className="text-3xl">💼</span>
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Consulting Services</h3>
                <p className="text-gray-600 mb-6 leading-relaxed">
                  Expert consulting for rural development, sustainability, and community empowerment strategies.
                </p>
                <a href="#contact" className="text-purple-600 font-bold hover:text-purple-700 flex items-center group-hover:translate-x-2 transition-transform">
                  Learn More
                  <ArrowRight className="ml-2 h-5 w-5" />
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Featured Brand Spotlight */}
      <section id="brands" className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
            <div className="order-2 lg:order-1">
              <div className="inline-block px-4 py-2 bg-emerald-100 rounded-full text-emerald-800 font-semibold mb-6">
                ⭐ Featured Brand
              </div>
              <h2 className="text-5xl font-bold text-gray-900 mb-8">Heritage Craft Co.</h2>
              <p className="text-xl text-gray-600 mb-8 leading-relaxed">
                Our flagship D2C fashion brand showcasing the finest traditional handicrafts and sustainable fashion pieces from skilled rural artisans across 15 countries. Each piece tells a story of heritage, skill, and sustainable craftsmanship.
              </p>
              <div className="space-y-6 mb-10">
                <div className="flex items-start">
                  <div className="w-8 h-8 bg-emerald-500 rounded-full flex items-center justify-center mr-4 flex-shrink-0">
                    <span className="text-white text-sm">✓</span>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900">100% Ethically Sourced Materials</h4>
                    <p className="text-gray-600">Every material is sourced directly from verified sustainable suppliers</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <div className="w-8 h-8 bg-emerald-500 rounded-full flex items-center justify-center mr-4 flex-shrink-0">
                    <span className="text-white text-sm">✓</span>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Fair Trade Certified Artisans</h4>
                    <p className="text-gray-600">All our artisan partners receive fair wages and working conditions</p>
                  </div>
                </div>
                <div className="flex items-start">
                  <div className="w-8 h-8 bg-emerald-500 rounded-full flex items-center justify-center mr-4 flex-shrink-0">
                    <span className="text-white text-sm">✓</span>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Carbon Neutral Shipping</h4>
                    <p className="text-gray-600">We offset 100% of our shipping emissions through verified projects</p>
                  </div>
                </div>
              </div>
              <a 
                href="/store" 
                className="bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-10 py-5 rounded-full text-xl font-semibold hover:from-emerald-700 hover:to-teal-700 transition-all transform hover:scale-105 shadow-xl inline-flex items-center"
              >
                Shop Heritage Craft Co.
                <ArrowRight className="ml-3 h-6 w-6" />
              </a>
            </div>
            <div className="order-1 lg:order-2 relative">
              <div className="grid grid-cols-2 gap-6">
                <div className="space-y-6">
                  <img 
                    src="https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                    alt="Handcrafted Fashion" 
                    className="rounded-3xl shadow-2xl transform rotate-3 hover:rotate-0 transition-transform duration-500"
                  />
                  <img 
                    src="https://images.unsplash.com/photo-1586023492125-27b2c045efd7?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                    alt="Artisan at Work" 
                    className="rounded-3xl shadow-2xl transform -rotate-2 hover:rotate-0 transition-transform duration-500"
                  />
                </div>
                <div className="space-y-6 mt-12">
                  <img 
                    src="https://images.unsplash.com/photo-1578662996442-48f60103fc96?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                    alt="Traditional Crafts" 
                    className="rounded-3xl shadow-2xl transform rotate-2 hover:rotate-0 transition-transform duration-500"
                  />
                  <img 
                    src="https://images.unsplash.com/photo-1609137144813-7d9921338f24?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                    alt="Community Impact" 
                    className="rounded-3xl shadow-2xl transform -rotate-1 hover:rotate-0 transition-transform duration-500"
                  />
                </div>
              </div>
              <div className="absolute -top-6 -right-6 w-32 h-32 bg-gradient-to-br from-emerald-400 to-teal-500 rounded-full opacity-20 animate-pulse"></div>
              <div className="absolute -bottom-6 -left-6 w-24 h-24 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-full opacity-20 animate-pulse delay-300"></div>
            </div>
          </div>
        </div>
      </section>

      {/* Our Approach Section */}
      <section id="about" className="py-24 bg-gradient-to-br from-emerald-50 to-teal-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-20">
            <h2 className="text-5xl font-bold text-gray-900 mb-6">Our Holistic Approach</h2>
            <p className="text-2xl text-gray-600 max-w-4xl mx-auto leading-relaxed">
              We don't just buy and sell. We build lasting partnerships, provide comprehensive support, 
              and create sustainable ecosystems that benefit everyone involved.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
            <div className="text-center group">
              <div className="w-24 h-24 bg-gradient-to-br from-emerald-400 to-teal-500 rounded-3xl flex items-center justify-center mx-auto mb-8 shadow-2xl group-hover:scale-110 transition-transform duration-300">
                <span className="text-4xl text-white">🌱</span>
              </div>
              <h3 className="text-3xl font-bold text-gray-900 mb-6">Sustainable Sourcing</h3>
              <p className="text-gray-600 text-lg leading-relaxed">
                Direct partnerships with rural artisans and farmers, ensuring fair prices, 
                sustainable practices, and environmental responsibility at every step of our supply chain.
              </p>
            </div>
            
            <div className="text-center group">
              <div className="w-24 h-24 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-3xl flex items-center justify-center mx-auto mb-8 shadow-2xl group-hover:scale-110 transition-transform duration-300">
                <span className="text-4xl text-white">🤝</span>
              </div>
              <h3 className="text-3xl font-bold text-gray-900 mb-6">Community Development</h3>
              <p className="text-gray-600 text-lg leading-relaxed">
                Comprehensive support including training programs, resource access, 
                technology adoption, and market linkage to build thriving, self-sustaining communities.
              </p>
            </div>
            
            <div className="text-center group">
              <div className="w-24 h-24 bg-gradient-to-br from-purple-400 to-pink-500 rounded-3xl flex items-center justify-center mx-auto mb-8 shadow-2xl group-hover:scale-110 transition-transform duration-300">
                <span className="text-4xl text-white">🎨</span>
              </div>
              <h3 className="text-3xl font-bold text-gray-900 mb-6">Heritage Preservation</h3>
              <p className="text-gray-600 text-lg leading-relaxed">
                Protecting traditional craftsmanship and cultural heritage while helping 
                artisans reach global markets and preserve their authentic techniques for future generations.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Impact Stories Section */}
      <section id="stories" className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-20">
            <h2 className="text-5xl font-bold text-gray-900 mb-6">Stories of Transformation</h2>
            <p className="text-2xl text-gray-600">Real stories from the communities we serve around the world</p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
            <div className="bg-white rounded-3xl overflow-hidden shadow-xl hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-2">
              <div className="relative">
                <img 
                  src="https://images.unsplash.com/photo-1594736797933-d0401ba2fe65?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                  alt="Artisan Story" 
                  className="w-full h-64 object-cover"
                />
                <div className="absolute top-4 left-4 flex items-center bg-white/90 backdrop-blur-sm rounded-full px-3 py-1">
                  <MapPin className="h-4 w-4 text-emerald-600 mr-1" />
                  <span className="text-sm font-medium text-gray-800">Rajasthan, India</span>
                </div>
                <div className="absolute bottom-4 right-4 flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="h-4 w-4 text-yellow-400 fill-current" />
                  ))}
                </div>
              </div>
              <div className="p-8">
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Priya's Weaving Collective</h3>
                <p className="text-gray-600 mb-6 leading-relaxed text-lg">
                  "Truly Rural helped our women's collective increase income by 400% while preserving our traditional weaving techniques. Now our daughters can go to university."
                </p>
                <div className="flex items-center justify-between">
                  <div className="flex items-center">
                    <div className="w-10 h-10 bg-emerald-500 rounded-full flex items-center justify-center">
                      <span className="text-white font-bold">P</span>
                    </div>
                    <div className="ml-3">
                      <div className="font-semibold text-gray-900">Priya Sharma</div>
                      <div className="text-sm text-gray-500">Master Weaver</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-3xl overflow-hidden shadow-xl hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-2">
              <div className="relative">
                <img 
                  src="https://images.unsplash.com/photo-1609137144813-7d9921338f24?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                  alt="Farmer Story" 
                  className="w-full h-64 object-cover"
                />
                <div className="absolute top-4 left-4 flex items-center bg-white/90 backdrop-blur-sm rounded-full px-3 py-1">
                  <MapPin className="h-4 w-4 text-emerald-600 mr-1" />
                  <span className="text-sm font-medium text-gray-800">Guatemala</span>
                </div>
                <div className="absolute bottom-4 right-4 flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="h-4 w-4 text-yellow-400 fill-current" />
                  ))}
                </div>
              </div>
              <div className="p-8">
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Carlos' Coffee Cooperative</h3>
                <p className="text-gray-600 mb-6 leading-relaxed text-lg">
                  "Fair trade partnerships allowed us to invest in sustainable farming and provide education for our children. Our community is thriving like never before."
                </p>
                <div className="flex items-center justify-between">
                  <div className="flex items-center">
                    <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center">
                      <span className="text-white font-bold">C</span>
                    </div>
                    <div className="ml-3">
                      <div className="font-semibold text-gray-900">Carlos Mendez</div>
                      <div className="text-sm text-gray-500">Coffee Grower</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-3xl overflow-hidden shadow-xl hover:shadow-2xl transition-all duration-500 transform hover:-translate-y-2">
              <div className="relative">
                <img 
                  src="https://images.unsplash.com/photo-1578662996442-48f60103fc96?ixlib=rb-4.0.3&auto=format&fit=crop&w=500&q=80" 
                  alt="Craft Story" 
                  className="w-full h-64 object-cover"
                />
                <div className="absolute top-4 left-4 flex items-center bg-white/90 backdrop-blur-sm rounded-full px-3 py-1">
                  <MapPin className="h-4 w-4 text-emerald-600 mr-1" />
                  <span className="text-sm font-medium text-gray-800">Peru</span>
                </div>
                <div className="absolute bottom-4 right-4 flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="h-4 w-4 text-yellow-400 fill-current" />
                  ))}
                </div>
              </div>
              <div className="p-8">
                <h3 className="text-2xl font-bold text-gray-900 mb-4">Elena's Pottery Workshop</h3>
                <p className="text-gray-600 mb-6 leading-relaxed text-lg">
                  "Now our traditional pottery reaches customers worldwide while training the next generation of artisans. Our heritage lives on and prospers."
                </p>
                <div className="flex items-center justify-between">
                  <div className="flex items-center">
                    <div className="w-10 h-10 bg-purple-500 rounded-full flex items-center justify-center">
                      <span className="text-white font-bold">E</span>
                    </div>
                    <div className="ml-3">
                      <div className="font-semibold text-gray-900">Elena Rodriguez</div>
                      <div className="text-sm text-gray-500">Master Potter</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="contact" className="py-24 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-5xl mx-auto">
            <div className="text-center mb-16">
              <h2 className="text-5xl font-bold text-gray-900 mb-6">Let's Create Impact Together</h2>
              <p className="text-2xl text-gray-600 leading-relaxed">
                Whether you're an artisan, partner, investor, or someone who believes in our mission, 
                we'd love to hear from you and explore how we can work together.
              </p>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-16">
              <div>
                <h3 className="text-3xl font-bold text-gray-900 mb-8">Get in Touch</h3>
                <div className="space-y-6">
                  <div className="flex items-start group">
                    <div className="w-12 h-12 bg-emerald-500 rounded-2xl flex items-center justify-center mr-6 flex-shrink-0 group-hover:scale-110 transition-transform">
                      <span className="text-white text-lg">📧</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-900 text-lg">Email Us</div>
                      <div className="text-gray-600 text-lg">hello@trulyrural.com</div>
                      <div className="text-gray-500">We respond within 24 hours</div>
                    </div>
                  </div>
                  <div className="flex items-start group">
                    <div className="w-12 h-12 bg-emerald-500 rounded-2xl flex items-center justify-center mr-6 flex-shrink-0 group-hover:scale-110 transition-transform">
                      <span className="text-white text-lg">📞</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-900 text-lg">Call Us</div>
                      <div className="text-gray-600 text-lg">+1 (555) 123-4567</div>
                      <div className="text-gray-500">Mon-Fri, 9AM-6PM EST</div>
                    </div>
                  </div>
                  <div className="flex items-start group">
                    <div className="w-12 h-12 bg-emerald-500 rounded-2xl flex items-center justify-center mr-6 flex-shrink-0 group-hover:scale-110 transition-transform">
                      <span className="text-white text-lg">📍</span>
                    </div>
                    <div>
                      <div className="font-bold text-gray-900 text-lg">Visit Us</div>
                      <div className="text-gray-600 text-lg">
                        123 Rural Development Street<br />
                        Impact Center, NY 10001
                      </div>
                      <div className="text-gray-500">Open for meetings by appointment</div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="bg-white rounded-3xl p-8 shadow-xl">
                <ContactForm />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Newsletter Section */}
      <section className="py-24 bg-gradient-to-r from-emerald-600 via-teal-600 to-blue-600 relative overflow-hidden">
        <div className="absolute inset-0 bg-black/10"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-5xl mx-auto text-center">
            <h2 className="text-5xl font-bold text-white mb-6">Stay Connected with Our Journey</h2>
            <p className="text-2xl text-emerald-100 mb-12 leading-relaxed">
              Subscribe to our newsletter for updates on new brands, impact stories, 
              artisan features, and exclusive behind-the-scenes content from our global community.
            </p>
            <div className="bg-white/10 backdrop-blur-sm rounded-3xl p-8 mb-8">
              <NewsletterSignup />
            </div>
            <p className="text-emerald-200 text-lg">
              Join 10,000+ others who believe in empowering rural communities.
              <br />No spam, unsubscribe anytime. We respect your privacy.
            </p>
          </div>
        </div>
      </section>

      {/* Enhanced Footer */}
      <footer className="bg-gray-900 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-12">
            <div className="lg:col-span-2">
              <h3 className="text-4xl font-bold text-emerald-400 mb-6">{companyName}</h3>
              <p className="text-gray-300 mb-8 text-lg leading-relaxed">
                {tagline} through ethical sourcing, sustainable practices, and meaningful partnerships that 
                create lasting positive change worldwide. Join us in building a more equitable future.
              </p>
              <div className="flex space-x-4">
                <a href="#" className="w-12 h-12 bg-emerald-600 rounded-2xl flex items-center justify-center hover:bg-emerald-700 transition-colors">
                  <span className="text-lg">f</span>
                </a>
                <a href="#" className="w-12 h-12 bg-emerald-600 rounded-2xl flex items-center justify-center hover:bg-emerald-700 transition-colors">
                  <span className="text-lg">t</span>
                </a>
                <a href="#" className="w-12 h-12 bg-emerald-600 rounded-2xl flex items-center justify-center hover:bg-emerald-700 transition-colors">
                  <span className="text-lg">in</span>
                </a>
                <a href="#" className="w-12 h-12 bg-emerald-600 rounded-2xl flex items-center justify-center hover:bg-emerald-700 transition-colors">
                  <span className="text-lg">ig</span>
                </a>
              </div>
            </div>
            
            <div>
              <h4 className="text-xl font-semibold mb-6">Our Brands</h4>
              <ul className="space-y-3">
                <li><a href="/store" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Heritage Craft Co.</a></li>
                <li><span className="text-gray-500 text-lg">Home & Decor (Soon)</span></li>
                <li><span className="text-gray-500 text-lg">AgriProducts (Soon)</span></li>
                <li><span className="text-gray-500 text-lg">Consulting Services</span></li>
              </ul>
            </div>
            
            <div>
              <h4 className="text-xl font-semibold mb-6">Company</h4>
              <ul className="space-y-3">
                <li><a href="#about" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">About Us</a></li>
                <li><a href="#impact" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Our Impact</a></li>
                <li><a href="#stories" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Success Stories</a></li>
                <li><a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Careers</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="text-xl font-semibold mb-6">Quick Links</h4>
              <ul className="space-y-3">
                <li><a href="#contact" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Contact Us</a></li>
                <li><a href="/admin" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Admin Portal</a></li>
                <li><a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Press Kit</a></li>
                <li><a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors text-lg">Partnership</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-16 pt-10 text-center">
            <p className="text-gray-400 text-lg">
              © 2024 {companyName}. All rights reserved. | Built with ❤️ for rural empowerment | 
              <a href="#" className="hover:text-emerald-400 transition-colors ml-2">Privacy Policy</a> | 
              <a href="#" className="hover:text-emerald-400 transition-colors ml-2">Terms of Service</a>
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default TrulyRuralHomepage;