import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, TrendingDown, DollarSign, Users, ShoppingCart, 
  Package, Eye, Calendar, BarChart3, PieChart, Activity,
  Globe, Filter, Download, RefreshCw, ArrowUp, ArrowDown
} from 'lucide-react';

export const AdvancedAnalyticsDashboard = () => {
  const [timeRange, setTimeRange] = useState('30d');
  const [selectedMetrics, setSelectedMetrics] = useState(['revenue', 'orders', 'customers']);
  const [analytics, setAnalytics] = useState({});
  const [loading, setLoading] = useState(false);

  // Mock analytics data
  const mockAnalytics = {
    overview: {
      revenue: { value: 125678, change: 12.5, trend: 'up' },
      orders: { value: 2843, change: 8.3, trend: 'up' },
      customers: { value: 1567, change: 15.2, trend: 'up' },
      conversion_rate: { value: 3.2, change: -0.5, trend: 'down' },
      avg_order_value: { value: 234.56, change: 5.8, trend: 'up' },
      customer_lifetime_value: { value: 892.34, change: 11.2, trend: 'up' }
    },
    revenue_breakdown: {
      by_category: [
        { name: 'Jewelry', value: 45678, percentage: 36.3 },
        { name: 'Textiles', value: 34567, percentage: 27.5 },
        { name: 'Handicrafts', value: 28900, percentage: 23.0 },
        { name: 'Home Decor', value: 16533, percentage: 13.2 }
      ],
      by_region: [
        { name: 'North America', value: 67890, percentage: 54.0 },
        { name: 'Europe', value: 32456, percentage: 25.8 },
        { name: 'Asia Pacific', value: 19872, percentage: 15.8 },
        { name: 'Others', value: 5460, percentage: 4.4 }
      ]
    },
    customer_analytics: {
      new_vs_returning: [
        { name: 'New Customers', value: 892, percentage: 56.9 },
        { name: 'Returning Customers', value: 675, percentage: 43.1 }
      ],
      customer_segments: [
        { name: 'VIP (Platinum)', value: 89, ltv: 2340, orders: 12 },
        { name: 'Loyal (Gold)', value: 234, ltv: 1450, orders: 8 },
        { name: 'Regular (Silver)', value: 567, ltv: 680, orders: 4 },
        { name: 'New (Bronze)', value: 677, ltv: 245, orders: 2 }
      ],
      cohort_analysis: [
        { month: 'Jan', retention: [100, 85, 72, 65, 58, 52] },
        { month: 'Feb', retention: [100, 87, 75, 68, 61] },
        { month: 'Mar', retention: [100, 89, 78, 71] },
        { month: 'Apr', retention: [100, 91, 80] },
        { month: 'May', retention: [100, 88] },
        { month: 'Jun', retention: [100] }
      ]
    },
    product_analytics: {
      top_products: [
        { name: 'Royal Heritage Ring', revenue: 23456, units: 89, conversion: 4.2 },
        { name: 'Vintage Kazak Rug', revenue: 19872, units: 45, conversion: 3.8 },
        { name: 'Artisan Necklace', revenue: 18934, units: 156, conversion: 5.1 },
        { name: 'Heritage Tapestry', revenue: 15678, units: 67, conversion: 3.5 }
      ],
      category_performance: [
        { category: 'Jewelry', views: 45678, cart_adds: 2341, purchases: 892, conversion: 1.95 },
        { category: 'Textiles', views: 38902, cart_adds: 1956, purchases: 675, conversion: 1.73 },
        { category: 'Handicrafts', views: 32145, cart_adds: 1634, purchases: 534, conversion: 1.66 }
      ]
    },
    marketing_analytics: {
      acquisition_channels: [
        { channel: 'Organic Search', visitors: 12456, conversions: 892, cost: 0, roi: '∞' },
        { channel: 'Social Media', visitors: 8934, conversions: 567, cost: 2500, roi: 245 },
        { channel: 'Email Marketing', visitors: 6543, conversions: 453, cost: 800, roi: 312 },
        { channel: 'Paid Search', visitors: 5432, conversions: 398, cost: 3200, roi: 156 },
        { channel: 'Direct', visitors: 4321, conversions: 321, cost: 0, roi: '∞' }
      ],
      campaign_performance: [
        { name: 'Heritage Holiday Sale', impressions: 125000, clicks: 3456, conversions: 234, spend: 5600 },
        { name: 'Artisan Spotlight', impressions: 89000, clicks: 2341, conversions: 189, spend: 3400 },
        { name: 'New Collection Launch', impressions: 67000, clicks: 1987, conversions: 156, spend: 4200 }
      ]
    },
    geographic_data: [
      { country: 'United States', orders: 1456, revenue: 67890 },
      { country: 'Canada', orders: 234, revenue: 12456 },
      { country: 'United Kingdom', orders: 189, revenue: 15678 },
      { country: 'Germany', orders: 156, revenue: 11234 },
      { country: 'Australia', orders: 123, revenue: 9876 }
    ],
    time_series: {
      daily_revenue: [
        { date: '2024-01-01', value: 2340 },
        { date: '2024-01-02', value: 2890 },
        { date: '2024-01-03', value: 3456 },
        { date: '2024-01-04', value: 2987 },
        { date: '2024-01-05', value: 3678 },
        { date: '2024-01-06', value: 4123 },
        { date: '2024-01-07', value: 3789 }
      ],
      hourly_traffic: [
        { hour: 0, visitors: 234 }, { hour: 1, visitors: 189 }, { hour: 2, visitors: 156 },
        { hour: 3, visitors: 123 }, { hour: 4, visitors: 145 }, { hour: 5, visitors: 178 },
        { hour: 6, visitors: 267 }, { hour: 7, visitors: 356 }, { hour: 8, visitors: 489 },
        { hour: 9, visitors: 678 }, { hour: 10, visitors: 789 }, { hour: 11, visitors: 892 },
        { hour: 12, visitors: 945 }, { hour: 13, visitors: 834 }, { hour: 14, visitors: 756 },
        { hour: 15, visitors: 689 }, { hour: 16, visitors: 612 }, { hour: 17, visitors: 567 },
        { hour: 18, visitors: 678 }, { hour: 19, visitors: 734 }, { hour: 20, visitors: 689 },
        { hour: 21, visitors: 612 }, { hour: 22, visitors: 456 }, { hour: 23, visitors: 334 }
      ]
    }
  };

  useEffect(() => {
    setAnalytics(mockAnalytics);
  }, []);

  const MetricCard = ({ title, value, change, trend, icon: Icon, formatter = (v) => v }) => (
    <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{formatter(value)}</p>
          <div className="flex items-center mt-2">
            {trend === 'up' ? (
              <ArrowUp className="h-4 w-4 text-green-500 mr-1" />
            ) : (
              <ArrowDown className="h-4 w-4 text-red-500 mr-1" />
            )}
            <span className={`text-sm font-medium ${
              trend === 'up' ? 'text-green-600' : 'text-red-600'
            }`}>
              {Math.abs(change)}%
            </span>
            <span className="text-sm text-gray-500 ml-1">vs last period</span>
          </div>
        </div>
        <div className="ml-4">
          <div className="p-3 bg-emerald-100 rounded-lg">
            <Icon className="h-6 w-6 text-emerald-600" />
          </div>
        </div>
      </div>
    </div>
  );

  const formatCurrency = (value) => `$${value.toLocaleString()}`;
  const formatNumber = (value) => value.toLocaleString();
  const formatPercentage = (value) => `${value}%`;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
          <p className="text-gray-600 mt-1">Comprehensive insights into your D2C performance</p>
        </div>
        <div className="flex items-center space-x-4">
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-emerald-500"
          >
            <option value="7d">Last 7 days</option>
            <option value="30d">Last 30 days</option>
            <option value="90d">Last 90 days</option>
            <option value="1y">Last year</option>
          </select>
          <button className="flex items-center space-x-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700">
            <Download className="h-4 w-4" />
            <span>Export</span>
          </button>
          <button 
            onClick={() => setLoading(true)}
            className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        <MetricCard
          title="Total Revenue"
          value={analytics.overview?.revenue?.value || 0}
          change={analytics.overview?.revenue?.change || 0}
          trend={analytics.overview?.revenue?.trend || 'up'}
          icon={DollarSign}
          formatter={formatCurrency}
        />
        <MetricCard
          title="Total Orders"
          value={analytics.overview?.orders?.value || 0}
          change={analytics.overview?.orders?.change || 0}
          trend={analytics.overview?.orders?.trend || 'up'}
          icon={ShoppingCart}
          formatter={formatNumber}
        />
        <MetricCard
          title="New Customers"
          value={analytics.overview?.customers?.value || 0}
          change={analytics.overview?.customers?.change || 0}
          trend={analytics.overview?.customers?.trend || 'up'}
          icon={Users}
          formatter={formatNumber}
        />
        <MetricCard
          title="Conversion Rate"
          value={analytics.overview?.conversion_rate?.value || 0}
          change={analytics.overview?.conversion_rate?.change || 0}
          trend={analytics.overview?.conversion_rate?.trend || 'down'}
          icon={Activity}
          formatter={formatPercentage}
        />
        <MetricCard
          title="Avg Order Value"
          value={analytics.overview?.avg_order_value?.value || 0}
          change={analytics.overview?.avg_order_value?.change || 0}
          trend={analytics.overview?.avg_order_value?.trend || 'up'}
          icon={TrendingUp}
          formatter={formatCurrency}
        />
        <MetricCard
          title="Customer LTV"
          value={analytics.overview?.customer_lifetime_value?.value || 0}
          change={analytics.overview?.customer_lifetime_value?.change || 0}
          trend={analytics.overview?.customer_lifetime_value?.trend || 'up'}
          icon={TrendingUp}
          formatter={formatCurrency}
        />
      </div>

      {/* Revenue Breakdown */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Revenue by Category</h3>
          <div className="space-y-4">
            {analytics.revenue_breakdown?.by_category?.map((item, index) => (
              <div key={index} className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-emerald-500 rounded-full" style={{
                    backgroundColor: `hsl(${140 + index * 40}, 70%, 50%)`
                  }}></div>
                  <span className="text-sm font-medium text-gray-900">{item.name}</span>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-900">{formatCurrency(item.value)}</p>
                  <p className="text-xs text-gray-500">{item.percentage}%</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Revenue by Region</h3>
          <div className="space-y-4">
            {analytics.revenue_breakdown?.by_region?.map((item, index) => (
              <div key={index} className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <Globe className="h-4 w-4 text-blue-500" />
                  <span className="text-sm font-medium text-gray-900">{item.name}</span>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-900">{formatCurrency(item.value)}</p>
                  <p className="text-xs text-gray-500">{item.percentage}%</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Customer Analytics */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Customer Segments</h3>
          <div className="space-y-3">
            {analytics.customer_analytics?.customer_segments?.map((segment, index) => (
              <div key={index} className="p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-gray-900">{segment.name}</span>
                  <span className="text-sm text-gray-600">{segment.value} customers</span>
                </div>
                <div className="grid grid-cols-2 gap-4 text-xs">
                  <div>
                    <p className="text-gray-500">Avg LTV</p>
                    <p className="font-medium">{formatCurrency(segment.ltv)}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Avg Orders</p>
                    <p className="font-medium">{segment.orders}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Products</h3>
          <div className="space-y-3">
            {analytics.product_analytics?.top_products?.map((product, index) => (
              <div key={index} className="flex items-center justify-between p-3 hover:bg-gray-50 rounded-lg">
                <div className="flex-1">
                  <h4 className="text-sm font-medium text-gray-900">{product.name}</h4>
                  <p className="text-xs text-gray-500">{product.units} units sold</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-emerald-600">{formatCurrency(product.revenue)}</p>
                  <p className="text-xs text-gray-500">{product.conversion}% conv.</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Acquisition Channels</h3>
          <div className="space-y-3">
            {analytics.marketing_analytics?.acquisition_channels?.slice(0, 5).map((channel, index) => (
              <div key={index} className="flex items-center justify-between p-3 hover:bg-gray-50 rounded-lg">
                <div className="flex-1">
                  <h4 className="text-sm font-medium text-gray-900">{channel.channel}</h4>
                  <p className="text-xs text-gray-500">{channel.visitors} visitors</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-emerald-600">{channel.conversions}</p>
                  <p className="text-xs text-gray-500">
                    {typeof channel.roi === 'number' ? `${channel.roi}% ROI` : channel.roi}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Geographic Performance */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Geographic Performance</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 text-sm font-medium text-gray-500">Country</th>
                <th className="text-right py-3 text-sm font-medium text-gray-500">Orders</th>
                <th className="text-right py-3 text-sm font-medium text-gray-500">Revenue</th>
                <th className="text-right py-3 text-sm font-medium text-gray-500">AOV</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {analytics.geographic_data?.map((country, index) => (
                <tr key={index} className="hover:bg-gray-50">
                  <td className="py-3 text-sm font-medium text-gray-900">{country.country}</td>
                  <td className="py-3 text-sm text-gray-600 text-right">{country.orders}</td>
                  <td className="py-3 text-sm text-gray-600 text-right">{formatCurrency(country.revenue)}</td>
                  <td className="py-3 text-sm text-gray-600 text-right">
                    {formatCurrency(Math.round(country.revenue / country.orders))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Traffic Analytics */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Hourly Traffic Pattern</h3>
        <div className="h-64 bg-gray-50 rounded-lg flex items-end justify-center p-4">
          <div className="flex items-end space-x-1 h-full w-full">
            {analytics.time_series?.hourly_traffic?.map((data, index) => (
              <div
                key={index}
                className="bg-emerald-500 rounded-t flex-1 opacity-70 hover:opacity-100 transition-opacity"
                style={{
                  height: `${(data.visitors / 1000) * 100}%`,
                  minHeight: '2px'
                }}
                title={`${data.hour}:00 - ${data.visitors} visitors`}
              />
            ))}
          </div>
        </div>
        <div className="flex justify-between text-xs text-gray-500 mt-2">
          <span>12 AM</span>
          <span>6 AM</span>
          <span>12 PM</span>
          <span>6 PM</span>
          <span>11 PM</span>
        </div>
      </div>
    </div>
  );
};