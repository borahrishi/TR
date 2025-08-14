import React, { useState, useContext, createContext, useEffect } from 'react';
import { Globe, ChevronDown } from 'lucide-react';

// Currency Context
const CurrencyContext = createContext();

export const useCurrency = () => {
  const context = useContext(CurrencyContext);
  if (!context) {
    throw new Error('useCurrency must be used within CurrencyProvider');
  }
  return context;
};

export const CurrencyProvider = ({ children }) => {
  const [currentCurrency, setCurrentCurrency] = useState('USD');
  const [exchangeRates, setExchangeRates] = useState({});
  const [currencies, setCurrencies] = useState([]);

  // Available currencies
  const availableCurrencies = [
    { code: 'USD', name: 'US Dollar', symbol: '$' },
    { code: 'EUR', name: 'Euro', symbol: '€' },
    { code: 'GBP', name: 'British Pound', symbol: '£' },
    { code: 'INR', name: 'Indian Rupee', symbol: '₹' },
    { code: 'JPY', name: 'Japanese Yen', symbol: '¥' },
    { code: 'CAD', name: 'Canadian Dollar', symbol: 'C$' },
    { code: 'AUD', name: 'Australian Dollar', symbol: 'A$' },
    { code: 'CNY', name: 'Chinese Yuan', symbol: '¥' },
    { code: 'SEK', name: 'Swedish Krona', symbol: 'kr' },
    { code: 'NOK', name: 'Norwegian Krone', symbol: 'kr' }
  ];

  // Mock exchange rates - in production, fetch from API
  const mockExchangeRates = {
    USD: 1.0,
    EUR: 0.85,
    GBP: 0.73,
    INR: 83.12,
    JPY: 149.34,
    CAD: 1.25,
    AUD: 1.42,
    CNY: 7.09,
    SEK: 10.12,
    NOK: 10.87
  };

  useEffect(() => {
    // Load saved currency from localStorage
    const savedCurrency = localStorage.getItem('selectedCurrency');
    if (savedCurrency && availableCurrencies.find(c => c.code === savedCurrency)) {
      setCurrentCurrency(savedCurrency);
    } else {
      // Detect user's country and set default currency
      detectUserCurrency();
    }

    // Load exchange rates
    setExchangeRates(mockExchangeRates);
    setCurrencies(availableCurrencies);
  }, []);

  const detectUserCurrency = async () => {
    try {
      // Use a geolocation service to detect user's country
      // For demo, we'll use a simple approach
      const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
      const currencyMap = {
        'Europe': 'EUR',
        'America/New_York': 'USD',
        'America/Toronto': 'CAD',
        'Asia/Kolkata': 'INR',
        'Asia/Tokyo': 'JPY',
        'Australia': 'AUD'
      };
      
      const detectedCurrency = Object.keys(currencyMap).find(key => 
        timezone.includes(key)
      );
      
      if (detectedCurrency) {
        setCurrentCurrency(currencyMap[detectedCurrency]);
      }
    } catch (error) {
      console.log('Could not detect user currency, using USD');
    }
  };

  const changeCurrency = (currencyCode) => {
    setCurrentCurrency(currencyCode);
    localStorage.setItem('selectedCurrency', currencyCode);
  };

  const convertPrice = (price, fromCurrency = 'USD', toCurrency = null) => {
    const targetCurrency = toCurrency || currentCurrency;
    
    if (fromCurrency === targetCurrency) {
      return price;
    }

    // Convert to USD first, then to target currency
    const usdPrice = price / (exchangeRates[fromCurrency] || 1);
    const convertedPrice = usdPrice * (exchangeRates[targetCurrency] || 1);
    
    return convertedPrice;
  };

  const formatPrice = (price, currencyCode = null) => {
    const currency = currencyCode || currentCurrency;
    const currencyInfo = currencies.find(c => c.code === currency);
    
    if (!currencyInfo) {
      return `$${price.toFixed(2)}`;
    }

    // Format based on currency conventions
    const formatOptions = {
      USD: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      EUR: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      GBP: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      INR: { minimumFractionDigits: 0, maximumFractionDigits: 0 },
      JPY: { minimumFractionDigits: 0, maximumFractionDigits: 0 },
      CAD: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      AUD: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      CNY: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      SEK: { minimumFractionDigits: 2, maximumFractionDigits: 2 },
      NOK: { minimumFractionDigits: 2, maximumFractionDigits: 2 }
    };

    const options = formatOptions[currency] || { minimumFractionDigits: 2, maximumFractionDigits: 2 };
    const formattedAmount = price.toLocaleString('en-US', options);
    
    return `${currencyInfo.symbol}${formattedAmount}`;
  };

  const getPriceWithCurrency = (basePrice, baseCurrency = 'USD') => {
    const convertedPrice = convertPrice(basePrice, baseCurrency);
    return {
      amount: convertedPrice,
      formatted: formatPrice(convertedPrice),
      currency: currentCurrency
    };
  };

  const value = {
    currentCurrency,
    currencies,
    exchangeRates,
    changeCurrency,
    convertPrice,
    formatPrice,
    getPriceWithCurrency
  };

  return (
    <CurrencyContext.Provider value={value}>
      {children}
    </CurrencyContext.Provider>
  );
};

// Currency Selector Component
export const CurrencySelector = ({ className = "" }) => {
  const { currentCurrency, currencies, changeCurrency } = useCurrency();
  const [isOpen, setIsOpen] = useState(false);

  const currentCurrencyInfo = currencies.find(c => c.code === currentCurrency);

  return (
    <div className={`relative ${className}`}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
      >
        <Globe className="h-4 w-4 text-gray-500" />
        <span className="text-sm font-medium">
          {currentCurrencyInfo ? currentCurrencyInfo.code : 'USD'}
        </span>
        <ChevronDown className="h-4 w-4 text-gray-400" />
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-64 bg-white border border-gray-200 rounded-lg shadow-lg z-50">
          <div className="p-2 border-b border-gray-100">
            <h3 className="text-sm font-semibold text-gray-900">Select Currency</h3>
          </div>
          <div className="max-h-64 overflow-y-auto">
            {currencies.map((currency) => (
              <button
                key={currency.code}
                onClick={() => {
                  changeCurrency(currency.code);
                  setIsOpen(false);
                }}
                className={`w-full flex items-center justify-between px-4 py-3 text-left hover:bg-gray-50 transition-colors ${
                  currentCurrency === currency.code ? 'bg-emerald-50 text-emerald-700' : 'text-gray-700'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <span className="font-mono text-lg">{currency.symbol}</span>
                  <div>
                    <div className="font-medium">{currency.code}</div>
                    <div className="text-sm text-gray-500">{currency.name}</div>
                  </div>
                </div>
                {currentCurrency === currency.code && (
                  <div className="w-2 h-2 bg-emerald-600 rounded-full" />
                )}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

// Price Display Component
export const PriceDisplay = ({ 
  price, 
  originalPrice = null, 
  currency = 'USD',
  className = "",
  showCurrency = true 
}) => {
  const { getPriceWithCurrency } = useCurrency();
  
  const displayPrice = getPriceWithCurrency(price, currency);
  const displayOriginalPrice = originalPrice ? getPriceWithCurrency(originalPrice, currency) : null;

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <span className="text-2xl font-bold text-emerald-600">
        {showCurrency ? displayPrice.formatted : displayPrice.amount.toFixed(2)}
      </span>
      {displayOriginalPrice && (
        <>
          <span className="text-gray-400 line-through">
            {showCurrency ? displayOriginalPrice.formatted : displayOriginalPrice.amount.toFixed(2)}
          </span>
          <span className="bg-red-100 text-red-800 text-sm px-2 py-1 rounded-full font-medium">
            {Math.round((1 - price / originalPrice) * 100)}% OFF
          </span>
        </>
      )}
    </div>
  );
};

// Currency Conversion Hook
export const usePriceConversion = () => {
  const { convertPrice, formatPrice, currentCurrency } = useCurrency();

  const convertAndFormat = (price, fromCurrency = 'USD') => {
    const convertedPrice = convertPrice(price, fromCurrency);
    return formatPrice(convertedPrice);
  };

  return {
    convertPrice,
    formatPrice,
    convertAndFormat,
    currentCurrency
  };
};