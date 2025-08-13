import React, { useState, useEffect } from 'react';
import './App.css';
import { ChevronRight, Heart, ShoppingCart, Star, Filter, Search, Plus, Minus, CreditCard, User, Package, Truck, ArrowLeft, X, Check } from 'lucide-react';

const Store = () => {
  const [cart, setCart] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [showCart, setShowCart] = useState(false);
  const [showCheckout, setShowCheckout] = useState(false);
  const [orderComplete, setOrderComplete] = useState(false);

  const categories = [
    { id: 'all', name: 'All Products' },
    { id: 'textiles', name: 'Textiles & Fabrics' },
    { id: 'jewelry', name: 'Traditional Jewelry' },
    { id: 'handicrafts', name: 'Handicrafts' },
    { id: 'fashion', name: 'Fashion Accessories' }
  ];

  const products = [
    {
      id: 1,
      name: "Handwoven Silk Saree",
      category: "textiles",
      price: 299,
      originalPrice: 399,
      image: "https://images.unsplash.com/photo-1593671186131-d58817e7dee0",
      rating: 4.8,
      reviews: 124,
      description: "Exquisite handwoven silk saree crafted by master weavers in rural Bengal. Each piece tells a story of tradition and skill.",
      artisan: "Meera Devi, West Bengal",
      inStock: true,
      sustainable: true
    },
    {
      id: 2,
      name: "Traditional Gold Necklace",
      category: "jewelry",
      price: 599,
      originalPrice: 799,
      image: "https://images.unsplash.com/photo-1616837874254-8d5aaa63e273",
      rating: 4.9,
      reviews: 89,
      description: "Authentic gold-plated necklace inspired by traditional Indian designs. Handcrafted with intricate detailing.",
      artisan: "Rajesh Kumar, Rajasthan",
      inStock: true,
      sustainable: true
    },
    {
      id: 3,
      name: "Artisan Thread Collection",
      category: "handicrafts",
      price: 49,
      originalPrice: 69,
      image: "https://images.unsplash.com/photo-1542044801-30d3e45ae49a",
      rating: 4.7,
      reviews: 156,
      description: "Premium collection of naturally dyed threads perfect for traditional embroidery and crafts.",
      artisan: "Lakshmi Craft Collective, Karnataka",
      inStock: true,
      sustainable: true
    },
    {
      id: 4,
      name: "Traditional Woven Basket",
      category: "handicrafts",
      price: 89,
      originalPrice: 119,
      image: "https://images.unsplash.com/photo-1613544591623-38e1d59c20fe",
      rating: 4.6,
      reviews: 67,
      description: "Beautifully woven basket using traditional techniques passed down through generations.",
      artisan: "Tribal Artisans, Odisha",
      inStock: true,
      sustainable: true
    },
    {
      id: 5,
      name: "Ethnic Silver Bracelet",
      category: "jewelry",
      price: 129,
      originalPrice: 169,
      image: "https://images.pexels.com/photos/6662322/pexels-photo-6662322.jpeg",
      rating: 4.8,
      reviews: 93,
      description: "Handcrafted silver bracelet with traditional motifs. Each piece is unique and tells a cultural story.",
      artisan: "Silver Craft Guild, Himachal Pradesh",
      inStock: true,
      sustainable: true
    },
    {
      id: 6,
      name: "Handloom Cotton Dupatta",
      category: "fashion",
      price: 79,
      originalPrice: 99,
      image: "https://images.pexels.com/photos/33413528/pexels-photo-33413528.jpeg",
      rating: 4.5,
      reviews: 112,
      description: "Lightweight cotton dupatta with intricate handloom patterns. Perfect complement to traditional wear.",
      artisan: "Women's Weaving Cooperative, Tamil Nadu",
      inStock: true,
      sustainable: true
    }
  ];

  const filteredProducts = products.filter(product => {
    const matchesCategory = selectedCategory === 'all' || product.category === selectedCategory;
    const matchesSearch = product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         product.description.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  const addToCart = (product) => {
    setCart(prevCart => {
      const existingItem = prevCart.find(item => item.id === product.id);
      if (existingItem) {
        return prevCart.map(item =>
          item.id === product.id ? { ...item, quantity: item.quantity + 1 } : item
        );
      }
      return [...prevCart, { ...product, quantity: 1 }];
    });
  };

  const removeFromCart = (productId) => {
    setCart(prevCart => prevCart.filter(item => item.id !== productId));
  };

  const updateQuantity = (productId, newQuantity) => {
    if (newQuantity === 0) {
      removeFromCart(productId);
      return;
    }
    setCart(prevCart =>
      prevCart.map(item =>
        item.id === productId ? { ...item, quantity: newQuantity } : item
      )
    );
  };

  const getTotalPrice = () => {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
  };

  const getTotalItems = () => {
    return cart.reduce((total, item) => total + item.quantity, 0);
  };

  const handleCheckout = () => {
    setShowCart(false);
    setShowCheckout(true);
  };

  const completeOrder = () => {
    setOrderComplete(true);
    setCart([]);
    setTimeout(() => {
      setShowCheckout(false);
      setOrderComplete(false);
    }, 3000);
  };

  return (
    <div className="store-container">
      {/* Header */}
      <header className="store-header">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-4">
              <a href="/" className="text-emerald-600 hover:text-emerald-700">
                <ArrowLeft className="h-6 w-6" />
              </a>
              <div>
                <h1 className="text-2xl font-bold text-emerald-700">Heritage Craft Co.</h1>
                <p className="text-sm text-gray-600">Authentic. Ethical. Beautiful.</p>
              </div>
            </div>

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
      </header>

      {/* Hero Section */}
      <section className="store-hero">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <div className="text-center">
            <h2 className="text-4xl font-bold text-white mb-4">
              Discover Authentic <span className="text-emerald-300">Handcrafted</span> Treasures
            </h2>
            <p className="text-xl text-white/90 mb-8 max-w-3xl mx-auto">
              Every purchase supports rural artisans and preserves traditional craftsmanship. 
              Shop ethically, live beautifully.
            </p>
            <div className="flex flex-wrap justify-center gap-4 text-white/80">
              <div className="flex items-center space-x-2">
                <Heart className="h-5 w-5 text-red-400" />
                <span>Ethically Sourced</span>
              </div>
              <div className="flex items-center space-x-2">
                <Package className="h-5 w-5 text-blue-400" />
                <span>Fair Trade Certified</span>
              </div>
              <div className="flex items-center space-x-2">
                <Truck className="h-5 w-5 text-green-400" />
                <span>Free Global Shipping</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Filters & Search */}
      <section className="bg-white py-8 border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
            <div className="flex flex-wrap gap-2">
              {categories.map(category => (
                <button
                  key={category.id}
                  onClick={() => setSelectedCategory(category.id)}
                  className={`px-4 py-2 rounded-full font-medium transition-colors ${
                    selectedCategory === category.id
                      ? 'bg-emerald-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {category.name}
                </button>
              ))}
            </div>

            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search products..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Products Grid */}
      <section className="py-12 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {filteredProducts.map(product => (
              <div key={product.id} className="product-card">
                <div className="relative overflow-hidden rounded-t-2xl">
                  <img 
                    src={product.image}
                    alt={product.name}
                    className="w-full h-64 object-cover transition-transform duration-300 hover:scale-110"
                  />
                  {product.sustainable && (
                    <div className="absolute top-4 left-4 bg-green-600 text-white px-2 py-1 rounded-full text-xs font-medium">
                      Sustainable
                    </div>
                  )}
                  <div className="absolute top-4 right-4 bg-white/90 backdrop-blur px-2 py-1 rounded-full">
                    <div className="flex items-center space-x-1">
                      <Star className="h-4 w-4 text-yellow-400 fill-current" />
                      <span className="text-sm font-medium">{product.rating}</span>
                    </div>
                  </div>
                </div>

                <div className="p-6">
                  <h3 className="text-xl font-bold text-gray-900 mb-2">{product.name}</h3>
                  <p className="text-sm text-emerald-600 mb-2">By {product.artisan}</p>
                  <p className="text-gray-600 mb-4 line-clamp-2">{product.description}</p>
                  
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-2">
                      <span className="text-2xl font-bold text-emerald-600">${product.price}</span>
                      <span className="text-gray-400 line-through">${product.originalPrice}</span>
                    </div>
                    <div className="text-sm text-gray-500">
                      {product.reviews} reviews
                    </div>
                  </div>

                  <button 
                    onClick={() => addToCart(product)}
                    className="w-full bg-emerald-600 text-white py-3 rounded-lg font-semibold hover:bg-emerald-700 transition-colors flex items-center justify-center space-x-2"
                  >
                    <ShoppingCart className="h-5 w-5" />
                    <span>Add to Cart</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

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
            </div>

            <div className="p-6">
              {cart.length === 0 ? (
                <div className="text-center py-8">
                  <ShoppingCart className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                  <p className="text-gray-500">Your cart is empty</p>
                </div>
              ) : (
                <>
                  <div className="space-y-4 mb-6">
                    {cart.map(item => (
                      <div key={item.id} className="flex items-center space-x-4">
                        <img src={item.image} alt={item.name} className="w-16 h-16 object-cover rounded" />
                        <div className="flex-1">
                          <h4 className="font-semibold">{item.name}</h4>
                          <p className="text-emerald-600">${item.price}</p>
                        </div>
                        <div className="flex items-center space-x-2">
                          <button 
                            onClick={() => updateQuantity(item.id, item.quantity - 1)}
                            className="p-1 rounded bg-gray-200 hover:bg-gray-300"
                          >
                            <Minus className="h-4 w-4" />
                          </button>
                          <span className="font-medium">{item.quantity}</span>
                          <button 
                            onClick={() => updateQuantity(item.id, item.quantity + 1)}
                            className="p-1 rounded bg-gray-200 hover:bg-gray-300"
                          >
                            <Plus className="h-4 w-4" />
                          </button>
                        </div>
                        <button 
                          onClick={() => removeFromCart(item.id)}
                          className="text-red-500 hover:text-red-700"
                        >
                          <X className="h-5 w-5" />
                        </button>
                      </div>
                    ))}
                  </div>

                  <div className="border-t pt-4">
                    <div className="flex justify-between items-center mb-4">
                      <span className="text-lg font-semibold">Total:</span>
                      <span className="text-2xl font-bold text-emerald-600">${getTotalPrice()}</span>
                    </div>
                    <button 
                      onClick={handleCheckout}
                      className="w-full bg-emerald-600 text-white py-3 rounded-lg font-semibold hover:bg-emerald-700 transition-colors"
                    >
                      Proceed to Checkout
                    </button>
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
                  <p className="text-gray-600">Thank you for supporting rural artisans</p>
                </div>
              ) : (
                <>
                  <div className="flex justify-between items-center mb-6">
                    <h3 className="text-xl font-bold">Checkout</h3>
                    <button onClick={() => setShowCheckout(false)}>
                      <X className="h-6 w-6" />
                    </button>
                  </div>

                  <form className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                      <input type="email" className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
                      <input type="text" className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Address</label>
                      <textarea className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" rows="3"></textarea>
                    </div>

                    <div className="border-t pt-4">
                      <div className="flex justify-between items-center mb-4">
                        <span className="font-semibold">Total:</span>
                        <span className="text-xl font-bold text-emerald-600">${getTotalPrice()}</span>
                      </div>
                      
                      <button 
                        type="button"
                        onClick={completeOrder}
                        className="w-full bg-emerald-600 text-white py-3 rounded-lg font-semibold hover:bg-emerald-700 transition-colors flex items-center justify-center space-x-2"
                      >
                        <CreditCard className="h-5 w-5" />
                        <span>Complete Order</span>
                      </button>
                      
                      <p className="text-xs text-gray-500 text-center mt-2">
                        Payment gateway will be configured by admin
                      </p>
                    </div>
                  </form>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Store;