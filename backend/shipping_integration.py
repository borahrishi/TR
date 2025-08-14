from typing import Dict, List, Optional, Any
import requests
import json
from datetime import datetime, timezone
from pydantic import BaseModel

class ShippingAddress(BaseModel):
    name: str
    company: Optional[str] = None
    street1: str
    street2: Optional[str] = None
    city: str
    state: str
    zip: str
    country: str
    phone: Optional[str] = None

class ShippingItem(BaseModel):
    name: str
    quantity: int
    weight: float  # in pounds
    value: float  # in USD
    sku: Optional[str] = None
    category: Optional[str] = None

class ShippingRate(BaseModel):
    provider: str
    service_name: str
    service_code: str
    estimated_days: str
    price: float
    currency: str = "USD"

class ShippingLabel(BaseModel):
    tracking_number: str
    label_url: str
    estimated_delivery: Optional[str] = None

class ShippingProvider:
    """Base class for shipping providers"""
    def __init__(self, api_key: str, test_mode: bool = True):
        self.api_key = api_key
        self.test_mode = test_mode
    
    async def get_rates(self, from_address: ShippingAddress, to_address: ShippingAddress, 
                       items: List[ShippingItem]) -> List[ShippingRate]:
        raise NotImplementedError
    
    async def create_shipment(self, from_address: ShippingAddress, to_address: ShippingAddress,
                             items: List[ShippingItem], service_code: str) -> ShippingLabel:
        raise NotImplementedError
    
    async def track_shipment(self, tracking_number: str) -> Dict[str, Any]:
        raise NotImplementedError

class FedExProvider(ShippingProvider):
    """FedEx shipping integration"""
    
    def __init__(self, api_key: str, secret_key: str, account_number: str, meter_number: str, test_mode: bool = True):
        super().__init__(api_key, test_mode)
        self.secret_key = secret_key
        self.account_number = account_number
        self.meter_number = meter_number
        self.base_url = "https://apis-sandbox.fedex.com" if test_mode else "https://apis.fedex.com"
    
    async def get_oauth_token(self) -> str:
        """Get OAuth token for FedEx API"""
        url = f"{self.base_url}/oauth/token"
        headers = {
            "Content-Type": "application/x-www-form-urlencoded"
        }
        data = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }
        
        response = requests.post(url, headers=headers, data=data)
        if response.status_code == 200:
            return response.json()["access_token"]
        raise Exception(f"Failed to get FedEx token: {response.text}")
    
    async def get_rates(self, from_address: ShippingAddress, to_address: ShippingAddress, 
                       items: List[ShippingItem]) -> List[ShippingRate]:
        """Get shipping rates from FedEx"""
        token = await self.get_oauth_token()
        
        # Calculate total weight
        total_weight = sum(item.weight for item in items)
        
        url = f"{self.base_url}/rate/v1/rates/quotes"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "accountNumber": {
                "value": self.account_number
            },
            "requestedShipment": {
                "shipper": {
                    "address": {
                        "streetLines": [from_address.street1],
                        "city": from_address.city,
                        "stateOrProvinceCode": from_address.state,
                        "postalCode": from_address.zip,
                        "countryCode": from_address.country
                    }
                },
                "recipient": {
                    "address": {
                        "streetLines": [to_address.street1],
                        "city": to_address.city,
                        "stateOrProvinceCode": to_address.state,
                        "postalCode": to_address.zip,
                        "countryCode": to_address.country
                    }
                },
                "pickupType": "DROPOFF_AT_FEDEX_LOCATION",
                "serviceType": "FEDEX_GROUND",
                "packagingType": "YOUR_PACKAGING",
                "requestedPackageLineItems": [{
                    "weight": {
                        "units": "LB",
                        "value": total_weight
                    }
                }]
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            if response.status_code == 200:
                data = response.json()
                rates = []
                
                for rate in data.get("output", {}).get("rateReplyDetails", []):
                    service_name = rate.get("serviceName", "Unknown")
                    service_code = rate.get("serviceType", "")
                    
                    # Get the rate
                    rate_detail = rate.get("ratedShipmentDetails", [{}])[0]
                    total_charges = rate_detail.get("totalNetCharge", 0)
                    
                    rates.append(ShippingRate(
                        provider="fedex",
                        service_name=service_name,
                        service_code=service_code,
                        estimated_days="1-3 days",  # This should come from API
                        price=float(total_charges),
                        currency="USD"
                    ))
                
                return rates
            else:
                print(f"FedEx rates error: {response.text}")
                return []
        except Exception as e:
            print(f"FedEx rates exception: {e}")
            return []

class UPSProvider(ShippingProvider):
    """UPS shipping integration"""
    
    def __init__(self, api_key: str, username: str, password: str, account_number: str, test_mode: bool = True):
        super().__init__(api_key, test_mode)
        self.username = username
        self.password = password
        self.account_number = account_number
        self.base_url = "https://wwwcie.ups.com" if test_mode else "https://onlinetools.ups.com"
    
    async def get_rates(self, from_address: ShippingAddress, to_address: ShippingAddress, 
                       items: List[ShippingItem]) -> List[ShippingRate]:
        """Get shipping rates from UPS"""
        # Mock implementation - replace with actual UPS API calls
        mock_rates = [
            ShippingRate(
                provider="ups",
                service_name="UPS Ground",
                service_code="03",
                estimated_days="1-5 days",
                price=12.99,
                currency="USD"
            ),
            ShippingRate(
                provider="ups",
                service_name="UPS 2nd Day Air",
                service_code="02",
                estimated_days="2 days",
                price=25.99,
                currency="USD"
            )
        ]
        return mock_rates

class DHLProvider(ShippingProvider):
    """DHL shipping integration for international"""
    
    def __init__(self, api_key: str, secret: str, account_number: str, test_mode: bool = True):
        super().__init__(api_key, test_mode)
        self.secret = secret
        self.account_number = account_number
        self.base_url = "https://express.api.dhl.com" if not test_mode else "https://express.api.dhl.com"
    
    async def get_rates(self, from_address: ShippingAddress, to_address: ShippingAddress, 
                       items: List[ShippingItem]) -> List[ShippingRate]:
        """Get international shipping rates from DHL"""
        # Mock implementation - replace with actual DHL API calls
        if to_address.country != "US":
            mock_rates = [
                ShippingRate(
                    provider="dhl",
                    service_name="DHL Express Worldwide",
                    service_code="P",
                    estimated_days="1-3 days",
                    price=45.99,
                    currency="USD"
                ),
                ShippingRate(
                    provider="dhl",
                    service_name="DHL Economy Select",
                    service_code="W",
                    estimated_days="4-6 days",
                    price=29.99,
                    currency="USD"
                )
            ]
            return mock_rates
        return []

class ShippingService:
    """Main shipping service that aggregates multiple providers"""
    
    def __init__(self):
        self.providers: Dict[str, ShippingProvider] = {}
        self.default_from_address = None
    
    def add_provider(self, name: str, provider: ShippingProvider):
        """Add a shipping provider"""
        self.providers[name] = provider
    
    def set_default_from_address(self, address: ShippingAddress):
        """Set the default shipping origin address"""
        self.default_from_address = address
    
    async def get_all_rates(self, to_address: ShippingAddress, items: List[ShippingItem],
                           from_address: Optional[ShippingAddress] = None) -> List[ShippingRate]:
        """Get rates from all configured providers"""
        origin = from_address or self.default_from_address
        if not origin:
            raise ValueError("No origin address provided")
        
        all_rates = []
        for provider_name, provider in self.providers.items():
            try:
                rates = await provider.get_rates(origin, to_address, items)
                all_rates.extend(rates)
            except Exception as e:
                print(f"Error getting rates from {provider_name}: {e}")
        
        # Sort by price
        return sorted(all_rates, key=lambda x: x.price)
    
    async def create_shipment(self, provider_name: str, to_address: ShippingAddress,
                             items: List[ShippingItem], service_code: str,
                             from_address: Optional[ShippingAddress] = None) -> ShippingLabel:
        """Create a shipment with specific provider"""
        origin = from_address or self.default_from_address
        if not origin:
            raise ValueError("No origin address provided")
        
        if provider_name not in self.providers:
            raise ValueError(f"Provider {provider_name} not configured")
        
        provider = self.providers[provider_name]
        return await provider.create_shipment(origin, to_address, items, service_code)
    
    async def track_shipment(self, provider_name: str, tracking_number: str) -> Dict[str, Any]:
        """Track a shipment with specific provider"""
        if provider_name not in self.providers:
            raise ValueError(f"Provider {provider_name} not configured")
        
        provider = self.providers[provider_name]
        return await provider.track_shipment(tracking_number)

# Global shipping service instance
shipping_service = ShippingService()

# Mock shipping configuration
def configure_shipping_providers():
    """Configure shipping providers with mock credentials"""
    
    # Default warehouse address
    warehouse_address = ShippingAddress(
        name="Heritage Craft Co. Warehouse",
        street1="123 Artisan Way",
        city="New York",
        state="NY",
        zip="10001",
        country="US",
        phone="555-123-4567"
    )
    
    shipping_service.set_default_from_address(warehouse_address)
    
    # Add providers (with mock credentials - replace with real ones)
    if False:  # Set to True when you have real credentials
        fedex = FedExProvider(
            api_key="your_fedex_api_key",
            secret_key="your_fedex_secret",
            account_number="your_account",
            meter_number="your_meter",
            test_mode=True
        )
        shipping_service.add_provider("fedex", fedex)
        
        ups = UPSProvider(
            api_key="your_ups_api_key",
            username="your_ups_username",
            password="your_ups_password",
            account_number="your_ups_account",
            test_mode=True
        )
        shipping_service.add_provider("ups", ups)
        
        dhl = DHLProvider(
            api_key="your_dhl_api_key",
            secret="your_dhl_secret",
            account_number="your_dhl_account",
            test_mode=True
        )
        shipping_service.add_provider("dhl", dhl)

# Mock rate calculator for demonstration
class MockShippingCalculator:
    """Mock shipping calculator for demonstration"""
    
    @staticmethod
    def calculate_shipping_cost(items: List[ShippingItem], to_address: ShippingAddress) -> List[ShippingRate]:
        """Calculate mock shipping rates based on weight and destination"""
        total_weight = sum(item.weight for item in items)
        total_value = sum(item.value for item in items)
        
        # Base rates
        domestic_base = 8.99
        international_base = 25.99
        
        # Weight multiplier
        weight_multiplier = max(1.0, total_weight / 5.0)  # $1 per 5 lbs
        
        rates = []
        
        if to_address.country == "US":
            # Domestic rates
            rates.extend([
                ShippingRate(
                    provider="usps",
                    service_name="USPS Ground Advantage",
                    service_code="ground",
                    estimated_days="3-5 days",
                    price=round(domestic_base * weight_multiplier, 2),
                    currency="USD"
                ),
                ShippingRate(
                    provider="usps",
                    service_name="USPS Priority Mail",
                    service_code="priority",
                    estimated_days="1-3 days",
                    price=round((domestic_base + 5.00) * weight_multiplier, 2),
                    currency="USD"
                ),
                ShippingRate(
                    provider="usps",
                    service_name="USPS Priority Express",
                    service_code="express",
                    estimated_days="1-2 days",
                    price=round((domestic_base + 15.00) * weight_multiplier, 2),
                    currency="USD"
                )
            ])
        else:
            # International rates
            rates.extend([
                ShippingRate(
                    provider="usps",
                    service_name="USPS International Economy",
                    service_code="intl_economy",
                    estimated_days="7-14 days",
                    price=round(international_base * weight_multiplier, 2),
                    currency="USD"
                ),
                ShippingRate(
                    provider="usps",
                    service_name="USPS International Priority",
                    service_code="intl_priority",
                    estimated_days="3-7 days",
                    price=round((international_base + 15.00) * weight_multiplier, 2),
                    currency="USD"
                ),
                ShippingRate(
                    provider="dhl",
                    service_name="DHL Express Worldwide",
                    service_code="dhl_express",
                    estimated_days="1-3 days",
                    price=round((international_base + 25.00) * weight_multiplier, 2),
                    currency="USD"
                )
            ])
        
        # Free shipping for orders over $200
        if total_value >= 200:
            rates.insert(0, ShippingRate(
                provider="heritage_craft",
                service_name="Free Standard Shipping",
                service_code="free_standard",
                estimated_days="5-7 days",
                price=0.00,
                currency="USD"
            ))
        
        return sorted(rates, key=lambda x: x.price)

# Tracking events
TRACKING_EVENTS = {
    "label_created": "Shipping label created",
    "picked_up": "Package picked up by carrier",
    "in_transit": "Package in transit",
    "out_for_delivery": "Out for delivery",
    "delivered": "Package delivered",
    "delivery_attempted": "Delivery attempted",
    "exception": "Shipping exception occurred",
    "returned": "Package returned to sender"
}

class TrackingService:
    """Service for tracking shipments"""
    
    @staticmethod
    def get_mock_tracking_info(tracking_number: str) -> Dict[str, Any]:
        """Generate mock tracking information"""
        import random
        from datetime import timedelta
        
        events = [
            {
                "status": "label_created",
                "description": TRACKING_EVENTS["label_created"],
                "location": "New York, NY",
                "timestamp": (datetime.now(timezone.utc) - timedelta(days=3)).isoformat()
            },
            {
                "status": "picked_up",
                "description": TRACKING_EVENTS["picked_up"],
                "location": "New York, NY",
                "timestamp": (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
            },
            {
                "status": "in_transit",
                "description": TRACKING_EVENTS["in_transit"],
                "location": "Philadelphia, PA",
                "timestamp": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
            }
        ]
        
        # Add final status
        final_statuses = ["out_for_delivery", "delivered", "delivery_attempted"]
        final_status = random.choice(final_statuses)
        
        if final_status == "delivered":
            events.append({
                "status": "delivered",
                "description": TRACKING_EVENTS["delivered"],
                "location": "Customer Address",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        return {
            "tracking_number": tracking_number,
            "status": final_status,
            "estimated_delivery": (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%d"),
            "events": events,
            "carrier": "USPS",
            "service": "Priority Mail"
        }

# Initialize shipping configuration
configure_shipping_providers()