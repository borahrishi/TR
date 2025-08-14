import React, { useState, useEffect, useRef } from 'react';
import { 
  MessageCircle, Send, X, Minimize2, Maximize2, 
  Phone, Mail, Clock, User, Tag, AlertCircle,
  CheckCircle, Search, Filter, Eye, ArrowLeft
} from 'lucide-react';

// Live Chat Widget
export const LiveChatWidget = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [customerInfo, setCustomerInfo] = useState({
    name: '',
    email: '',
    hasProvided: false
  });
  const messagesEndRef = useRef(null);

  // Initial bot messages
  const botMessages = [
    "Hello! Welcome to Heritage Craft Co. How can I help you today?",
    "I can assist you with:",
    "• Product information and recommendations",
    "• Order status and tracking",
    "• Returns and exchanges", 
    "• Artisan stories and craftsmanship details",
    "• Account and loyalty program questions"
  ];

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      // Add initial bot messages with delay
      setTimeout(() => {
        setMessages([{
          id: 1,
          type: 'bot',
          message: botMessages[0],
          timestamp: new Date()
        }]);
      }, 500);

      setTimeout(() => {
        setMessages(prev => [...prev, {
          id: 2,
          type: 'bot',
          message: botMessages.slice(1).join('\n'),
          timestamp: new Date()
        }]);
      }, 1500);
    }
  }, [isOpen]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      message: inputMessage,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    // Simulate bot response
    setTimeout(() => {
      const botResponse = generateBotResponse(inputMessage);
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        message: botResponse,
        timestamp: new Date()
      }]);
      setIsTyping(false);
    }, 1500);
  };

  const generateBotResponse = (userMessage) => {
    const msg = userMessage.toLowerCase();
    
    if (msg.includes('order') || msg.includes('tracking')) {
      return "I'd be happy to help with your order! Could you please provide your order number? You can find it in your confirmation email or account dashboard.";
    } else if (msg.includes('return') || msg.includes('exchange')) {
      return "Our return policy allows returns within 30 days of delivery. Items must be in original condition. Would you like me to start a return request for you?";
    } else if (msg.includes('product') || msg.includes('item')) {
      return "I can help you find the perfect handcrafted piece! What type of product are you looking for? We have jewelry, textiles, handicrafts, and home decor items.";
    } else if (msg.includes('artisan') || msg.includes('craft')) {
      return "Each of our products comes with a detailed artisan story! Every piece is handcrafted by skilled artisans from rural communities. Would you like to know about a specific product's origin?";
    } else if (msg.includes('shipping') || msg.includes('delivery')) {
      return "We offer free global shipping on all orders! Standard delivery takes 5-7 business days, and we provide tracking information once your order ships.";
    } else if (msg.includes('loyalty') || msg.includes('points')) {
      return "Our loyalty program has 4 tiers: Bronze, Silver, Gold, and Platinum. You earn points with every purchase and get increasing discounts. Would you like to know more about the benefits?";
    } else {
      return "I understand you need help with that. Let me connect you with one of our customer service specialists who can provide more detailed assistance. Please provide your email and I'll have someone reach out within 2 hours.";
    }
  };

  const handleInfoSubmit = () => {
    if (customerInfo.name && customerInfo.email) {
      setCustomerInfo(prev => ({ ...prev, hasProvided: true }));
      setMessages(prev => [...prev, {
        id: Date.now(),
        type: 'bot',
        message: `Thank you ${customerInfo.name}! I've saved your information. Our team will reach out to ${customerInfo.email} within 2 hours. Is there anything else I can help you with right now?`,
        timestamp: new Date()
      }]);
    }
  };

  if (!isOpen) {
    return (
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-6 right-6 bg-emerald-600 text-white p-4 rounded-full shadow-lg hover:bg-emerald-700 transition-all duration-300 z-50 animate-bounce"
      >
        <MessageCircle className="h-6 w-6" />
      </button>
    );
  }

  return (
    <div className={`fixed bottom-6 right-6 z-50 transition-all duration-300 ${
      isMinimized ? 'w-80' : 'w-96'
    }`}>
      <div className={`bg-white rounded-xl shadow-2xl border border-gray-200 ${
        isMinimized ? 'h-16' : 'h-96'
      } transition-all duration-300`}>
        {/* Header */}
        <div className="bg-emerald-600 text-white p-4 rounded-t-xl flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-emerald-500 rounded-full flex items-center justify-center">
              <MessageCircle className="h-5 w-5" />
            </div>
            <div>
              <h3 className="font-semibold">Live Support</h3>
              {!isMinimized && (
                <p className="text-xs opacity-90">We're here to help! 💬</p>
              )}
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setIsMinimized(!isMinimized)}
              className="p-1 hover:bg-emerald-500 rounded"
            >
              {isMinimized ? <Maximize2 className="h-4 w-4" /> : <Minimize2 className="h-4 w-4" />}
            </button>
            <button
              onClick={() => setIsOpen(false)}
              className="p-1 hover:bg-emerald-500 rounded"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {!isMinimized && (
          <>
            {/* Messages Area */}
            <div className="h-64 overflow-y-auto p-4 space-y-3">
              {messages.map(message => (
                <div
                  key={message.id}
                  className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-xs p-3 rounded-lg ${
                      message.type === 'user'
                        ? 'bg-emerald-600 text-white'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    <p className="text-sm whitespace-pre-line">{message.message}</p>
                    <p className="text-xs mt-1 opacity-70">
                      {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </p>
                  </div>
                </div>
              ))}
              
              {isTyping && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 text-gray-800 p-3 rounded-lg">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                      <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Customer Info Form */}
            {!customerInfo.hasProvided && messages.length > 3 && (
              <div className="p-4 bg-yellow-50 border-t border-yellow-200">
                <p className="text-xs text-yellow-800 mb-2">Get personalized help:</p>
                <div className="space-y-2">
                  <input
                    type="text"
                    placeholder="Your name"
                    value={customerInfo.name}
                    onChange={(e) => setCustomerInfo(prev => ({ ...prev, name: e.target.value }))}
                    className="w-full px-2 py-1 text-xs border border-yellow-300 rounded focus:ring-1 focus:ring-emerald-500"
                  />
                  <input
                    type="email"
                    placeholder="Your email"
                    value={customerInfo.email}
                    onChange={(e) => setCustomerInfo(prev => ({ ...prev, email: e.target.value }))}
                    className="w-full px-2 py-1 text-xs border border-yellow-300 rounded focus:ring-1 focus:ring-emerald-500"
                  />
                  <button
                    onClick={handleInfoSubmit}
                    className="w-full bg-emerald-600 text-white py-1 px-2 text-xs rounded hover:bg-emerald-700"
                  >
                    Continue
                  </button>
                </div>
              </div>
            )}

            {/* Input Area */}
            <div className="p-4 border-t border-gray-200">
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                  placeholder="Type your message..."
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 text-sm"
                />
                <button
                  onClick={handleSendMessage}
                  className="bg-emerald-600 text-white p-2 rounded-lg hover:bg-emerald-700 transition-colors"
                >
                  <Send className="h-4 w-4" />
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

// Support Ticket System
export const SupportTicketSystem = () => {
  const [tickets, setTickets] = useState([]);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [filters, setFilters] = useState({
    status: 'all',
    priority: 'all',
    category: 'all',
    search: ''
  });

  // Mock tickets data
  const mockTickets = [
    {
      id: '1',
      ticket_number: 'TK-001',
      subject: 'Order delivery issue',
      category: 'shipping',
      priority: 'high',
      status: 'open',
      customer_name: 'John Doe',
      email: 'john@example.com',
      created_at: '2024-01-15T10:30:00Z',
      last_message: 'My order was supposed to arrive yesterday but I haven\'t received it yet.',
      assigned_to: 'Sarah Wilson'
    },
    {
      id: '2',
      ticket_number: 'TK-002',
      subject: 'Product quality concern',
      category: 'product',
      priority: 'medium',
      status: 'in_progress',
      customer_name: 'Jane Smith',
      email: 'jane@example.com',
      created_at: '2024-01-14T15:45:00Z',
      last_message: 'The textile I received has some loose threads. Is this normal?',
      assigned_to: 'Mike Johnson'
    }
  ];

  useEffect(() => {
    setTickets(mockTickets);
  }, []);

  const getStatusColor = (status) => {
    switch (status) {
      case 'open': return 'text-red-600 bg-red-50';
      case 'in_progress': return 'text-yellow-600 bg-yellow-50';
      case 'resolved': return 'text-green-600 bg-green-50';
      case 'closed': return 'text-gray-600 bg-gray-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'urgent': return 'text-red-600 bg-red-50 border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-blue-600 bg-blue-50 border-blue-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const filteredTickets = tickets.filter(ticket => {
    const matchesStatus = filters.status === 'all' || ticket.status === filters.status;
    const matchesPriority = filters.priority === 'all' || ticket.priority === filters.priority;
    const matchesCategory = filters.category === 'all' || ticket.category === filters.category;
    const matchesSearch = ticket.subject.toLowerCase().includes(filters.search.toLowerCase()) ||
                         ticket.customer_name.toLowerCase().includes(filters.search.toLowerCase()) ||
                         ticket.ticket_number.toLowerCase().includes(filters.search.toLowerCase());
    
    return matchesStatus && matchesPriority && matchesCategory && matchesSearch;
  });

  if (selectedTicket) {
    return <TicketDetails ticket={selectedTicket} onBack={() => setSelectedTicket(null)} />;
  }

  if (showCreateForm) {
    return <CreateTicketForm onBack={() => setShowCreateForm(false)} />;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Support Tickets</h2>
        <button
          onClick={() => setShowCreateForm(true)}
          className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700"
        >
          <MessageCircle className="h-4 w-4" />
          <span>New Ticket</span>
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="grid md:grid-cols-5 gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search tickets..."
              value={filters.search}
              onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
              className="pl-10 pr-4 py-2 w-full border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <select
            value={filters.status}
            onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value="all">All Status</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>

          <select
            value={filters.priority}
            onChange={(e) => setFilters(prev => ({ ...prev, priority: e.target.value }))}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value="all">All Priority</option>
            <option value="urgent">Urgent</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>

          <select
            value={filters.category}
            onChange={(e) => setFilters(prev => ({ ...prev, category: e.target.value }))}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value="all">All Categories</option>
            <option value="order">Order</option>
            <option value="product">Product</option>
            <option value="shipping">Shipping</option>
            <option value="return">Return</option>
            <option value="other">Other</option>
          </select>

          <button className="flex items-center justify-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50">
            <Filter className="h-4 w-4" />
            <span>More Filters</span>
          </button>
        </div>
      </div>

      {/* Tickets List */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Ticket</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Customer</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Category</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Priority</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Assigned</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredTickets.map(ticket => (
                <tr key={ticket.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">{ticket.ticket_number}</h4>
                      <p className="text-sm text-gray-600 max-w-xs truncate">{ticket.subject}</p>
                      <p className="text-xs text-gray-400">
                        {new Date(ticket.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <p className="text-sm font-medium text-gray-900">{ticket.customer_name}</p>
                      <p className="text-sm text-gray-500">{ticket.email}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="text-sm text-gray-900 capitalize">{ticket.category}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full border ${getPriorityColor(ticket.priority)}`}>
                      {ticket.priority}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(ticket.status)}`}>
                      {ticket.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <p className="text-sm text-gray-900">{ticket.assigned_to || 'Unassigned'}</p>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <button
                      onClick={() => setSelectedTicket(ticket)}
                      className="text-emerald-600 hover:text-emerald-700"
                    >
                      <Eye className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

// Ticket Details Component
const TicketDetails = ({ ticket, onBack }) => {
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isInternal, setIsInternal] = useState(false);

  // Mock conversation
  const mockMessages = [
    {
      id: '1',
      sender_type: 'customer',
      sender_name: ticket.customer_name,
      message: ticket.last_message,
      created_at: ticket.created_at,
      is_internal: false
    },
    {
      id: '2',
      sender_type: 'admin',
      sender_name: 'Sarah Wilson',
      message: 'Thank you for reaching out. I\'m looking into your order status right now. Can you please provide your order number?',
      created_at: '2024-01-15T11:00:00Z',
      is_internal: false
    }
  ];

  useEffect(() => {
    setMessages(mockMessages);
  }, []);

  const handleSendMessage = () => {
    if (!newMessage.trim()) return;

    const message = {
      id: Date.now().toString(),
      sender_type: 'admin',
      sender_name: 'Current Admin',
      message: newMessage,
      created_at: new Date().toISOString(),
      is_internal: isInternal
    };

    setMessages(prev => [...prev, message]);
    setNewMessage('');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={onBack}
            className="flex items-center space-x-2 text-gray-600 hover:text-gray-800"
          >
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Tickets</span>
          </button>
          <div>
            <h2 className="text-2xl font-bold text-gray-900">{ticket.ticket_number}</h2>
            <p className="text-gray-600">{ticket.subject}</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <span className={`px-3 py-1 text-sm font-medium rounded-full ${getStatusColor(ticket.status)}`}>
            {ticket.status.replace('_', ' ')}
          </span>
          <span className={`px-3 py-1 text-sm font-medium rounded-full border ${getPriorityColor(ticket.priority)}`}>
            {ticket.priority}
          </span>
        </div>
      </div>

      {/* Ticket Info */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="grid md:grid-cols-3 gap-6">
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">Customer</h3>
            <p className="text-sm font-medium text-gray-900">{ticket.customer_name}</p>
            <p className="text-sm text-gray-600">{ticket.email}</p>
          </div>
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">Details</h3>
            <p className="text-sm text-gray-900">Category: <span className="capitalize">{ticket.category}</span></p>
            <p className="text-sm text-gray-900">Created: {new Date(ticket.created_at).toLocaleString()}</p>
          </div>
          <div>
            <h3 className="text-sm font-medium text-gray-500 mb-2">Assignment</h3>
            <p className="text-sm text-gray-900">{ticket.assigned_to || 'Unassigned'}</p>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100">
        <div className="p-6 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Conversation</h3>
        </div>
        <div className="p-6 space-y-4 max-h-96 overflow-y-auto">
          {messages.map(message => (
            <div
              key={message.id}
              className={`flex ${message.sender_type === 'customer' ? 'justify-start' : 'justify-end'}`}
            >
              <div className={`max-w-lg p-4 rounded-lg ${
                message.sender_type === 'customer'
                  ? 'bg-gray-100 text-gray-900'
                  : message.is_internal
                  ? 'bg-yellow-100 text-yellow-900 border border-yellow-300'
                  : 'bg-emerald-100 text-emerald-900'
              }`}>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium">{message.sender_name}</span>
                  <span className="text-xs text-gray-500">
                    {new Date(message.created_at).toLocaleString()}
                  </span>
                </div>
                <p className="text-sm">{message.message}</p>
                {message.is_internal && (
                  <p className="text-xs text-yellow-700 mt-1">Internal Note</p>
                )}
              </div>
            </div>
          ))}
        </div>
        
        {/* Reply Form */}
        <div className="p-6 border-t border-gray-200">
          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="internal"
                checked={isInternal}
                onChange={(e) => setIsInternal(e.target.checked)}
                className="rounded border-gray-300 text-emerald-600 focus:ring-emerald-500"
              />
              <label htmlFor="internal" className="text-sm text-gray-700">
                Internal note (not visible to customer)
              </label>
            </div>
            <div className="flex space-x-4">
              <textarea
                value={newMessage}
                onChange={(e) => setNewMessage(e.target.value)}
                placeholder="Type your reply..."
                rows="3"
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
              />
              <button
                onClick={handleSendMessage}
                className="px-6 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 flex items-center space-x-2"
              >
                <Send className="h-4 w-4" />
                <span>Send</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Create Ticket Form
const CreateTicketForm = ({ onBack }) => {
  const [formData, setFormData] = useState({
    subject: '',
    category: 'other',
    priority: 'medium',
    customer_name: '',
    email: '',
    message: ''
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    // Handle ticket creation
    console.log('Creating ticket:', formData);
    onBack();
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-4">
        <button
          onClick={onBack}
          className="flex items-center space-x-2 text-gray-600 hover:text-gray-800"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Back to Tickets</span>
        </button>
        <h2 className="text-2xl font-bold text-gray-900">Create New Ticket</h2>
      </div>

      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Customer Name *
              </label>
              <input
                type="text"
                value={formData.customer_name}
                onChange={(e) => setFormData(prev => ({ ...prev, customer_name: e.target.value }))}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Email Address *
              </label>
              <input
                type="email"
                value={formData.email}
                onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Subject *
            </label>
            <input
              type="text"
              value={formData.subject}
              onChange={(e) => setFormData(prev => ({ ...prev, subject: e.target.value }))}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              required
            />
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Category
              </label>
              <select
                value={formData.category}
                onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              >
                <option value="order">Order</option>
                <option value="product">Product</option>
                <option value="shipping">Shipping</option>
                <option value="return">Return</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Priority
              </label>
              <select
                value={formData.priority}
                onChange={(e) => setFormData(prev => ({ ...prev, priority: e.target.value }))}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Message *
            </label>
            <textarea
              value={formData.message}
              onChange={(e) => setFormData(prev => ({ ...prev, message: e.target.value }))}
              rows="5"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              placeholder="Describe the issue in detail..."
              required
            />
          </div>

          <div className="flex items-center justify-end space-x-4">
            <button
              type="button"
              onClick={onBack}
              className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700"
            >
              Create Ticket
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};