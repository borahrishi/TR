import React, { useState, useEffect } from 'react';
import { useModule } from '../ModuleSystem';
import { ShoppingCart, Heart, Star, Search, Filter, Grid, List } from 'lucide-react';

const D2CStoreHomepage = () => {
  const { moduleConfig } = useModule();
  const [config, setConfig] = useState({});
  const [products, setProducts] = useState([]);
  const [viewMode, setViewMode] = useState('grid');

  useEffect(() => {
    loadConfiguration();
    loadProducts();
  }, [moduleConfig]);

  const loadConfiguration = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/d2c/config`);
      if (response.ok) {
        const data = await response.json();
        setConfig(data);
      }
    } catch (error) {
      console.error('Failed to load D2C store configuration:', error);
    }
  };

  const loadProducts = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      const response = await fetch(`${backendUrl}/api/d2c/products`);
      if (response.ok) {
        const data = await response.json();
        setProducts(data.data || []);
      }
    } catch (error) {
      console.error('Failed to load products:', error);
    }
  };

  const branding = config.branding || {};
  const storeName = branding.store_name || 'Heritage Craft Co.';
  const currency = branding.currency || 'USD';
  const features = branding.features || {};

  const mockProducts = [
    {
      id: '1',
      name: 'Handwoven Silk Scarf',
      price: 89.00,
      originalPrice: 120.00,
      category: 'Textiles',
      image: '/images/products/silk-scarf.jpg',
      rating: 4.8,
      reviews: 24,
      badge: 'Bestseller',
      artisan: 'Maya Textiles, Rajasthan'
    },
    {
      id: '2',
      name: 'Ceramic Tea Set',
      price: 156.00,
      category: 'Ceramics',
      image: '/images/products/tea-set.jpg',
      rating: 4.9,
      reviews: 18,
      badge: 'Artisan Choice',
      artisan: 'Kumar Pottery, Gujarat'
    },
    {
      id: '3',
      name: 'Brass Decorative Bowl',
      price: 67.00,
      category: 'Home Decor',
      image: '/images/products/brass-bowl.jpg',
      rating: 4.7,
      reviews: 31,
      badge: 'Limited Edition',
      artisan: 'Sharma Crafts, Punjab'
    }
  ];

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <div className="text-2xl font-bold text-emerald-600">
                {storeName}
              </div>
            </div>
            
            <div className="hidden md:flex items-center space-x-8">
              <a href="/store" className="text-gray-700 hover:text-emerald-600">Home</a>
              <a href="/store/products" className="text-gray-700 hover:text-emerald-600">Products</a>
              <a href="/store/collections" className="text-gray-700 hover:text-emerald-600">Collections</a>
              <a href="/store/artisans" className="text-gray-700 hover:text-emerald-600">Our Artisans</a>
            </div>

            <div className="flex items-center space-x-4">
              <button className="p-2 text-gray-600 hover:text-emerald-600">
                <Search className="h-5 w-5" />
              </button>
              <button className="p-2 text-gray-600 hover:text-emerald-600 relative">
                <Heart className="h-5 w-5" />
                <span className="absolute -top-1 -right-1 bg-emerald-600 text-white text-xs rounded-full h-4 w-4 flex items-center justify-center">
                  2
                </span>
              </button>
              <button className="p-2 text-gray-600 hover:text-emerald-600 relative">
                <ShoppingCart className="h-5 w-5" />
                <span className="absolute -top-1 -right-1 bg-emerald-600 text-white text-xs rounded-full h-4 w-4 flex items-center justify-center">
                  3
                </span>
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative bg-gradient-to-r from-emerald-50 to-emerald-100 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h1 className="text-5xl font-bold text-gray-900 mb-6">
                Authentic Heritage
                <span className="block text-emerald-600">Crafts</span>
              </h1>
              <p className="text-xl text-gray-600 mb-8">
                Discover unique handcrafted treasures from skilled artisans worldwide. 
                Each piece tells a story of tradition, craftsmanship, and cultural heritage.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <button className="bg-emerald-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-emerald-700 transition-colors">
                  Shop Collection
                </button>
                <button className="border-2 border-emerald-600 text-emerald-600 px-8 py-4 rounded-lg font-semibold hover:bg-emerald-50 transition-colors">
                  Meet Our Artisans
                </button>
              </div>
            </div>
            <div className="relative">
              <img 
                src="/images/hero-artisan-craft.jpg" 
                alt="Artisan crafting" 
                className="rounded-2xl shadow-2xl"
              />
              <div className="absolute -bottom-6 -left-6 bg-white p-6 rounded-lg shadow-lg">
                <div className="flex items-center space-x-3">
                  <div className="text-2xl">🎨</div>
                  <div>
                    <div className="font-semibold">500+ Artisans</div>
                    <div className="text-gray-600 text-sm">Across 15 countries</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="bg-emerald-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🚚</span>
              </div>
              <h3 className="text-lg font-semibold mb-2">Free Worldwide Shipping</h3>
              <p className="text-gray-600">Free shipping on orders over $100. Fast and secure delivery worldwide.</p>
            </div>
            
            <div className="text-center">
              <div className="bg-emerald-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">💝</span>
              </div>
              <h3 className="text-lg font-semibold mb-2">Ethically Sourced</h3>
              <p className="text-gray-600">Every purchase directly supports artisan communities and fair trade practices.</p>
            </div>
            
            <div className="text-center">
              <div className="bg-emerald-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🔒</span>
              </div>
              <h3 className="text-lg font-semibold mb-2">Secure Payment</h3>
              <p className="text-gray-600">SSL encrypted checkout with multiple payment options for your security.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center mb-12">
            <div>
              <h2 className="text-4xl font-bold text-gray-900 mb-4">Featured Collection</h2>
              <p className="text-xl text-gray-600">Handpicked treasures from our artisan partners</p>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex border border-gray-300 rounded-lg">
                <button 
                  onClick={() => setViewMode('grid')}
                  className={`p-2 ${viewMode === 'grid' ? 'bg-emerald-600 text-white' : 'text-gray-600'}`}
                >
                  <Grid className="h-4 w-4" />
                </button>
                <button 
                  onClick={() => setViewMode('list')}
                  className={`p-2 ${viewMode === 'list' ? 'bg-emerald-600 text-white' : 'text-gray-600'}`}
                >
                  <List className="h-4 w-4" />
                </button>
              </div>
              <button className="flex items-center space-x-2 border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-50">
                <Filter className="h-4 w-4" />
                <span>Filter</span>
              </button>
            </div>
          </div>

          <div className={`grid gap-8 ${viewMode === 'grid' ? 'md:grid-cols-2 lg:grid-cols-3' : 'grid-cols-1'}`}>
            {mockProducts.map((product) => (
              <div key={product.id} className="bg-white rounded-2xl shadow-sm hover:shadow-lg transition-shadow overflow-hidden group">
                <div className="relative">
                  <img 
                    src={product.image} 
                    alt={product.name}
                    className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
                    onError={(e) => {
                      e.target.src = `https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&h=300&fit=crop`;
                    }}
                  />
                  <div className="absolute top-4 left-4">
                    <span className="bg-emerald-600 text-white px-3 py-1 rounded-full text-sm font-medium">
                      {product.badge}
                    </span>
                  </div>
                  <button className="absolute top-4 right-4 p-2 bg-white rounded-full shadow-lg hover:bg-gray-50">
                    <Heart className="h-4 w-4" />
                  </button>
                </div>
                
                <div className="p-6">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-emerald-600 font-medium">{product.category}</span>
                    <div className="flex items-center space-x-1">
                      <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                      <span className="text-sm text-gray-600">{product.rating} ({product.reviews})</span>
                    </div>
                  </div>
                  
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{product.name}</h3>
                  <p className="text-sm text-gray-600 mb-4">{product.artisan}</p>
                  
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="text-xl font-bold text-gray-900">
                        ${product.price.toFixed(2)}
                      </span>
                      {product.originalPrice && (
                        <span className="text-sm text-gray-500 line-through">
                          ${product.originalPrice.toFixed(2)}
                        </span>
                      )}
                    </div>
                    <button className="bg-emerald-600 text-white px-4 py-2 rounded-lg hover:bg-emerald-700 transition-colors">
                      Add to Cart
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="text-center mt-12">
            <button className="bg-emerald-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-emerald-700 transition-colors">
              View All Products
            </button>
          </div>
        </div>
      </section>

      {/* Newsletter Section */}
      <section className="py-20 bg-emerald-600">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-4xl font-bold text-white mb-4">
            Stay Connected
          </h2>
          <p className="text-xl text-emerald-100 mb-8">
            Subscribe to get updates on new arrivals, artisan stories, and exclusive offers.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 max-w-md mx-auto">
            <input 
              type="email"
              placeholder="Enter your email"
              className="flex-1 px-6 py-4 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-300"
            />
            <button className="bg-white text-emerald-600 px-8 py-4 rounded-lg font-semibold hover:bg-gray-50 transition-colors">
              Subscribe
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8">
            <div className="col-span-2">
              <div className="text-2xl font-bold text-emerald-400 mb-4">
                {storeName}
              </div>
              <p className="text-gray-300 mb-6 max-w-md">
                Authentic heritage crafts, ethically sourced from skilled artisans worldwide. 
                Each purchase supports traditional craftsmanship and rural communities.
              </p>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Shop</h4>
              <ul className="space-y-2">
                <li><a href="/store/textiles" className="text-gray-400 hover:text-emerald-400 transition-colors">Textiles</a></li>
                <li><a href="/store/ceramics" className="text-gray-400 hover:text-emerald-400 transition-colors">Ceramics</a></li>
                <li><a href="/store/jewelry" className="text-gray-400 hover:text-emerald-400 transition-colors">Jewelry</a></li>
                <li><a href="/store/home-decor" className="text-gray-400 hover:text-emerald-400 transition-colors">Home Decor</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Support</h4>
              <ul className="space-y-2">
                <li><a href="/store/shipping" className="text-gray-400 hover:text-emerald-400 transition-colors">Shipping Info</a></li>
                <li><a href="/store/returns" className="text-gray-400 hover:text-emerald-400 transition-colors">Returns</a></li>
                <li><a href="/store/care" className="text-gray-400 hover:text-emerald-400 transition-colors">Care Guide</a></li>
                <li><a href="/store/contact" className="text-gray-400 hover:text-emerald-400 transition-colors">Contact Us</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-12 pt-8 text-center text-gray-400">
            <p>&copy; 2024 {storeName}. All rights reserved. | Empowering artisans worldwide</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default D2CStoreHomepage;