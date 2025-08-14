import React, { useState, useEffect } from 'react';
import { 
  Package, AlertTriangle, TrendingDown, TrendingUp, 
  Search, Filter, Download, Eye, Edit, Plus, Minus,
  BarChart3, Calendar, DollarSign
} from 'lucide-react';

export const InventoryDashboard = () => {
  const [inventory, setInventory] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [analytics, setAnalytics] = useState({});
  const [filters, setFilters] = useState({
    search: '',
    category: 'all',
    status: 'all',
    sortBy: 'name'
  });

  // Mock inventory data
  const mockInventory = [
    {
      id: '1',
      name: 'Royal Heritage Ring Collection',
      sku: 'RHR-001',
      category: 'jewelry',
      stock_quantity: 12,
      low_stock_threshold: 5,
      reserved: 2,
      available: 10,
      cost_price: 450,
      selling_price: 899,
      supplier: 'Meera Goldsmith Guild',
      location: 'Warehouse A - Section 1',
      last_restocked: '2024-01-10',
      reorder_point: 5,
      reorder_quantity: 20,
      status: 'in_stock'
    },
    {
      id: '2',
      name: 'Vintage Kazak Masterpiece Rug',
      sku: 'VKR-002',
      category: 'textiles',
      stock_quantity: 3,
      low_stock_threshold: 5,
      reserved: 1,
      available: 2,
      cost_price: 800,
      selling_price: 1599,
      supplier: 'Kazak Weaving Cooperative',
      location: 'Warehouse B - Section 3',
      last_restocked: '2024-01-05',
      reorder_point: 3,
      reorder_quantity: 10,
      status: 'low_stock'
    },
    {
      id: '3',
      name: 'Heritage Textile Tapestry',
      sku: 'HTT-003',
      category: 'textiles',
      stock_quantity: 0,
      low_stock_threshold: 10,
      reserved: 0,
      available: 0,
      cost_price: 225,
      selling_price: 449,
      supplier: 'Textile Heritage Guild',
      location: 'Warehouse A - Section 2',
      last_restocked: '2023-12-28',
      reorder_point: 10,
      reorder_quantity: 25,
      status: 'out_of_stock'
    }
  ];

  const mockAlerts = [
    {
      id: '1',
      type: 'low_stock',
      product_id: '2',
      product_name: 'Vintage Kazak Masterpiece Rug',
      message: 'Stock level (3) is below threshold (5)',
      priority: 'medium',
      created_at: '2024-01-15T10:30:00Z'
    },
    {
      id: '2',
      type: 'out_of_stock',
      product_id: '3',
      product_name: 'Heritage Textile Tapestry',
      message: 'Product is completely out of stock',
      priority: 'high',
      created_at: '2024-01-14T15:45:00Z'
    }
  ];

  const mockAnalytics = {
    total_products: 156,
    total_value: 245678,
    low_stock_items: 12,
    out_of_stock_items: 5,
    reorder_needed: 8,
    top_selling: [
      { name: 'Heritage Textile Tapestry', sold: 67, revenue: 30083 },
      { name: 'Royal Heritage Ring Collection', sold: 45, revenue: 40455 },
      { name: 'Artisan Diamond Ring', sold: 23, revenue: 57477 }
    ],
    monthly_movement: [
      { month: 'Jan', inbound: 450, outbound: 523 },
      { month: 'Feb', inbound: 380, outbound: 445 },
      { month: 'Mar', inbound: 520, outbound: 498 }
    ]
  };

  useEffect(() => {
    setInventory(mockInventory);
    setAlerts(mockAlerts);
    setAnalytics(mockAnalytics);
  }, []);

  const filteredInventory = inventory.filter(item => {
    const matchesSearch = item.name.toLowerCase().includes(filters.search.toLowerCase()) ||
                         item.sku.toLowerCase().includes(filters.search.toLowerCase());
    const matchesCategory = filters.category === 'all' || item.category === filters.category;
    const matchesStatus = filters.status === 'all' || item.status === filters.status;
    
    return matchesSearch && matchesCategory && matchesStatus;
  }).sort((a, b) => {
    switch (filters.sortBy) {
      case 'name': return a.name.localeCompare(b.name);
      case 'stock': return b.stock_quantity - a.stock_quantity;
      case 'value': return (b.stock_quantity * b.selling_price) - (a.stock_quantity * a.selling_price);
      case 'last_restocked': return new Date(b.last_restocked) - new Date(a.last_restocked);
      default: return 0;
    }
  });

  const getStatusColor = (status) => {
    switch (status) {
      case 'in_stock': return 'text-green-600 bg-green-50';
      case 'low_stock': return 'text-yellow-600 bg-yellow-50';
      case 'out_of_stock': return 'text-red-600 bg-red-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'text-red-600 bg-red-50 border-red-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-blue-600 bg-blue-50 border-blue-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Analytics Cards */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Products</p>
              <p className="text-2xl font-bold text-gray-900">{analytics.total_products}</p>
            </div>
            <Package className="h-8 w-8 text-blue-600 bg-blue-100 p-2 rounded-lg" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Inventory Value</p>
              <p className="text-2xl font-bold text-gray-900">${analytics.total_value?.toLocaleString()}</p>
            </div>
            <DollarSign className="h-8 w-8 text-green-600 bg-green-100 p-2 rounded-lg" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Low Stock Items</p>
              <p className="text-2xl font-bold text-yellow-600">{analytics.low_stock_items}</p>
            </div>
            <AlertTriangle className="h-8 w-8 text-yellow-600 bg-yellow-100 p-2 rounded-lg" />
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Reorder Needed</p>
              <p className="text-2xl font-bold text-red-600">{analytics.reorder_needed}</p>
            </div>
            <TrendingDown className="h-8 w-8 text-red-600 bg-red-100 p-2 rounded-lg" />
          </div>
        </div>
      </div>

      {/* Alerts Section */}
      {alerts.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Inventory Alerts</h3>
          <div className="space-y-3">
            {alerts.map(alert => (
              <div key={alert.id} className={`p-4 rounded-lg border ${getPriorityColor(alert.priority)}`}>
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">{alert.product_name}</h4>
                    <p className="text-sm">{alert.message}</p>
                  </div>
                  <div className="text-right">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(alert.priority)}`}>
                      {alert.priority}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search products or SKU..."
                value={filters.search}
                onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
              />
            </div>

            <select
              value={filters.category}
              onChange={(e) => setFilters(prev => ({ ...prev, category: e.target.value }))}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            >
              <option value="all">All Categories</option>
              <option value="jewelry">Jewelry</option>
              <option value="textiles">Textiles</option>
              <option value="handicrafts">Handicrafts</option>
            </select>

            <select
              value={filters.status}
              onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            >
              <option value="all">All Status</option>
              <option value="in_stock">In Stock</option>
              <option value="low_stock">Low Stock</option>
              <option value="out_of_stock">Out of Stock</option>
            </select>
          </div>

          <div className="flex items-center space-x-4">
            <select
              value={filters.sortBy}
              onChange={(e) => setFilters(prev => ({ ...prev, sortBy: e.target.value }))}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
            >
              <option value="name">Sort by Name</option>
              <option value="stock">Sort by Stock Level</option>
              <option value="value">Sort by Value</option>
              <option value="last_restocked">Sort by Last Restocked</option>
            </select>

            <button className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700">
              <Download className="h-4 w-4" />
              <span>Export</span>
            </button>
          </div>
        </div>
      </div>

      {/* Inventory Table */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Product</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Stock</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Value</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Location</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredInventory.map(item => (
                <tr key={item.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">{item.name}</h4>
                      <p className="text-sm text-gray-500">SKU: {item.sku}</p>
                      <p className="text-xs text-gray-400 capitalize">{item.category}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        {item.available} available
                      </p>
                      <p className="text-xs text-gray-500">
                        {item.reserved} reserved • {item.stock_quantity} total
                      </p>
                      {item.stock_quantity <= item.low_stock_threshold && (
                        <p className="text-xs text-red-600">Below threshold ({item.low_stock_threshold})</p>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div>
                      <p className="text-sm font-medium text-gray-900">
                        ${(item.available * item.selling_price).toLocaleString()}
                      </p>
                      <p className="text-xs text-gray-500">
                        ${item.selling_price} each
                      </p>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(item.status)}`}>
                      {item.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <p className="text-sm text-gray-900">{item.location}</p>
                    <p className="text-xs text-gray-500">
                      Last restocked: {new Date(item.last_restocked).toLocaleDateString()}
                    </p>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center space-x-2">
                      <button className="text-emerald-600 hover:text-emerald-700">
                        <Eye className="h-4 w-4" />
                      </button>
                      <button className="text-blue-600 hover:text-blue-700">
                        <Edit className="h-4 w-4" />
                      </button>
                      <div className="flex items-center border border-gray-300 rounded">
                        <button className="p-1 hover:bg-gray-100">
                          <Minus className="h-3 w-3" />
                        </button>
                        <span className="px-2 text-sm">{item.stock_quantity}</span>
                        <button className="p-1 hover:bg-gray-100">
                          <Plus className="h-3 w-3" />
                        </button>
                      </div>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Top Selling Products */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Selling Products</h3>
          <div className="space-y-3">
            {analytics.top_selling?.map((product, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <h4 className="font-medium text-gray-900">{product.name}</h4>
                  <p className="text-sm text-gray-500">{product.sold} units sold</p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-emerald-600">${product.revenue.toLocaleString()}</p>
                  <p className="text-xs text-gray-500">Revenue</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Monthly Movement</h3>
          <div className="space-y-3">
            {analytics.monthly_movement?.map((month, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="font-medium text-gray-900">{month.month}</div>
                <div className="flex items-center space-x-4">
                  <div className="text-right">
                    <p className="text-sm font-medium text-green-600">+{month.inbound}</p>
                    <p className="text-xs text-gray-500">Inbound</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-red-600">-{month.outbound}</p>
                    <p className="text-xs text-gray-500">Outbound</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};