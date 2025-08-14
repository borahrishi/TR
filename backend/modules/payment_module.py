"""
Payment Processing Module
Modular payment system supporting multiple gateways
"""

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime, timezone
import uuid

from module_system import FeatureModule, Module, ModuleType, ModuleStatus
from analytics import track_user_event, track_business_event, EventType

class PaymentModule(FeatureModule):
    """Payment processing feature module"""
    
    def get_module_info(self) -> Module:
        return Module(
            id="payment_processing",
            name="Payment Processing",
            version="1.0.0",
            type=ModuleType.PAYMENT,
            status=ModuleStatus.ACTIVE,
            dependencies=["analytics"],
            config_schema={
                "default_currency": {"type": "string", "default": "USD"},
                "supported_currencies": {"type": "array", "default": ["USD", "EUR", "GBP"]},
                "stripe_enabled": {"type": "boolean", "default": True},
                "paypal_enabled": {"type": "boolean", "default": False},
                "razorpay_enabled": {"type": "boolean", "default": False},
                "test_mode": {"type": "boolean", "default": True}
            },
            api_endpoints=[
                "/api/payments/v1/checkout/session",
                "/api/payments/v1/checkout/status",
                "/api/payments/v1/webhook/stripe",
                "/api/payments/v1/gateways"
            ],
            database_collections=["payment_transactions", "payment_gateways"]
        )
    
    def setup_routes(self):
        """Setup payment processing routes"""
        
        @self.router.get("/payments/v1/gateways")
        async def get_payment_gateways():
            """Get available payment gateways"""
            return {
                "gateways": [
                    {
                        "id": "stripe",
                        "name": "Stripe",
                        "enabled": self.config.get("stripe_enabled", True),
                        "supports": ["cards", "wallets", "bank_transfers"]
                    },
                    {
                        "id": "paypal",
                        "name": "PayPal",
                        "enabled": self.config.get("paypal_enabled", False),
                        "supports": ["paypal", "cards"]
                    },
                    {
                        "id": "razorpay",
                        "name": "Razorpay",
                        "enabled": self.config.get("razorpay_enabled", False),
                        "supports": ["cards", "upi", "wallets", "bank_transfers"]
                    }
                ],
                "default_currency": self.config.get("default_currency", "USD"),
                "supported_currencies": self.config.get("supported_currencies", ["USD", "EUR", "GBP"])
            }
        
        @self.router.post("/payments/v1/process")
        async def process_payment(payment_data: dict, request: Request):
            """Process payment through configured gateway"""
            try:
                gateway = payment_data.get("gateway", "stripe")
                amount = payment_data.get("amount", 0)
                currency = payment_data.get("currency", "USD")
                
                # Create payment transaction record
                transaction_id = str(uuid.uuid4())
                transaction = {
                    "id": transaction_id,
                    "gateway": gateway,
                    "amount": amount,
                    "currency": currency,
                    "status": "processing",
                    "website": payment_data.get("website"),
                    "user_id": payment_data.get("user_id"),
                    "metadata": payment_data.get("metadata", {}),
                    "created_at": datetime.now(timezone.utc)
                }
                
                # Save to database (using injected database connection)
                # await self.database.payment_transactions.insert_one(transaction)
                
                # Track analytics
                await track_user_event(
                    event_type=EventType.PAYMENT_INITIATED,
                    properties={
                        "gateway": gateway,
                        "amount": amount,
                        "currency": currency,
                        "website": payment_data.get("website")
                    },
                    request=request
                )
                
                # Process based on gateway
                if gateway == "stripe":
                    # Use existing Stripe integration
                    result = await self._process_stripe_payment(payment_data)
                elif gateway == "paypal":
                    result = await self._process_paypal_payment(payment_data)
                else:
                    raise HTTPException(status_code=400, detail="Unsupported payment gateway")
                
                return result
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Payment processing failed: {str(e)}")
        
        @self.router.get("/payments/v1/config/{website_id}")
        async def get_payment_config(website_id: str):
            """Get payment configuration for specific website"""
            return {
                "website_id": website_id,
                "config": self.config,
                "available_gateways": ["stripe", "paypal", "razorpay"],
                "enabled_gateways": [
                    gateway for gateway, enabled in [
                        ("stripe", self.config.get("stripe_enabled", True)),
                        ("paypal", self.config.get("paypal_enabled", False)),
                        ("razorpay", self.config.get("razorpay_enabled", False))
                    ] if enabled
                ]
            }
    
    async def _process_stripe_payment(self, payment_data: dict) -> dict:
        """Process Stripe payment"""
        # This would integrate with the existing Stripe code
        return {"status": "success", "gateway": "stripe"}
    
    async def _process_paypal_payment(self, payment_data: dict) -> dict:
        """Process PayPal payment"""
        # Future PayPal integration
        return {"status": "success", "gateway": "paypal"}
    
    def get_frontend_components(self) -> List[Dict[str, Any]]:
        """Return frontend components for payment module"""
        return [
            {
                "id": "payment_gateway_selector",
                "name": "Payment Gateway Selector",
                "description": "Component to select payment method",
                "props": ["gateways", "default_gateway", "currency"]
            },
            {
                "id": "payment_form",
                "name": "Payment Form",
                "description": "Secure payment form component",
                "props": ["gateway", "amount", "currency", "metadata"]
            },
            {
                "id": "payment_status",
                "name": "Payment Status",
                "description": "Component to display payment status",
                "props": ["transaction_id", "status", "amount"]
            }
        ]
    
    async def initialize(self, database):
        """Initialize payment module"""
        self.database = database
        # Setup payment-specific collections and indexes
        print("Payment module initialized")
    
    async def activate(self) -> bool:
        """Activate payment module"""
        return True
    
    async def deactivate(self) -> bool:
        """Deactivate payment module"""
        return True