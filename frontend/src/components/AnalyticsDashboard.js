import React, { useState, useEffect } from 'react';
import { 
  BarChart3, TrendingUp, Users, ShoppingCart, DollarSign, Eye, 
  Clock, AlertCircle, CheckCircle, Activity, Zap, Target,
  ArrowUp, ArrowDown, RefreshCw, Calendar, Filter
} from 'lucide-react';

const AnalyticsDashboard = () => {
  const [analyticsData, setAnalyticsData] = useState(null);
  const [systemHealth, setSystemHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState(7);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchAnalyticsData = async () => {
    try {
      const backendUrl = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';
      
      // Fetch analytics summary
      const analyticsResponse = await fetch(`${backendUrl}/api/analytics/summary?days=${timeRange}`);
      const analyticsResult = await analyticsResponse.json();
      
      // Fetch system health
      const healthResponse = await fetch(`${backendUrl}/api/analytics/system-health`);
      const healthResult = await healthResponse.json();
      
      setAnalyticsData(analyticsResult.data);
      setSystemHealth(healthResult);
      setLastUpdated(new Date());
      setLoading(false);
      
    } catch (error) {
      console.error('Error fetching analytics:', error);
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalyticsData();
    
    // Auto-refresh every 30 seconds if enabled
    const interval = autoRefresh ? setInterval(fetchAnalyticsData, 30000) : null;
    
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [timeRange, autoRefresh]);

  const formatNumber = (num) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toString();
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const getHealthStatus = (status) => {
    switch (status) {
      case 'healthy':
        return { icon: CheckCircle, color: 'text-green-600 bg-green-100', text: 'Healthy' };
      case 'degraded':
        return { icon: AlertCircle, color: 'text-yellow-600 bg-yellow-100', text: 'Degraded' };
      default:
        return { icon: AlertCircle, color: 'text-red-600 bg-red-100', text: 'Unhealthy' };
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="flex items-center space-x-2">
          <RefreshCw className="h-6 w-6 animate-spin text-emerald-600" />
          <span className="text-lg font-medium">Loading analytics...</span>
        </div>
      </div>
    );
  }

  const healthStatus = systemHealth ? getHealthStatus(systemHealth.status) : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h2>
          <p className="text-gray-600 mt-1">
            Real-time insights and performance metrics for your D2C platform
          </p>
        </div>
        
        <div className="flex items-center space-x-4">
          {/* Time Range Selector */}
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(parseInt(e.target.value))}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value={1}>Last 24 hours</option>
            <option value={7}>Last 7 days</option>
            <option value={30}>Last 30 days</option>
            <option value={90}>Last 90 days</option>
          </select>
          
          {/* Auto Refresh Toggle */}
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-colors ${
              autoRefresh 
                ? 'bg-emerald-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            <Activity className="h-4 w-4" />
            <span>Auto Refresh</span>
          </button>
          
          {/* Manual Refresh */}
          <button
            onClick={fetchAnalyticsData}
            className="flex items-center space-x-2 px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            <RefreshCw className="h-4 w-4" />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Last Updated */}
      {lastUpdated && (
        <div className="text-sm text-gray-500">
          Last updated: {lastUpdated.toLocaleTimeString()}
        </div>
      )}

      {/* System Health Status */}
      {systemHealth && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">System Health</h3>
            <div className={`flex items-center space-x-2 px-3 py-1 rounded-full ${healthStatus.color}`}>
              <healthStatus.icon className="h-4 w-4" />
              <span className="font-medium">{healthStatus.text}</span>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">
                {systemHealth.response_time?.avg_response_time?.toFixed(0) || 0}ms
              </div>
              <div className="text-sm text-gray-600">Avg Response Time</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">
                {systemHealth.error_rate || 0}%
              </div>
              <div className="text-sm text-gray-600">Error Rate</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">
                {formatNumber(systemHealth.total_requests_last_hour || 0)}
              </div>
              <div className="text-sm text-gray-600">Requests/Hour</div>
            </div>
            <div className="text-center">
              <div className={`text-2xl font-bold ${
                systemHealth.database_status === 'healthy' ? 'text-green-600' : 'text-red-600'
              }`}>
                {systemHealth.database_status === 'healthy' ? '✓' : '✗'}
              </div>
              <div className="text-sm text-gray-600">Database</div>
            </div>
          </div>
        </div>
      )}

      {/* Key Metrics Cards */}
      {analyticsData && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {/* Total Users */}
          <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-lg shadow p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-blue-100 text-sm font-medium">Total Users</div>
                <div className="text-3xl font-bold">{formatNumber(analyticsData.unique_users || 0)}</div>
              </div>
              <Users className="h-8 w-8 text-blue-200" />
            </div>
          </div>

          {/* Total Sessions */}
          <div className="bg-gradient-to-r from-emerald-500 to-emerald-600 rounded-lg shadow p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-emerald-100 text-sm font-medium">Total Sessions</div>
                <div className="text-3xl font-bold">{formatNumber(analyticsData.total_sessions || 0)}</div>
              </div>
              <Activity className="h-8 w-8 text-emerald-200" />
            </div>
          </div>

          {/* Page Views */}
          <div className="bg-gradient-to-r from-purple-500 to-purple-600 rounded-lg shadow p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-purple-100 text-sm font-medium">Page Views</div>
                <div className="text-3xl font-bold">{formatNumber(analyticsData.total_page_views || 0)}</div>
              </div>
              <Eye className="h-8 w-8 text-purple-200" />
            </div>
          </div>

          {/* Conversion Rate */}
          <div className="bg-gradient-to-r from-orange-500 to-orange-600 rounded-lg shadow p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-orange-100 text-sm font-medium">Conversion Rate</div>
                <div className="text-3xl font-bold">{analyticsData.conversion_rate || 0}%</div>
              </div>
              <Target className="h-8 w-8 text-orange-200" />
            </div>
          </div>
        </div>
      )}

      {/* E-commerce Metrics */}
      {analyticsData && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Revenue Metrics */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <DollarSign className="h-5 w-5 mr-2 text-green-600" />
              Revenue Metrics
            </h3>
            <div className="space-y-4">
              <div>
                <div className="text-sm text-gray-600">Total Revenue</div>
                <div className="text-2xl font-bold text-green-600">
                  {formatCurrency(analyticsData.revenue_metrics?.total_revenue || 0)}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-600">Average Order Value</div>
                <div className="text-xl font-bold text-gray-900">
                  {formatCurrency(analyticsData.revenue_metrics?.avg_order_value || 0)}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-600">Total Orders</div>
                <div className="text-xl font-bold text-gray-900">
                  {analyticsData.total_orders || 0}
                </div>
              </div>
            </div>
          </div>

          {/* Conversion Funnel */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <TrendingUp className="h-5 w-5 mr-2 text-blue-600" />
              Conversion Funnel
            </h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Checkout Initiated</span>
                <span className="font-bold">{analyticsData.checkout_initiated || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Payment Success</span>
                <span className="font-bold text-green-600">{analyticsData.payment_success || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Conversion Rate</span>
                <span className="font-bold text-blue-600">{analyticsData.conversion_rate || 0}%</span>
              </div>
            </div>
          </div>

          {/* Session Metrics */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <Clock className="h-5 w-5 mr-2 text-purple-600" />
              Session Metrics
            </h3>
            <div className="space-y-4">
              <div>
                <div className="text-sm text-gray-600">Avg Session Duration</div>
                <div className="text-xl font-bold text-gray-900">
                  {analyticsData.avg_session_duration || 0} min
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-600">Pages per Session</div>
                <div className="text-xl font-bold text-gray-900">
                  {analyticsData.total_sessions > 0 
                    ? (analyticsData.total_page_views / analyticsData.total_sessions).toFixed(1)
                    : 0
                  }
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Top Pages */}
      {analyticsData?.top_pages && analyticsData.top_pages.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <BarChart3 className="h-5 w-5 mr-2 text-indigo-600" />
            Top Pages
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-2 text-sm font-medium text-gray-600">Page</th>
                  <th className="text-right py-2 text-sm font-medium text-gray-600">Views</th>
                  <th className="text-right py-2 text-sm font-medium text-gray-600">Unique Users</th>
                </tr>
              </thead>
              <tbody>
                {analyticsData.top_pages.map((page, index) => (
                  <tr key={index} className="border-b border-gray-100">
                    <td className="py-2 text-sm text-gray-900 truncate max-w-xs">
                      {page.page || 'Unknown'}
                    </td>
                    <td className="text-right py-2 text-sm font-medium text-gray-900">
                      {page.views}
                    </td>
                    <td className="text-right py-2 text-sm text-gray-600">
                      {page.unique_users}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default AnalyticsDashboard;