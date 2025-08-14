import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';
import Store from './store';
import AdminDashboard from './admin';
import { ChevronRight, Heart, Users, Globe, Award, ArrowRight, Menu, X, Send, CheckCircle } from 'lucide-react';

// Contact Form Component
const ContactForm = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: ''
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/contact`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (response.ok) {
        setSubmitted(true);
        setFormData({ name: '', email: '', subject: '', message: '' });
        
        // Track analytics event
        try {
          await fetch(`${backendUrl}/api/analytics/track-event`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              event_type: 'CONTACT_FORM_SUBMITTED',
              properties: {
                form_type: 'main_contact',
                subject_category: formData.subject,
                form_location: 'homepage'
              }
            }),
          });
        } catch (analyticsError) {
          console.log('Analytics tracking failed:', analyticsError);
        }
      } else {
        alert('Failed to submit form. Please try again.');
      }
    } catch (error) {
      console.error('Error submitting form:', error);
      alert('Failed to submit form. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  if (submitted) {
    return (
      <div className="text-center py-8">
        <CheckCircle className="h-16 w-16 text-emerald-400 mx-auto mb-4" />
        <h3 className="text-xl font-bold text-white mb-2">Message Sent!</h3>
        <p className="text-emerald-100">Thank you for reaching out. We'll get back to you soon.</p>
        <button 
          onClick={() => setSubmitted(false)}
          className="mt-4 text-emerald-400 hover:text-white transition-colors"
        >
          Send Another Message
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <input
          type="text"
          name="name"
          placeholder="Your Name"
          value={formData.name}
          onChange={handleChange}
          required
          className="w-full p-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent"
        />
      </div>
      <div>
        <input
          type="email"
          name="email"
          placeholder="Your Email"
          value={formData.email}
          onChange={handleChange}
          required
          className="w-full p-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent"
        />
      </div>
      <div>
        <input
          type="text"
          name="subject"
          placeholder="Subject"
          value={formData.subject}
          onChange={handleChange}
          required
          className="w-full p-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent"
        />
      </div>
      <div>
        <textarea
          name="message"
          placeholder="Your Message"
          value={formData.message}
          onChange={handleChange}
          required
          rows="4"
          className="w-full p-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent resize-none"
        />
      </div>
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-3 px-6 rounded-lg font-semibold transition-colors flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        <Send className="h-5 w-5" />
        <span>{isSubmitting ? 'Sending...' : 'Send Message'}</span>
      </button>
    </form>
  );
};

// Newsletter Signup Component
const NewsletterSignup = () => {
  const [email, setEmail] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [subscribed, setSubscribed] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);

    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/newsletter/subscribe`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email }),
      });

      if (response.ok) {
        setSubscribed(true);
        setEmail('');
      } else {
        alert('Failed to subscribe. Please try again.');
      }
    } catch (error) {
      console.error('Error subscribing:', error);
      alert('Failed to subscribe. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (subscribed) {
    return (
      <div className="text-center py-4">
        <CheckCircle className="h-12 w-12 text-emerald-400 mx-auto mb-2" />
        <p className="text-white font-semibold">Successfully subscribed!</p>
        <p className="text-emerald-100 text-sm">Thank you for joining our community.</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <input
          type="email"
          placeholder="Enter your email address"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          className="w-full p-3 bg-white/20 border border-white/30 rounded-lg text-white placeholder-white/70 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent"
        />
      </div>
      <button
        type="submit"
        disabled={isSubmitting}
        className="w-full bg-emerald-600 hover:bg-emerald-700 text-white py-3 px-6 rounded-lg font-semibold transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isSubmitting ? 'Subscribing...' : 'Subscribe to Newsletter'}
      </button>
    </form>
  );
};

function ParentCompany() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [scrollY, setScrollY] = useState(0);

  useEffect(() => {
    const handleScroll = () => setScrollY(window.scrollY);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const subsidiaries = [
    {
      name: "Heritage Craft Co.",
      category: "Fashion & Handicrafts",
      description: "Authentic handwoven textiles and traditional crafts from rural artisans",
      image: "https://images.unsplash.com/photo-1598175658807-11c503af41cf",
      status: "Live Store",
      link: "/store"
    },
    {
      name: "Agri Connect",
      category: "Agricultural Products",
      description: "Organic produce and sustainable farming solutions",
      image: "https://images.unsplash.com/photo-1560493676-04071c5f467b",
      status: "Coming Soon",
      link: "#"
    },
    {
      name: "Rural Consulting",
      category: "Business Solutions",
      description: "Strategic consulting for rural development and sustainability",
      image: "https://images.unsplash.com/photo-1542744173-8e7e53415bb0",
      status: "Contact Us",
      link: "#contact"
    }
  ];

  const impactStats = [
    { number: "50,000+", label: "Rural Artisans Empowered" },
    { number: "200+", label: "Villages Connected" },
    { number: "1M+", label: "Sustainable Products Sold" },
    { number: "15", label: "Countries Reached" }
  ];

  return (
    <div className="App">
      {/* Navigation */}
      <nav className={`fixed top-0 w-full z-50 transition-all duration-300 ${
        scrollY > 50 ? 'bg-white/95 backdrop-blur-md shadow-lg' : 'bg-transparent'
      }`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="text-2xl font-bold text-emerald-700">
              Truly Rural
            </div>
            
            {/* Desktop Menu */}
            <div className="hidden md:flex space-x-8">
              <a href="#about" className="nav-link">Our Story</a>
              <a href="#impact" className="nav-link">Impact</a>
              <a href="#subsidiaries" className="nav-link">Our Brands</a>
              <a href="#contact" className="nav-link">Contact</a>
            </div>

            {/* Mobile Menu Button */}
            <button 
              className="md:hidden p-2"
              onClick={() => setIsMenuOpen(!isMenuOpen)}
            >
              {isMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>

        {/* Mobile Menu */}
        {isMenuOpen && (
          <div className="md:hidden bg-white/95 backdrop-blur-md border-t">
            <div className="px-4 py-2 space-y-2">
              <a href="#about" className="block py-2 nav-link">Our Story</a>
              <a href="#impact" className="block py-2 nav-link">Impact</a>
              <a href="#subsidiaries" className="block py-2 nav-link">Our Brands</a>
              <a href="#contact" className="block py-2 nav-link">Contact</a>
            </div>
          </div>
        )}
      </nav>

      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-overlay"></div>
        <div className="hero-content">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
            <div className="text-center max-w-4xl mx-auto">
              <h1 className="hero-title">
                Empowering Rural Communities,
                <span className="text-emerald-400"> One Craft at a Time</span>
              </h1>
              <p className="hero-subtitle">
                Connecting traditional artisans with global markets through ethical sourcing, 
                sustainable practices, and meaningful partnerships that transform lives.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center mt-8">
                <a href="#subsidiaries" className="cta-button primary">
                  Explore Our Brands
                  <ArrowRight className="ml-2 h-5 w-5" />
                </a>
                <a href="#about" className="cta-button secondary">
                  Our Story
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Impact Stats */}
      <section className="py-16 bg-emerald-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
            {impactStats.map((stat, index) => (
              <div key={index} className="text-center">
                <div className="text-4xl font-bold text-emerald-700 mb-2">
                  {stat.number}
                </div>
                <div className="text-gray-600 font-medium">
                  {stat.label}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* About Section */}
      <section id="about" className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="section-title">
                Our Story of
                <span className="text-emerald-600"> Transformation</span>
              </h2>
              <p className="text-lg text-gray-600 mb-6">
                Born from a vision to bridge the gap between rural artisans and global markets, 
                Truly Rural began as a mission to preserve traditional craftsmanship while 
                providing sustainable livelihoods to rural communities.
              </p>
              <div className="space-y-4">
                <div className="flex items-start space-x-3">
                  <Heart className="h-6 w-6 text-emerald-600 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Ethical Sourcing</h4>
                    <p className="text-gray-600">Direct partnerships ensuring fair wages and working conditions</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <Users className="h-6 w-6 text-emerald-600 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Community Impact</h4>
                    <p className="text-gray-600">Empowering entire villages through skill development and market access</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <Globe className="h-6 w-6 text-emerald-600 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Global Reach</h4>
                    <p className="text-gray-600">Connecting local craftsmanship with international appreciation</p>
                  </div>
                </div>
              </div>
            </div>
            <div className="relative">
              <img 
                src="https://images.unsplash.com/photo-1633112046092-a161d99563d1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzV8MHwxfHNlYXJjaHw0fHxjcmFmdHNtYW5zaGlwfGVufDB8fHx8MTc1NTExNTY4OXww&ixlib=rb-4.1.0&q=85"
                alt="Artisan at work"
                className="rounded-2xl shadow-2xl"
              />
              <div className="absolute -bottom-6 -right-6 bg-emerald-600 text-white p-6 rounded-xl shadow-lg">
                <Award className="h-8 w-8 mb-2" />
                <div className="font-bold">Certified</div>
                <div className="text-sm opacity-90">Fair Trade Partner</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Subsidiaries Section */}
      <section id="subsidiaries" className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="section-title">
              Our
              <span className="text-emerald-600"> Subsidiary Brands</span>
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Each brand represents a unique aspect of rural empowerment, from traditional crafts 
              to modern sustainable solutions.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {subsidiaries.map((subsidiary, index) => (
              <div key={index} className="subsidiary-card group">
                <div className="relative overflow-hidden rounded-t-2xl">
                  <img 
                    src={subsidiary.image}
                    alt={subsidiary.name}
                    className="w-full h-64 object-cover transition-transform duration-300 group-hover:scale-110"
                  />
                  <div className="absolute top-4 right-4">
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      subsidiary.status === 'Live Store' 
                        ? 'bg-emerald-600 text-white' 
                        : subsidiary.status === 'Coming Soon'
                        ? 'bg-amber-500 text-white'
                        : 'bg-blue-600 text-white'
                    }`}>
                      {subsidiary.status}
                    </span>
                  </div>
                </div>
                
                <div className="p-6">
                  <div className="text-sm text-emerald-600 font-medium mb-2">
                    {subsidiary.category}
                  </div>
                  <h3 className="text-xl font-bold text-gray-900 mb-3">
                    {subsidiary.name}
                  </h3>
                  <p className="text-gray-600 mb-4">
                    {subsidiary.description}
                  </p>
                  
                  <a 
                    href={subsidiary.link}
                    className="inline-flex items-center text-emerald-600 hover:text-emerald-700 font-medium transition-colors"
                  >
                    {subsidiary.status === 'Live Store' ? 'Visit Store' : 
                     subsidiary.status === 'Coming Soon' ? 'Learn More' : 'Contact Us'}
                    <ChevronRight className="ml-1 h-4 w-4" />
                  </a>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Impact Section */}
      <section id="impact" className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="section-title">
              Creating
              <span className="text-emerald-600"> Lasting Impact</span>
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Our commitment goes beyond business - we're building sustainable futures 
              for rural communities worldwide.
            </p>
          </div>

          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <img 
                src="https://images.unsplash.com/photo-1511306162219-1c5a469ab86c"
                alt="Traditional craftsmanship"
                className="rounded-2xl shadow-xl"
              />
            </div>
            <div className="space-y-6">
              <div className="impact-item">
                <h4 className="text-lg font-semibold text-gray-900 mb-2">
                  Preserving Traditional Skills
                </h4>
                <p className="text-gray-600">
                  We work with master craftspeople to document and pass on traditional 
                  techniques to younger generations, ensuring cultural heritage lives on.
                </p>
              </div>
              <div className="impact-item">
                <h4 className="text-lg font-semibold text-gray-900 mb-2">
                  Economic Empowerment
                </h4>
                <p className="text-gray-600">
                  Our fair trade practices ensure artisans receive 60% more income than 
                  traditional middleman arrangements, transforming entire communities.
                </p>
              </div>
              <div className="impact-item">
                <h4 className="text-lg font-semibold text-gray-900 mb-2">
                  Sustainable Practices
                </h4>
                <p className="text-gray-600">
                  From eco-friendly materials to carbon-neutral shipping, every aspect 
                  of our operations prioritizes environmental responsibility.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="contact" className="py-20 bg-emerald-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold mb-4">
              Get in Touch
            </h2>
            <p className="text-xl text-emerald-100 max-w-2xl mx-auto">
              Have questions about our mission or interested in partnering with us? 
              We'd love to hear from you.
            </p>
          </div>

          <div className="grid lg:grid-cols-2 gap-12">
            {/* Contact Form */}
            <div>
              <div className="bg-white/10 backdrop-blur rounded-2xl p-8">
                <h3 className="text-2xl font-bold mb-6">Send us a Message</h3>
                <ContactForm />
              </div>
            </div>

            {/* Contact Info & Newsletter */}
            <div className="space-y-8">
              <div className="bg-white/10 backdrop-blur rounded-2xl p-8">
                <h3 className="text-2xl font-bold mb-6">Contact Information</h3>
                <div className="space-y-4">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-emerald-600 rounded-full flex items-center justify-center">
                      📧
                    </div>
                    <div>
                      <p className="font-semibold">Email</p>
                      <p className="text-emerald-100">hello@trulyrural.com</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-emerald-600 rounded-full flex items-center justify-center">
                      📞
                    </div>
                    <div>
                      <p className="font-semibold">Phone</p>
                      <p className="text-emerald-100">+1 (555) 123-4567</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-emerald-600 rounded-full flex items-center justify-center">
                      📍
                    </div>
                    <div>
                      <p className="font-semibold">Location</p>
                      <p className="text-emerald-100">New Delhi, India</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white/10 backdrop-blur rounded-2xl p-8">
                <h3 className="text-2xl font-bold mb-4">Stay Updated</h3>
                <p className="text-emerald-100 mb-6">
                  Subscribe to our newsletter for updates on new brands, impact stories, 
                  and exclusive artisan features.
                </p>
                <NewsletterSignup />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8">
            <div className="col-span-2">
              <div className="text-2xl font-bold text-emerald-400 mb-4">
                Truly Rural
              </div>
              <p className="text-gray-300 mb-6 max-w-md">
                Empowering rural communities through ethical sourcing, sustainable practices, 
                and meaningful partnerships that create lasting positive change.
              </p>
              <div className="flex space-x-4">
                <a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors">
                  Facebook
                </a>
                <a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors">
                  Instagram
                </a>
                <a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors">
                  LinkedIn
                </a>
              </div>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Our Brands</h4>
              <ul className="space-y-2">
                <li><a href="/store" className="text-gray-400 hover:text-emerald-400 transition-colors">Heritage Craft Co.</a></li>
                <li><a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors">Agri Connect</a></li>
                <li><a href="#" className="text-gray-400 hover:text-emerald-400 transition-colors">Rural Consulting</a></li>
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
            <p>&copy; 2024 Truly Rural. All rights reserved. | Built with ❤️ for rural empowerment</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<ParentCompany />} />
        <Route path="/store" element={<Store />} />
        <Route path="/admin" element={<AdminDashboard />} />
      </Routes>
    </Router>
  );
}