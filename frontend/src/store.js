import React, { useState, useEffect, useMemo } from 'react';
import './App.css';
import { 
  ChevronRight, Heart, ShoppingCart, Star, Filter, Search, Plus, Minus, 
  CreditCard, User, Package, Truck, ArrowLeft, X, Check, Eye, Share2,
  Gift, Zap, Award, Clock, Users, MessageCircle, Camera, Play,
  ShieldCheck, Sparkles, Target, TrendingUp, Volume2, VolumeX
} from 'lucide-react';
import { AuthProvider, useAuth, LoginModal, UserAccountDropdown } from './components/AuthSystem';
import { UserProfile } from './components/UserProfile';

const StoreContent = () => {
  // State Management
  const [cart, setCart] = useState([]);
  const [wishlist, setWishlist] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [sortBy, setSortBy] = useState('featured');
  const [priceRange, setPriceRange] = useState([0, 1000]);
  const [showFilters, setShowFilters] = useState(false);
  const [showCart, setShowCart] = useState(false);
  const [showCheckout, setShowCheckout] = useState(false);
  const [showWishlist, setShowWishlist] = useState(false);
  const [showQuickView, setShowQuickView] = useState(null);
  const [showSpinWheel, setShowSpinWheel] = useState(false);
  const [recentlyViewed, setRecentlyViewed] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [orderComplete, setOrderComplete] = useState(false);
  const [videoMuted, setVideoMuted] = useState(true);
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showUserProfile, setShowUserProfile] = useState(false);

  // Auth context
  const { user, isAuthenticated, logout, updateUser } = useAuth();

  // Use default user data if not authenticated
  const currentUser = user || { points: 0, tier: 'Bronze', email: '', name: 'Guest' };

  // Check for payment status on component mount
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const paymentStatus = urlParams.get('payment');
    const sessionId = urlParams.get('session_id');
    
    if (paymentStatus === 'success' && sessionId) {
      setShowCheckout(true);
      pollPaymentStatus(sessionId);
    } else if (paymentStatus === 'cancelled') {
      addNotification('Payment was cancelled. Your cart is still saved.');
      // Clean up URL
      window.history.replaceState({}, document.title, window.location.pathname);
    }
  }, []);

  // Sample Data - Premium Products
  const categories = [
    { id: 'all', name: 'All Treasures', icon: '✨' },
    { id: 'jewelry', name: 'Heritage Jewelry', icon: '💎' },
    { id: 'textiles', name: 'Luxury Textiles', icon: '🧵' },
    { id: 'handicrafts', name: 'Artisan Craft', icon: '🏺' },
    { id: 'home', name: 'Living Spaces', icon: '🏠' },
    { id: 'limited', name: 'Limited Edition', icon: '⭐' }
  ];

  const products = [
    {
      id: 1,
      name: "Royal Heritage Ring Collection",
      category: "jewelry",
      price: 899,
      originalPrice: 1299,
      image: "https://images.unsplash.com/photo-1721103418981-0ee59b80592e",
      gallery: [
        "https://images.unsplash.com/photo-1721103418981-0ee59b80592e",
        "https://images.unsplash.com/photo-1721103428207-597c5ceff1cd"
      ],
      rating: 4.9,
      reviews: 347,
      description: "Exquisite handcrafted rings inspired by royal heritage. Each piece tells a story of generations of master craftspeople.",
      artisan: "Meera Goldsmith Guild, Jaipur",
      artisanStory: "Five generations of goldsmithing expertise, preserving ancient techniques while creating modern masterpieces.",
      features: ["22k Gold Plated", "Ethically Sourced Gems", "Lifetime Warranty", "Gift Box Included"],
      inStock: 12,
      totalStock: 15,
      sustainable: true,
      isLimited: true,
      craftTime: "14 days",
      impact: "Supports 3 artisan families",
      trending: true,
      newArrival: true
    },
    {
      id: 2,
      name: "Vintage Kazak Masterpiece Rug",
      category: "textiles",
      price: 1599,
      originalPrice: 2199,
      image: "https://images.unsplash.com/photo-1606885118474-c8baf907e998",
      gallery: [
        "https://images.unsplash.com/photo-1606885118474-c8baf907e998",
        "https://images.unsplash.com/photo-1444362408440-274ecb6fc730"
      ],
      rating: 4.8,
      reviews: 128,
      description: "Authentic Kazak rug woven using traditional methods passed down through centuries. A true masterpiece for discerning collectors.",
      artisan: "Kazak Weaving Cooperative, Armenia",
      artisanStory: "Traditional weaving techniques preserved by master weavers, each rug takes 6 months to complete.",
      features: ["100% Natural Wool", "Vegetable Dyes", "Hand-knotted", "Certificate of Authenticity"],
      inStock: 3,
      totalStock: 5,
      sustainable: true,
      isLimited: true,
      craftTime: "180 days",
      impact: "Supports 8 weaving families",
      bestseller: true
    },
    {
      id: 3,
      name: "Artisan Diamond Statement Ring",
      category: "jewelry",
      price: 2499,
      originalPrice: 3299,
      image: "https://images.unsplash.com/photo-1721103428207-597c5ceff1cd",
      gallery: [
        "https://images.unsplash.com/photo-1721103428207-597c5ceff1cd",
        "https://images.unsplash.com/photo-1612869191109-2e5ca5a1d1c1"
      ],
      rating: 4.9,
      reviews: 89,
      description: "Stunning diamond ring showcasing unparalleled craftsmanship. Each diamond is ethically sourced and hand-set by master jewelers.",
      artisan: "Elite Diamond Craft, Mumbai",
      artisanStory: "Award-winning jewelers specializing in contemporary designs with traditional Indian craftsmanship.",
      features: ["Conflict-free Diamonds", "18k Gold", "Custom Sizing", "Insurance Included"],
      inStock: 7,
      totalStock: 10,
      sustainable: true,
      isLimited: false,
      craftTime: "21 days",
      impact: "Supports ethical mining communities",
      premium: true
    },
    {
      id: 4,
      name: "Heritage Textile Tapestry",
      category: "textiles",
      price: 449,
      originalPrice: 599,
      image: "https://images.unsplash.com/photo-1578509566163-068acd11b8e7",
      gallery: [
        "https://images.unsplash.com/photo-1578509566163-068acd11b8e7",
        "https://images.pexels.com/photos/6764917/pexels-photo-6764917.jpeg"
      ],
      rating: 4.7,
      reviews: 234,
      description: "Multi-colored traditional tapestry featuring intricate patterns representing cultural heritage and artistic excellence.",
      artisan: "Textile Heritage Guild, Gujarat",
      artisanStory: "Preserving 500-year-old textile traditions through contemporary interpretations.",
      features: ["Natural Fibers", "Traditional Dyes", "Wall Hanging Ready", "Care Instructions"],
      inStock: 18,
      totalStock: 25,
      sustainable: true,
      isLimited: false,
      craftTime: "30 days",
      impact: "Empowers 12 women artisans",
      trending: true
    },
    {
      id: 5,
      name: "Master Craftsman Wood Sculpture",
      category: "handicrafts",
      price: 789,
      originalPrice: 999,
      image: "https://images.pexels.com/photos/33425813/pexels-photo-33425813.jpeg",
      gallery: [
        "https://images.pexels.com/photos/33425813/pexels-photo-33425813.jpeg",
        "https://images.pexels.com/photos/33403007/pexels-photo-33403007.jpeg"
      ],
      rating: 4.8,
      reviews: 156,
      description: "Intricate wood sculpture showcasing the pinnacle of traditional craftsmanship. Each piece is unique and tells a story.",
      artisan: "Master Wood Carvers, Kerala",
      artisanStory: "Third-generation wood carvers preserving ancient sculpting techniques with modern artistic vision.",
      features: ["Teak Wood", "Hand Carved", "Natural Finish", "Stand Included"],
      inStock: 5,
      totalStock: 8,
      sustainable: true,
      isLimited: true,
      craftTime: "45 days",
      impact: "Preserves traditional crafts",
      newArrival: true
    },
    {
      id: 6,
      name: "Luxury Home Textile Collection",
      category: "home",
      price: 299,
      originalPrice: 399,
      image: "https://images.pexels.com/photos/6764917/pexels-photo-6764917.jpeg",
      gallery: [
        "https://images.pexels.com/photos/6764917/pexels-photo-6764917.jpeg",
        "https://images.unsplash.com/photo-1444362408440-274ecb6fc730"
      ],
      rating: 4.6,
      reviews: 412,
      description: "Premium home textile collection featuring luxurious fabrics and traditional patterns for modern living spaces.",
      artisan: "Home Luxury Weavers, Rajasthan",
      artisanStory: "Creating luxury home textiles that blend traditional craftsmanship with contemporary design needs.",
      features: ["Premium Cotton", "Colorfast Dyes", "Machine Washable", "Set of 4"],
      inStock: 32,
      totalStock: 40,
      sustainable: true,
      isLimited: false,
      craftTime: "7 days",
      impact: "Supports sustainable agriculture",
      bestseller: true
    }
  ];

  // Gamification Data
  const loyaltyTiers = {
    Bronze: { minPoints: 0, discount: 5, color: '#CD7F32' },
    Silver: { minPoints: 1000, discount: 10, color: '#C0C0C0' },
    Gold: { minPoints: 2500, discount: 15, color: '#FFD700' },
    Platinum: { minPoints: 5000, discount: 20, color: '#E5E4E2' }
  };

  const achievements = [
    { id: 1, name: 'First Purchase', icon: '🎉', unlocked: true },
    { id: 2, name: 'Artisan Supporter', icon: '🤝', unlocked: true },
    { id: 3, name: 'Sustainability Champion', icon: '🌱', unlocked: false },
    { id: 4, name: 'Heritage Collector', icon: '🏆', unlocked: false }
  ];

  // Computed Values
  const filteredProducts = useMemo(() => {
    return products.filter(product => {
      const matchesCategory = selectedCategory === 'all' || product.category === selectedCategory;
      const matchesSearch = product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           product.description.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesPrice = product.price >= priceRange[0] && product.price <= priceRange[1];
      return matchesCategory && matchesSearch && matchesPrice;
    }).sort((a, b) => {
      switch(sortBy) {
        case 'price-low': return a.price - b.price;
        case 'price-high': return b.price - a.price;
        case 'rating': return b.rating - a.rating;
        case 'newest': return b.id - a.id;
        default: return 0;
      }
    });
  }, [selectedCategory, searchTerm, priceRange, sortBy]);

  // Functions
  const addToCart = (product, quantity = 1) => {
    setCart(prevCart => {
      const existingItem = prevCart.find(item => item.id === product.id);
      if (existingItem) {
        return prevCart.map(item =>
          item.id === product.id ? { ...item, quantity: item.quantity + quantity } : item
        );
      }
      return [...prevCart, { ...product, quantity }];
    });
    
    // Add points for purchase if authenticated
    if (isAuthenticated && updateUser) {
      const pointsToAdd = Math.floor(product.price * 0.1);
      updateUser({ points: currentUser.points + pointsToAdd });
    }
    
    // Show notification
    addNotification(`Added ${product.name} to cart! ${isAuthenticated ? `+${Math.floor(product.price * 0.1)} points` : ''}`);
  };

  const addToWishlist = (product) => {
    setWishlist(prev => {
      if (prev.find(item => item.id === product.id)) {
        return prev.filter(item => item.id !== product.id);
      }
      return [...prev, product];
    });
  };

  const addToRecentlyViewed = (product) => {
    setRecentlyViewed(prev => {
      const filtered = prev.filter(item => item.id !== product.id);
      return [product, ...filtered].slice(0, 6);
    });
  };

  const addNotification = (message) => {
    const notification = { id: Date.now(), message };
    setNotifications(prev => [...prev, notification]);
    setTimeout(() => {
      setNotifications(prev => prev.filter(n => n.id !== notification.id));
    }, 3000);
  };

  const getTotalPrice = () => {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
  };

  const getTotalItems = () => {
    return cart.reduce((total, item) => total + item.quantity, 0);
  };

  const getDiscountAmount = () => {
    const tier = Object.entries(loyaltyTiers).reverse().find(([_, tierData]) => 
      currentUser.points >= tierData.minPoints
    );
    return tier ? (getTotalPrice() * tier[1].discount) / 100 : 0;
  };

  const handleQuickView = (product) => {
    setShowQuickView(product);
    addToRecentlyViewed(product);
  };

  const handleCheckout = () => {
    setShowCart(false);
    setShowCheckout(true);
    
    // Check for payment success/failure on page load
    const urlParams = new URLSearchParams(window.location.search);
    const paymentStatus = urlParams.get('payment');
    const sessionId = urlParams.get('session_id');
    
    if (paymentStatus === 'success' && sessionId) {
      // Handle successful payment
      pollPaymentStatus(sessionId);
    } else if (paymentStatus === 'cancelled') {
      // Handle cancelled payment
      addNotification('Payment was cancelled. Your cart is still saved.');
    }
  };

  // Function to get URL parameters
  const getUrlParameter = (name) => {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get(name);
  };

  // Function to poll payment status
  const pollPaymentStatus = async (sessionId, attempts = 0) => {
    const maxAttempts = 5;
    const pollInterval = 2000; // 2 seconds

    if (attempts >= maxAttempts) {
      addNotification('Payment status check timed out. Please contact support if needed.');
      return;
    }

    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/payments/v1/checkout/status/${sessionId}`);
      
      if (!response.ok) {
        throw new Error('Failed to check payment status');
      }

      const data = await response.json();
      
      if (data.payment_status === 'paid') {
        // Payment successful
        setOrderComplete(true);
        const totalPoints = Math.floor(getTotalPrice() * 0.1);
        if (isAuthenticated && updateUser) {
          updateUser({ points: currentUser.points + totalPoints });
        }
        setCart([]);
        addNotification('🎉 Payment successful! Thank you for your purchase!');
        
        // Clean up URL
        window.history.replaceState({}, document.title, window.location.pathname);
        return;
      } else if (data.status === 'expired') {
        addNotification('Payment session expired. Please try again.');
        return;
      }

      // If payment is still pending, continue polling
      addNotification('Payment is being processed...');
      setTimeout(() => pollPaymentStatus(sessionId, attempts + 1), pollInterval);
    } catch (error) {
      console.error('Error checking payment status:', error);
      addNotification('Error checking payment status. Please contact support.');
    }
  };

  const initiatePayment = async (packageId = 'premium') => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const originUrl = window.location.origin;
      
      const requestBody = {
        package_id: packageId,
        origin_url: originUrl,
        user_id: isAuthenticated ? currentUser.id : null,
        customer_email: isAuthenticated ? currentUser.email : null,
        metadata: {
          source: 'heritage_craft_store',
          cart_items: cart.length,
          cart_total: getTotalPrice()
        }
      };

      const response = await fetch(`${backendUrl}/api/payments/v1/checkout/session`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create checkout session');
      }

      const data = await response.json();
      
      // Redirect to Stripe Checkout
      if (data.url) {
        window.location.href = data.url;
      } else {
        throw new Error('No checkout URL received');
      }
    } catch (error) {
      console.error('Payment error:', error);
      addNotification(`Payment error: ${error.message}`);
    }
  };

  const completeOrder = () => {
    // Start payment process instead of immediately completing
    initiatePayment('premium'); // Using premium package as default
  };

  return (
    <div className="store-container">
      {/* Notifications */}
      <div className="fixed top-4 right-4 z-50 space-y-2">
        {notifications.map(notification => (
          <div key={notification.id} className="bg-emerald-600 text-white px-4 py-2 rounded-lg shadow-lg animate-slide-in">
            {notification.message}
          </div>
        ))}
      </div>

      {/* Header */}
      <header className="store-header sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-6">
              <a href="/" className="flex items-center space-x-2 text-emerald-600 hover:text-emerald-700">
                <ArrowLeft className="h-5 w-5" />
                <span className="hidden sm:block">Truly Rural</span>
              </a>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-emerald-600 to-emerald-800 bg-clip-text text-transparent">
                  Heritage Craft Co.
                </h1>
                <p className="text-sm text-gray-600">Authentic • Ethical • Extraordinary</p>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              {/* User Points */}
              {isAuthenticated && (
                <div className="hidden md:block bg-gradient-to-r from-yellow-400 to-yellow-600 text-white px-3 py-1 rounded-full text-sm font-semibold">
                  {currentUser.tier} • {currentUser.points} pts
                </div>
              )}

              {/* Authentication */}
              {isAuthenticated ? (
                <UserAccountDropdown 
                  user={currentUser}
                  onLogout={logout}
                  onProfile={() => setShowUserProfile(true)}
                />
              ) : (
                <button 
                  onClick={() => setShowLoginModal(true)}
                  className="flex items-center space-x-2 text-gray-600 hover:text-emerald-600 transition-colors"
                >
                  <User className="h-6 w-6" />
                  <span className="hidden sm:block">Sign In</span>
                </button>
              )}

              {/* Wishlist */}
              <button 
                onClick={() => setShowWishlist(true)}
                className="relative p-2 text-gray-600 hover:text-emerald-600 transition-colors"
              >
                <Heart className="h-6 w-6" />
                {wishlist.length > 0 && (
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                    {wishlist.length}
                  </span>
                )}
              </button>

              {/* Cart */}
              <button 
                onClick={() => setShowCart(true)}
                className="relative bg-emerald-600 text-white p-3 rounded-full hover:bg-emerald-700 transition-colors"
              >
                <ShoppingCart className="h-6 w-6" />
                {getTotalItems() > 0 && (
                  <span className="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full h-6 w-6 flex items-center justify-center">
                    {getTotalItems()}
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section with Video Background */}
      <section className="relative h-96 overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-emerald-900/90 to-emerald-700/80 z-10"></div>
        <div className="absolute inset-0 bg-black/20 z-20"></div>
        
        <div className="relative z-30 h-full flex items-center justify-center text-center text-white">
          <div className="max-w-4xl mx-auto px-4">
            <h2 className="text-5xl font-bold mb-4">
              Where <span className="text-yellow-400">Heritage</span> Meets Luxury
            </h2>
            <p className="text-xl mb-8 opacity-90">
              Discover exclusive handcrafted treasures from master artisans worldwide. 
              Every purchase preserves centuries-old traditions.
            </p>
            
            <div className="flex flex-wrap justify-center gap-6 text-sm">
              <div className="flex items-center space-x-2 bg-white/20 backdrop-blur px-4 py-2 rounded-full">
                <ShieldCheck className="h-5 w-5 text-green-400" />
                <span>Authenticity Guaranteed</span>
              </div>
              <div className="flex items-center space-x-2 bg-white/20 backdrop-blur px-4 py-2 rounded-full">
                <Truck className="h-5 w-5 text-blue-400" />
                <span>Free Global Shipping</span>
              </div>
              <div className="flex items-center space-x-2 bg-white/20 backdrop-blur px-4 py-2 rounded-full">
                <Award className="h-5 w-5 text-yellow-400" />
                <span>Master Artisan Crafted</span>
              </div>
            </div>
          </div>
        </div>
        
        {/* Background Image */}
        <img 
          src="https://images.unsplash.com/photo-1721103418981-0ee59b80592e" 
          alt="Luxury crafts" 
          className="absolute inset-0 w-full h-full object-cover"
        />
      </section>

      {/* Filters & Search Bar */}
      <section className="bg-white border-b sticky top-[88px] z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex flex-col lg:flex-row gap-4 items-center justify-between">
            {/* Categories */}
            <div className="flex flex-wrap gap-2">
              {categories.map(category => (
                <button
                  key={category.id}
                  onClick={() => setSelectedCategory(category.id)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-full font-medium transition-all ${
                    selectedCategory === category.id
                      ? 'bg-emerald-600 text-white shadow-lg'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  <span>{category.icon}</span>
                  <span className="hidden sm:block">{category.name}</span>
                </button>
              ))}
            </div>

            <div className="flex items-center space-x-4">
              {/* Search */}
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search treasures..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 w-64"
                />
              </div>

              {/* Sort */}
              <select 
                value={sortBy} 
                onChange={(e) => setSortBy(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              >
                <option value="featured">Featured</option>
                <option value="newest">Newest</option>
                <option value="price-low">Price: Low to High</option>
                <option value="price-high">Price: High to Low</option>
                <option value="rating">Highest Rated</option>
              </select>

              {/* Filters Toggle */}
              <button 
                onClick={() => setShowFilters(!showFilters)}
                className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
              >
                <Filter className="h-5 w-5" />
                <span>Filters</span>
              </button>
            </div>
          </div>

          {/* Advanced Filters */}
          {showFilters && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <div className="grid md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Price Range</label>
                  <div className="flex items-center space-x-2">
                    <input 
                      type="range" 
                      min="0" 
                      max="3000" 
                      value={priceRange[1]} 
                      onChange={(e) => setPriceRange([0, parseInt(e.target.value)])}
                      className="flex-1"
                    />
                    <span className="text-sm text-gray-600">${priceRange[1]}</span>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Special Collections</label>
                  <div className="space-y-1">
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span className="text-sm">Limited Edition</span>
                    </label>
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span className="text-sm">Bestsellers</span>
                    </label>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Artisan Region</label>
                  <select className="w-full px-3 py-2 border border-gray-300 rounded-lg">
                    <option>All Regions</option>
                    <option>Rajasthan</option>
                    <option>Gujarat</option>
                    <option>Kerala</option>
                  </select>
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Products Grid */}
      <section className="py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {filteredProducts.map(product => (
              <div key={product.id} className="product-card group relative">
                {/* Product Badges */}
                <div className="absolute top-4 left-4 z-10 space-y-2">
                  {product.isLimited && (
                    <span className="bg-gradient-to-r from-purple-600 to-purple-800 text-white px-2 py-1 rounded-full text-xs font-medium">
                      Limited Edition
                    </span>
                  )}
                  {product.newArrival && (
                    <span className="bg-emerald-600 text-white px-2 py-1 rounded-full text-xs font-medium">
                      New Arrival
                    </span>
                  )}
                  {product.bestseller && (
                    <span className="bg-yellow-500 text-white px-2 py-1 rounded-full text-xs font-medium">
                      Bestseller
                    </span>
                  )}
                </div>

                {/* Product Actions */}
                <div className="absolute top-4 right-4 z-10 space-y-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button 
                    onClick={() => addToWishlist(product)}
                    className={`p-2 rounded-full backdrop-blur-sm transition-colors ${
                      wishlist.find(item => item.id === product.id) 
                        ? 'bg-red-500 text-white' 
                        : 'bg-white/90 text-gray-700 hover:bg-red-500 hover:text-white'
                    }`}
                  >
                    <Heart className="h-4 w-4" />
                  </button>
                  <button 
                    onClick={() => handleQuickView(product)}
                    className="p-2 bg-white/90 text-gray-700 rounded-full backdrop-blur-sm hover:bg-emerald-500 hover:text-white transition-colors"
                  >
                    <Eye className="h-4 w-4" />
                  </button>
                  <button className="p-2 bg-white/90 text-gray-700 rounded-full backdrop-blur-sm hover:bg-blue-500 hover:text-white transition-colors">
                    <Share2 className="h-4 w-4" />
                  </button>
                </div>

                <div className="relative overflow-hidden rounded-t-2xl">
                  <img 
                    src={product.image}
                    alt={product.name}
                    className="w-full h-80 object-cover transition-transform duration-500 group-hover:scale-110"
                  />
                  
                  {/* Stock Indicator */}
                  {product.inStock <= 5 && (
                    <div className="absolute bottom-4 left-4 bg-red-500/90 text-white px-2 py-1 rounded-full text-xs font-medium">
                      Only {product.inStock} left!
                    </div>
                  )}

                  {/* Rating Badge */}
                  <div className="absolute bottom-4 right-4 bg-white/95 backdrop-blur px-2 py-1 rounded-full">
                    <div className="flex items-center space-x-1">
                      <Star className="h-4 w-4 text-yellow-400 fill-current" />
                      <span className="text-sm font-medium">{product.rating}</span>
                      <span className="text-xs text-gray-500">({product.reviews})</span>
                    </div>
                  </div>
                </div>

                <div className="p-6">
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="text-xl font-bold text-gray-900 group-hover:text-emerald-600 transition-colors">
                      {product.name}
                    </h3>
                    {product.trending && <TrendingUp className="h-5 w-5 text-emerald-500" />}
                  </div>
                  
                  <p className="text-sm text-emerald-600 mb-2 font-medium">By {product.artisan}</p>
                  <p className="text-gray-600 mb-4 line-clamp-2">{product.description}</p>
                  
                  {/* Features */}
                  <div className="mb-4">
                    <div className="flex flex-wrap gap-1">
                      {product.features.slice(0, 2).map((feature, index) => (
                        <span key={index} className="text-xs bg-emerald-50 text-emerald-700 px-2 py-1 rounded">
                          {feature}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Impact Info */}
                  <div className="mb-4 p-2 bg-blue-50 rounded-lg">
                    <p className="text-xs text-blue-700 font-medium">🌍 {product.impact}</p>
                  </div>
                  
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-2">
                      <span className="text-2xl font-bold text-emerald-600">${product.price}</span>
                      {product.originalPrice && (
                        <span className="text-gray-400 line-through">${product.originalPrice}</span>
                      )}
                      {product.originalPrice && (
                        <span className="text-sm bg-red-100 text-red-600 px-2 py-1 rounded">
                          {Math.round((1 - product.price/product.originalPrice) * 100)}% OFF
                        </span>
                      )}
                    </div>
                  </div>

                  <button 
                    onClick={() => addToCart(product)}
                    className="w-full bg-gradient-to-r from-emerald-600 to-emerald-700 text-white py-3 rounded-lg font-semibold hover:from-emerald-700 hover:to-emerald-800 transition-all duration-300 flex items-center justify-center space-x-2 group"
                  >
                    <ShoppingCart className="h-5 w-5 group-hover:scale-110 transition-transform" />
                    <span>Add to Cart</span>
                    <span className="text-sm opacity-75">+{Math.floor(product.price * 0.1)} pts</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Recently Viewed */}
      {recentlyViewed.length > 0 && (
        <section className="py-12 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <h3 className="text-2xl font-bold mb-6">Recently Viewed</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
              {recentlyViewed.map(product => (
                <div key={product.id} className="bg-white rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow cursor-pointer">
                  <img src={product.image} alt={product.name} className="w-full h-24 object-cover rounded mb-2" />
                  <h4 className="text-sm font-medium truncate">{product.name}</h4>
                  <p className="text-emerald-600 font-bold">${product.price}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Quick View Modal */}
      {showQuickView && (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-2xl font-bold">Quick View</h3>
                <button onClick={() => setShowQuickView(null)}>
                  <X className="h-6 w-6" />
                </button>
              </div>

              <div className="grid md:grid-cols-2 gap-8">
                <div>
                  <img 
                    src={showQuickView.image} 
                    alt={showQuickView.name}
                    className="w-full h-96 object-cover rounded-lg"
                  />
                  {showQuickView.gallery && (
                    <div className="flex gap-2 mt-4">
                      {showQuickView.gallery.map((img, index) => (
                        <img key={index} src={img} alt="" className="w-16 h-16 object-cover rounded cursor-pointer border-2 border-transparent hover:border-emerald-500" />
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <h4 className="text-2xl font-bold mb-2">{showQuickView.name}</h4>
                  <p className="text-emerald-600 font-medium mb-4">By {showQuickView.artisan}</p>
                  
                  <div className="flex items-center space-x-2 mb-4">
                    <div className="flex items-center">
                      {[...Array(5)].map((_, i) => (
                        <Star key={i} className={`h-4 w-4 ${i < Math.floor(showQuickView.rating) ? 'text-yellow-400 fill-current' : 'text-gray-300'}`} />
                      ))}
                    </div>
                    <span className="text-sm text-gray-600">({showQuickView.reviews} reviews)</span>
                  </div>

                  <p className="text-gray-600 mb-6">{showQuickView.description}</p>

                  <div className="mb-6">
                    <h5 className="font-semibold mb-2">Features:</h5>
                    <ul className="space-y-1">
                      {showQuickView.features.map((feature, index) => (
                        <li key={index} className="text-sm text-gray-600 flex items-center">
                          <Check className="h-4 w-4 text-emerald-500 mr-2" />
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="mb-6 p-4 bg-blue-50 rounded-lg">
                    <h5 className="font-semibold text-blue-800 mb-2">Artisan Story</h5>
                    <p className="text-sm text-blue-700">{showQuickView.artisanStory}</p>
                  </div>

                  <div className="flex items-center space-x-4 mb-6">
                    <span className="text-3xl font-bold text-emerald-600">${showQuickView.price}</span>
                    {showQuickView.originalPrice && (
                      <span className="text-gray-400 line-through text-xl">${showQuickView.originalPrice}</span>
                    )}
                  </div>

                  <button 
                    onClick={() => {
                      addToCart(showQuickView);
                      setShowQuickView(null);
                    }}
                    className="w-full bg-emerald-600 text-white py-3 rounded-lg font-semibold hover:bg-emerald-700 transition-colors"
                  >
                    Add to Cart
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Shopping Cart Modal */}
      {showCart && (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b">
              <div className="flex justify-between items-center">
                <h3 className="text-xl font-bold">Shopping Cart</h3>
                <button onClick={() => setShowCart(false)}>
                  <X className="h-6 w-6" />
                </button>
              </div>
              {cart.length > 0 && (
                <div className="mt-2 text-sm text-gray-600">
                  {getTotalItems()} items • ${getTotalPrice().toFixed(2)}
                </div>
              )}
            </div>

            <div className="p-6">
              {cart.length === 0 ? (
                <div className="text-center py-8">
                  <ShoppingCart className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                  <p className="text-gray-500 mb-4">Your cart is empty</p>
                  <button 
                    onClick={() => setShowCart(false)}
                    className="text-emerald-600 hover:text-emerald-700 font-medium"
                  >
                    Continue Shopping
                  </button>
                </div>
              ) : (
                <>
                  <div className="space-y-4 mb-6">
                    {cart.map(item => (
                      <div key={item.id} className="flex items-center space-x-4 p-4 border rounded-lg">
                        <img src={item.image} alt={item.name} className="w-16 h-16 object-cover rounded" />
                        <div className="flex-1">
                          <h4 className="font-semibold truncate">{item.name}</h4>
                          <p className="text-emerald-600">${item.price}</p>
                          <p className="text-xs text-gray-500">+{Math.floor(item.price * 0.1)} points</p>
                        </div>
                        <div className="flex items-center space-x-2">
                          <button 
                            onClick={() => setCart(prev => prev.map(cartItem =>
                              cartItem.id === item.id ? { ...cartItem, quantity: Math.max(1, cartItem.quantity - 1) } : cartItem
                            ))}
                            className="p-1 rounded bg-gray-200 hover:bg-gray-300"
                          >
                            <Minus className="h-4 w-4" />
                          </button>
                          <span className="font-medium w-8 text-center">{item.quantity}</span>
                          <button 
                            onClick={() => setCart(prev => prev.map(cartItem =>
                              cartItem.id === item.id ? { ...cartItem, quantity: cartItem.quantity + 1 } : cartItem
                            ))}
                            className="p-1 rounded bg-gray-200 hover:bg-gray-300"
                          >
                            <Plus className="h-4 w-4" />
                          </button>
                        </div>
                        <button 
                          onClick={() => setCart(prev => prev.filter(cartItem => cartItem.id !== item.id))}
                          className="text-red-500 hover:text-red-700"
                        >
                          <X className="h-5 w-5" />
                        </button>
                      </div>
                    ))}
                  </div>

                  {/* Loyalty Discount */}
                  {getDiscountAmount() > 0 && (
                    <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-yellow-800">
                          {currentUser.tier} Member Discount
                        </span>
                        <span className="text-sm font-bold text-yellow-800">
                          -${getDiscountAmount().toFixed(2)}
                        </span>
                      </div>
                    </div>
                  )}

                  <div className="border-t pt-4">
                    <div className="space-y-2 mb-4">
                      <div className="flex justify-between text-sm">
                        <span>Subtotal:</span>
                        <span>${getTotalPrice().toFixed(2)}</span>
                      </div>
                      {getDiscountAmount() > 0 && (
                        <div className="flex justify-between text-sm text-yellow-600">
                          <span>Discount:</span>
                          <span>-${getDiscountAmount().toFixed(2)}</span>
                        </div>
                      )}
                      <div className="flex justify-between text-sm">
                        <span>Shipping:</span>
                        <span className="text-emerald-600">FREE</span>
                      </div>
                      <div className="flex justify-between items-center text-lg font-bold border-t pt-2">
                        <span>Total:</span>
                        <span className="text-emerald-600">${(getTotalPrice() - getDiscountAmount()).toFixed(2)}</span>
                      </div>
                    </div>
                    
                    <button 
                      onClick={handleCheckout}
                      className="w-full bg-gradient-to-r from-emerald-600 to-emerald-700 text-white py-3 rounded-lg font-semibold hover:from-emerald-700 hover:to-emerald-800 transition-all"
                    >
                      Proceed to Checkout
                    </button>
                    
                    <p className="text-xs text-gray-500 text-center mt-2">
                      Earn {Math.floor(getTotalPrice() * 0.1)} loyalty points with this purchase
                    </p>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Checkout Modal */}
      {showCheckout && (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              {orderComplete ? (
                <div className="text-center py-8">
                  <div className="bg-green-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                    <Check className="h-8 w-8 text-green-600" />
                  </div>
                  <h3 className="text-xl font-bold text-green-600 mb-2">Order Complete!</h3>
                  <p className="text-gray-600 mb-4">Thank you for supporting master artisans</p>
                  <div className="bg-yellow-50 p-4 rounded-lg">
                    <p className="text-sm text-yellow-800">
                      +{Math.floor(getTotalPrice() * 0.1)} loyalty points earned!
                    </p>
                  </div>
                </div>
              ) : (
                <>
                  <div className="flex justify-between items-center mb-6">
                    <h3 className="text-xl font-bold">Secure Checkout</h3>
                    <button onClick={() => setShowCheckout(false)}>
                      <X className="h-6 w-6" />
                    </button>
                  </div>

                  <form className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Email Address</label>
                      <input 
                        type="email" 
                        className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" 
                        placeholder="your@email.com"
                      />
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">First Name</label>
                        <input type="text" className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
                        <input type="text" className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                      </div>
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Shipping Address</label>
                      <textarea 
                        className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" 
                        rows="3"
                        placeholder="Street address, City, State, ZIP, Country"
                      ></textarea>
                    </div>

                    <div className="border-t pt-4">
                      <div className="mb-4">
                        <h5 className="font-semibold text-gray-900 mb-3">Choose Payment Package</h5>
                        <div className="space-y-2">
                          <div className="border rounded-lg p-3 bg-gradient-to-r from-emerald-50 to-emerald-100 border-emerald-200">
                            <div className="flex justify-between items-center">
                              <div>
                                <h6 className="font-semibold text-emerald-800">Premium Package</h6>
                                <p className="text-sm text-emerald-600">Curated premium artisan collection</p>
                              </div>
                              <span className="text-xl font-bold text-emerald-700">$99.99</span>
                            </div>
                          </div>
                          <div className="grid grid-cols-2 gap-2 text-xs">
                            <div className="border rounded p-2 text-center cursor-pointer hover:bg-gray-50" onClick={() => initiatePayment('starter')}>
                              <div className="font-semibold">Starter - $29.99</div>
                              <div className="text-gray-600">Basic selection</div>
                            </div>
                            <div className="border rounded p-2 text-center cursor-pointer hover:bg-gray-50" onClick={() => initiatePayment('luxury')}>
                              <div className="font-semibold">Luxury - $299.99</div>
                              <div className="text-gray-600">Exclusive pieces</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="border-t pt-4">
                      <div className="flex justify-between items-center mb-4">
                        <span className="font-semibold">Cart Total:</span>
                        <span className="text-xl font-bold text-emerald-600">
                          ${(getTotalPrice() - getDiscountAmount()).toFixed(2)}
                        </span>
                      </div>
                      
                      <div className="space-y-2 mb-4">
                        <div className="flex items-center space-x-2">
                          <ShieldCheck className="h-5 w-5 text-green-500" />
                          <span className="text-sm text-gray-600">SSL Secured Checkout</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Truck className="h-5 w-5 text-blue-500" />
                          <span className="text-sm text-gray-600">Free worldwide shipping</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Award className="h-5 w-5 text-yellow-500" />
                          <span className="text-sm text-gray-600">30-day money-back guarantee</span>
                        </div>
                      </div>
                      
                      <button 
                        type="button"
                        onClick={completeOrder}
                        className="w-full bg-gradient-to-r from-emerald-600 to-emerald-700 text-white py-4 rounded-lg font-semibold hover:from-emerald-700 hover:to-emerald-800 transition-all flex items-center justify-center space-x-2"
                      >
                        <CreditCard className="h-5 w-5" />
                        <span>Proceed with Premium Package ($99.99)</span>
                      </button>
                      
                      <p className="text-xs text-gray-500 text-center mt-2">
                        You will be redirected to Stripe for secure payment
                      </p>
                    </div>
                  </form>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Wishlist Modal */}
      {showWishlist && (
        <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b">
              <div className="flex justify-between items-center">
                <h3 className="text-xl font-bold">My Wishlist</h3>
                <button onClick={() => setShowWishlist(false)}>
                  <X className="h-6 w-6" />
                </button>
              </div>
            </div>

            <div className="p-6">
              {wishlist.length === 0 ? (
                <div className="text-center py-8">
                  <Heart className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                  <p className="text-gray-500">Your wishlist is empty</p>
                </div>
              ) : (
                <div className="grid md:grid-cols-2 gap-4">
                  {wishlist.map(item => (
                    <div key={item.id} className="border rounded-lg p-4">
                      <img src={item.image} alt={item.name} className="w-full h-32 object-cover rounded mb-3" />
                      <h4 className="font-semibold mb-2">{item.name}</h4>
                      <p className="text-emerald-600 font-bold mb-3">${item.price}</p>
                      <div className="flex space-x-2">
                        <button 
                          onClick={() => {
                            addToCart(item);
                            addToWishlist(item); // Remove from wishlist
                          }}
                          className="flex-1 bg-emerald-600 text-white py-2 rounded font-medium hover:bg-emerald-700"
                        >
                          Add to Cart
                        </button>
                        <button 
                          onClick={() => addToWishlist(item)}
                          className="p-2 border border-gray-300 rounded hover:bg-gray-50"
                        >
                          <X className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
      {/* Login Modal */}
      <LoginModal 
        isOpen={showLoginModal}
        onClose={() => setShowLoginModal(false)}
        onSuccess={() => setShowLoginModal(false)}
      />

      {/* User Profile Modal */}
      <UserProfile 
        isOpen={showUserProfile}
        onClose={() => setShowUserProfile(false)}
      />
    </div>
  );
};

// Main Store component wrapped with AuthProvider
const Store = () => {
  return (
    <AuthProvider>
      <StoreContent />
    </AuthProvider>
  );
};

export default Store;