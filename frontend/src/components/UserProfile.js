import React, { useState } from 'react';
import { 
  User, Mail, Lock, MapPin, Package, CreditCard, Gift, 
  Edit2, Save, X, Plus, Trash2, Award, TrendingUp, Calendar,
  Eye, Truck, CheckCircle, Clock, XCircle
} from 'lucide-react';
import { useAuth } from './AuthSystem';

export const UserProfile = ({ isOpen, onClose }) => {
  const { user, updateUser, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('profile');
  const [isEditing, setIsEditing] = useState(false);
  const [editingAddress, setEditingAddress] = useState(null);
  const [profileData, setProfileData] = useState({
    name: user?.name || '',
    email: user?.email || '',
    phone: user?.phone || '',
    dateOfBirth: user?.dateOfBirth || ''
  });

  // Mock order data - replace with actual API calls
  const mockOrders = [
    {
      id: 'ORD-001',
      date: '2024-01-15',
      status: 'delivered',
      total: 899,
      items: [
        { name: 'Royal Heritage Ring Collection', quantity: 1, price: 899, image: 'https://images.unsplash.com/photo-1721103418981-0ee59b80592e' }
      ],
      trackingNumber: 'TRK123456789',
      deliveryDate: '2024-01-20'
    },
    {
      id: 'ORD-002',
      date: '2024-01-10',
      status: 'shipped',
      total: 1599,
      items: [
        { name: 'Vintage Kazak Masterpiece Rug', quantity: 1, price: 1599, image: 'https://images.unsplash.com/photo-1606885118474-c8baf907e998' }
      ],
      trackingNumber: 'TRK987654321',
      estimatedDelivery: '2024-01-25'
    },
    {
      id: 'ORD-003',
      date: '2024-01-05',
      status: 'processing',
      total: 449,
      items: [
        { name: 'Heritage Textile Tapestry', quantity: 1, price: 449, image: 'https://images.unsplash.com/photo-1578509566163-068acd11b8e7' }
      ]
    }
  ];

  const mockAddresses = [
    {
      id: 1,
      type: 'home',
      name: 'Home',
      fullName: user?.name || 'John Doe',
      street: '123 Main Street',
      city: 'New York',
      state: 'NY',
      zipCode: '10001',
      country: 'United States',
      phone: '+1 (555) 123-4567',
      isDefault: true
    },
    {
      id: 2,
      type: 'work',
      name: 'Office',
      fullName: user?.name || 'John Doe',
      street: '456 Business Ave',
      city: 'New York',
      state: 'NY',
      zipCode: '10002',
      country: 'United States',
      phone: '+1 (555) 987-6543',
      isDefault: false
    }
  ];

  const tabs = [
    { id: 'profile', name: 'Profile', icon: User },
    { id: 'orders', name: 'Orders', icon: Package },
    { id: 'addresses', name: 'Addresses', icon: MapPin },
    { id: 'loyalty', name: 'Loyalty Points', icon: Gift },
    { id: 'security', name: 'Security', icon: Lock }
  ];

  const getStatusIcon = (status) => {
    switch (status) {
      case 'delivered': return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'shipped': return <Truck className="h-5 w-5 text-blue-500" />;
      case 'processing': return <Clock className="h-5 w-5 text-yellow-500" />;
      case 'cancelled': return <XCircle className="h-5 w-5 text-red-500" />;
      default: return <Clock className="h-5 w-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'delivered': return 'text-green-600 bg-green-50';
      case 'shipped': return 'text-blue-600 bg-blue-50';
      case 'processing': return 'text-yellow-600 bg-yellow-50';
      case 'cancelled': return 'text-red-600 bg-red-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const handleProfileSave = () => {
    updateUser(profileData);
    setIsEditing(false);
  };

  const handleAddressEdit = (address) => {
    setEditingAddress(address);
  };

  const handleAddressSave = (addressData) => {
    // Save address logic here
    setEditingAddress(null);
  };

  if (!isOpen || !user) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
        <div className="flex h-full">
          {/* Sidebar */}
          <div className="w-64 bg-gray-50 border-r border-gray-200">
            <div className="p-6 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold text-gray-900">My Account</h2>
                <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
                  <X className="h-6 w-6" />
                </button>
              </div>
              <div className="mt-4 flex items-center space-x-3">
                <div className="w-12 h-12 bg-emerald-600 rounded-full flex items-center justify-center text-white font-bold text-xl">
                  {user.name.charAt(0).toUpperCase()}
                </div>
                <div>
                  <p className="font-semibold text-gray-900">{user.name}</p>
                  <p className="text-sm text-emerald-600">{user.tier} Member</p>
                </div>
              </div>
            </div>

            <nav className="p-4 space-y-2">
              {tabs.map(tab => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left transition-colors ${
                      activeTab === tab.id 
                        ? 'bg-emerald-100 text-emerald-700 font-medium' 
                        : 'text-gray-600 hover:bg-gray-100'
                    }`}
                  >
                    <Icon className="h-5 w-5" />
                    <span>{tab.name}</span>
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Main Content */}
          <div className="flex-1 overflow-y-auto">
            <div className="p-6">
              {/* Profile Tab */}
              {activeTab === 'profile' && (
                <div>
                  <div className="flex items-center justify-between mb-6">
                    <h3 className="text-2xl font-bold text-gray-900">Profile Information</h3>
                    <button
                      onClick={() => isEditing ? handleProfileSave() : setIsEditing(true)}
                      className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors"
                    >
                      {isEditing ? <Save className="h-4 w-4" /> : <Edit2 className="h-4 w-4" />}
                      <span>{isEditing ? 'Save Changes' : 'Edit Profile'}</span>
                    </button>
                  </div>

                  <div className="grid md:grid-cols-2 gap-6">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Full Name</label>
                      <input
                        type="text"
                        value={profileData.name}
                        onChange={(e) => setProfileData(prev => ({ ...prev, name: e.target.value }))}
                        disabled={!isEditing}
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 disabled:bg-gray-50"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Email Address</label>
                      <input
                        type="email"
                        value={profileData.email}
                        onChange={(e) => setProfileData(prev => ({ ...prev, email: e.target.value }))}
                        disabled={!isEditing}
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 disabled:bg-gray-50"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Phone Number</label>
                      <input
                        type="tel"
                        value={profileData.phone}
                        onChange={(e) => setProfileData(prev => ({ ...prev, phone: e.target.value }))}
                        disabled={!isEditing}
                        placeholder="Enter phone number"
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 disabled:bg-gray-50"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Date of Birth</label>
                      <input
                        type="date"
                        value={profileData.dateOfBirth}
                        onChange={(e) => setProfileData(prev => ({ ...prev, dateOfBirth: e.target.value }))}
                        disabled={!isEditing}
                        className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 disabled:bg-gray-50"
                      />
                    </div>
                  </div>

                  <div className="mt-8 p-4 bg-emerald-50 rounded-lg">
                    <h4 className="font-semibold text-emerald-800 mb-2">Account Statistics</h4>
                    <div className="grid md:grid-cols-3 gap-4 text-sm">
                      <div>
                        <p className="text-emerald-600">Member Since</p>
                        <p className="font-semibold text-emerald-800">
                          {new Date(user.joinedDate).toLocaleDateString()}
                        </p>
                      </div>
                      <div>
                        <p className="text-emerald-600">Total Orders</p>
                        <p className="font-semibold text-emerald-800">{mockOrders.length}</p>
                      </div>
                      <div>
                        <p className="text-emerald-600">Loyalty Points</p>
                        <p className="font-semibold text-emerald-800">{user.points}</p>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Orders Tab */}
              {activeTab === 'orders' && (
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 mb-6">Order History</h3>
                  
                  <div className="space-y-6">
                    {mockOrders.map(order => (
                      <div key={order.id} className="bg-white border border-gray-200 rounded-lg p-6">
                        <div className="flex items-center justify-between mb-4">
                          <div className="flex items-center space-x-4">
                            <div>
                              <p className="font-semibold text-gray-900">Order #{order.id}</p>
                              <p className="text-sm text-gray-500">{new Date(order.date).toLocaleDateString()}</p>
                            </div>
                            <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(order.status)}`}>
                              {getStatusIcon(order.status)}
                              <span className="capitalize">{order.status}</span>
                            </div>
                          </div>
                          <div className="text-right">
                            <p className="font-bold text-gray-900">${order.total}</p>
                            {order.trackingNumber && (
                              <p className="text-sm text-gray-500">Track: {order.trackingNumber}</p>
                            )}
                          </div>
                        </div>

                        <div className="space-y-3">
                          {order.items.map((item, index) => (
                            <div key={index} className="flex items-center space-x-4">
                              <img src={item.image} alt={item.name} className="w-16 h-16 object-cover rounded-lg" />
                              <div className="flex-1">
                                <p className="font-medium text-gray-900">{item.name}</p>
                                <p className="text-sm text-gray-500">Quantity: {item.quantity}</p>
                              </div>
                              <p className="font-semibold text-gray-900">${item.price}</p>
                            </div>
                          ))}
                        </div>

                        {order.status === 'shipped' && order.estimatedDelivery && (
                          <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                            <p className="text-sm text-blue-800">
                              <Truck className="inline h-4 w-4 mr-1" />
                              Estimated delivery: {new Date(order.estimatedDelivery).toLocaleDateString()}
                            </p>
                          </div>
                        )}

                        {order.status === 'delivered' && order.deliveryDate && (
                          <div className="mt-4 p-3 bg-green-50 rounded-lg">
                            <p className="text-sm text-green-800">
                              <CheckCircle className="inline h-4 w-4 mr-1" />
                              Delivered on {new Date(order.deliveryDate).toLocaleDateString()}
                            </p>
                          </div>
                        )}

                        <div className="mt-4 flex space-x-3">
                          <button className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50">
                            View Details
                          </button>
                          {order.status === 'delivered' && (
                            <button className="px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50">
                              Reorder
                            </button>
                          )}
                          {order.trackingNumber && (
                            <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg text-sm font-medium hover:bg-emerald-700">
                              Track Package
                            </button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Addresses Tab */}
              {activeTab === 'addresses' && (
                <div>
                  <div className="flex items-center justify-between mb-6">
                    <h3 className="text-2xl font-bold text-gray-900">Saved Addresses</h3>
                    <button className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors">
                      <Plus className="h-4 w-4" />
                      <span>Add New Address</span>
                    </button>
                  </div>

                  <div className="grid md:grid-cols-2 gap-6">
                    {mockAddresses.map(address => (
                      <div key={address.id} className="bg-white border border-gray-200 rounded-lg p-6">
                        <div className="flex items-center justify-between mb-4">
                          <div className="flex items-center space-x-2">
                            <h4 className="font-semibold text-gray-900">{address.name}</h4>
                            {address.isDefault && (
                              <span className="bg-emerald-100 text-emerald-800 text-xs px-2 py-1 rounded-full">Default</span>
                            )}
                          </div>
                          <div className="flex space-x-2">
                            <button 
                              onClick={() => handleAddressEdit(address)}
                              className="text-gray-400 hover:text-gray-600"
                            >
                              <Edit2 className="h-4 w-4" />
                            </button>
                            <button className="text-gray-400 hover:text-red-600">
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </div>
                        </div>

                        <div className="text-sm text-gray-600 space-y-1">
                          <p className="font-medium text-gray-900">{address.fullName}</p>
                          <p>{address.street}</p>
                          <p>{address.city}, {address.state} {address.zipCode}</p>
                          <p>{address.country}</p>
                          <p>{address.phone}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Loyalty Points Tab */}
              {activeTab === 'loyalty' && (
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 mb-6">Loyalty Program</h3>
                  
                  {/* Current Status */}
                  <div className="bg-gradient-to-r from-emerald-500 to-emerald-600 rounded-2xl p-6 text-white mb-8">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="text-2xl font-bold">{user.tier} Member</h4>
                        <p className="opacity-90">You have {user.points} points</p>
                      </div>
                      <Award className="h-12 w-12 opacity-80" />
                    </div>
                    
                    <div className="mt-4">
                      <div className="flex justify-between text-sm mb-2">
                        <span>Progress to Gold</span>
                        <span>{Math.max(0, 2500 - user.points)} points needed</span>
                      </div>
                      <div className="bg-white/20 rounded-full h-2">
                        <div 
                          className="bg-white rounded-full h-2 transition-all duration-300"
                          style={{ width: `${Math.min(100, (user.points / 2500) * 100)}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>

                  {/* Tier Benefits */}
                  <div className="grid md:grid-cols-3 gap-6 mb-8">
                    {['Bronze', 'Silver', 'Gold', 'Platinum'].map((tier, index) => {
                      const discounts = [5, 10, 15, 20];
                      const minPoints = [0, 1000, 2500, 5000];
                      const isCurrentTier = tier === user.tier;
                      const isUnlocked = user.points >= minPoints[index];
                      
                      return (
                        <div key={tier} className={`p-4 rounded-lg border-2 ${
                          isCurrentTier ? 'border-emerald-500 bg-emerald-50' : 
                          isUnlocked ? 'border-gray-300 bg-white' : 'border-gray-200 bg-gray-50'
                        }`}>
                          <div className="flex items-center justify-between mb-2">
                            <h5 className={`font-semibold ${isCurrentTier ? 'text-emerald-700' : 'text-gray-900'}`}>
                              {tier}
                            </h5>
                            {isCurrentTier && <Award className="h-5 w-5 text-emerald-600" />}
                          </div>
                          <p className="text-sm text-gray-600 mb-2">{minPoints[index]}+ points</p>
                          <p className="text-sm font-medium text-gray-900">{discounts[index]}% discount on all orders</p>
                        </div>
                      );
                    })}
                  </div>

                  {/* Points History */}
                  <div>
                    <h4 className="text-lg font-semibold text-gray-900 mb-4">Recent Points Activity</h4>
                    <div className="space-y-3">
                      {[
                        { date: '2024-01-15', action: 'Purchase reward', points: '+89', order: 'ORD-001' },
                        { date: '2024-01-10', action: 'Purchase reward', points: '+159', order: 'ORD-002' },
                        { date: '2024-01-05', action: 'Purchase reward', points: '+44', order: 'ORD-003' },
                        { date: '2024-01-01', action: 'Welcome bonus', points: '+100', order: null }
                      ].map((activity, index) => (
                        <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                          <div>
                            <p className="font-medium text-gray-900">{activity.action}</p>
                            <p className="text-sm text-gray-500">
                              {new Date(activity.date).toLocaleDateString()}
                              {activity.order && ` • ${activity.order}`}
                            </p>
                          </div>
                          <span className="font-semibold text-emerald-600">{activity.points}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* Security Tab */}
              {activeTab === 'security' && (
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 mb-6">Security Settings</h3>
                  
                  <div className="space-y-6">
                    <div className="bg-white border border-gray-200 rounded-lg p-6">
                      <h4 className="font-semibold text-gray-900 mb-4">Change Password</h4>
                      <div className="grid md:grid-cols-2 gap-4">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">Current Password</label>
                          <input type="password" className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">New Password</label>
                          <input type="password" className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500" />
                        </div>
                      </div>
                      <button className="mt-4 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700">
                        Update Password
                      </button>
                    </div>

                    <div className="bg-white border border-gray-200 rounded-lg p-6">
                      <h4 className="font-semibold text-gray-900 mb-4">Login Sessions</h4>
                      <div className="space-y-3">
                        <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div>
                            <p className="font-medium text-gray-900">Current Session</p>
                            <p className="text-sm text-gray-500">Chrome on Windows • New York, NY</p>
                          </div>
                          <span className="text-sm text-green-600">Active now</span>
                        </div>
                      </div>
                    </div>

                    <div className="bg-red-50 border border-red-200 rounded-lg p-6">
                      <h4 className="font-semibold text-red-800 mb-2">Delete Account</h4>
                      <p className="text-red-700 text-sm mb-4">
                        Permanently delete your account and all associated data. This action cannot be undone.
                      </p>
                      <button className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700">
                        Delete Account
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};