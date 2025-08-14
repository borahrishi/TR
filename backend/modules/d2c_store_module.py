"""
D2C Store Module
Modular implementation of e-commerce functionality
"""

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime, timezone
import uuid

from module_system import BaseModule, WebsiteTemplate, Module, ModuleType, ModuleStatus
from analytics import track_user_event, EventType

class D2CStoreModule(BaseModule):
    """D2C E-commerce store module"""
    
    def get_module_info(self) -> Module:
        return Module(
            id="d2c_store",
            name="D2C E-commerce Store",
            version="1.0.0",
            type=ModuleType.WEBSITE,
            status=ModuleStatus.ACTIVE,
            dependencies=["analytics", "payment_processing", "product_management"],
            config_schema={
                "store_name": {"type": "string", "default": "Heritage Craft Co."},
                "currency": {"type": "string", "default": "USD"},
                "payment_methods": {"type": "array", "default": ["stripe"]},
                "shipping_enabled": {"type": "boolean", "default": True},
                "inventory_tracking": {"type": "boolean", "default": True},
                "reviews_enabled": {"type": "boolean", "default": True}
            },
            api_endpoints=[
                "/api/d2c/products", 
                "/api/d2c/cart", 
                "/api/d2c/checkout",
                "/api/d2c/orders",
                "/api/d2c/reviews"
            ],
            frontend_routes=["/store", "/store/product/*", "/store/cart", "/store/checkout"],
            database_collections=["products", "orders", "cart_sessions", "product_reviews"]
        )
    
    def setup_routes(self):
        """Setup API routes for D2C store"""
        
        @self.router.get("/d2c/products")
        async def get_products(category: str = None, search: str = None):
            """Get products for D2C store"""
            try:
                # This would use the global database connection
                # Filter by website/store identifier
                query_filter = {"website": "d2c_store"}
                
                if category and category != "all":
                    query_filter["category"] = category
                
                # Return mock data for now
                return {
                    "data": [
                        {
                            "id": "prod_1",
                            "name": "Handwoven Scarf",
                            "price": 89.99,
                            "category": "textiles",
                            "website": "d2c_store"
                        }
                    ]
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to fetch products: {str(e)}")
        
        @self.router.post("/d2c/cart/add")
        async def add_to_cart(cart_data: dict, request: Request):
            """Add item to cart"""
            try:
                # Track analytics
                await track_user_event(
                    event_type=EventType.ADD_TO_CART,
                    properties={
                        "website": "d2c_store",
                        "product_id": cart_data.get("product_id"),
                        "quantity": cart_data.get("quantity", 1)
                    },
                    request=request
                )
                
                return {"message": "Item added to cart", "cart_id": str(uuid.uuid4())}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to add to cart: {str(e)}")
        
        @self.router.post("/d2c/checkout")
        async def initiate_checkout(checkout_data: dict, request: Request):
            """Initiate checkout process"""
            try:
                # Track analytics
                await track_user_event(
                    event_type=EventType.CHECKOUT_INITIATED,
                    properties={
                        "website": "d2c_store",
                        "cart_value": checkout_data.get("total", 0),
                        "items_count": len(checkout_data.get("items", []))
                    },
                    request=request
                )
                
                return {"message": "Checkout initiated", "checkout_id": str(uuid.uuid4())}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to initiate checkout: {str(e)}")
        
        @self.router.get("/d2c/config")
        async def get_store_config():
            """Get D2C store configuration"""
            return {
                "website": "d2c_store",
                "config": self.config,
                "branding": {
                    "store_name": self.config.get("store_name", "Heritage Craft Co."),
                    "currency": self.config.get("currency", "USD"),
                    "features": {
                        "reviews_enabled": self.config.get("reviews_enabled", True),
                        "shipping_enabled": self.config.get("shipping_enabled", True),
                        "inventory_tracking": self.config.get("inventory_tracking", True)
                    }
                }
            }
    
    async def initialize(self, database):
        """Initialize D2C store module"""
        self.database = database
        # Setup store-specific collections and indexes
        print("D2C Store module initialized")
    
    async def activate(self) -> bool:
        """Activate D2C store module"""
        return True
    
    async def deactivate(self) -> bool:
        """Deactivate D2C store module"""
        return True

class D2CStoreTemplate(WebsiteTemplate):
    """Template for D2C e-commerce stores"""
    
    def get_template_info(self) -> Dict[str, Any]:
        return {
            "id": "d2c_store_template",
            "name": "D2C E-commerce Store",
            "description": "Complete e-commerce template with product catalog, cart, and checkout",
            "category": "ecommerce",
            "preview_image": "/images/templates/d2c-store-preview.jpg"
        }
    
    def get_default_pages(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": str(uuid.uuid4()),
                "slug": "homepage",
                "title": "Store Homepage",
                "meta_description": "Discover authentic handcrafted treasures from skilled artisans",
                "status": "published",
                "components": [
                    {
                        "id": str(uuid.uuid4()),
                        "type": "hero_section",
                        "title": "Store Hero",
                        "content": {
                            "headline": "Authentic Heritage Crafts",
                            "subheadline": "Discover unique handcrafted treasures from skilled artisans worldwide",
                            "cta_text": "Shop Collection",
                            "cta_link": "#products",
                            "background_image": "/images/artisan-workshop.jpg"
                        },
                        "order": 1
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "type": "product_showcase",
                        "title": "Featured Products",
                        "content": {
                            "title": "Featured Collection",
                            "subtitle": "Handpicked treasures from our artisan partners",
                            "products_count": 8
                        },
                        "order": 2
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "type": "feature_grid",
                        "title": "Store Features",
                        "content": {
                            "title": "Why Choose Us",
                            "features": [
                                {
                                    "icon": "🚚",
                                    "title": "Free Shipping",
                                    "description": "Free worldwide shipping on orders over $100"
                                },
                                {
                                    "icon": "💝",
                                    "title": "Ethically Sourced",
                                    "description": "Every product supports artisan communities"
                                },
                                {
                                    "icon": "🔒",
                                    "title": "Secure Payment",
                                    "description": "SSL encrypted checkout with multiple payment options"
                                }
                            ]
                        },
                        "order": 3
                    }
                ],
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "slug": "products",
                "title": "Products",
                "meta_description": "Browse our complete collection of authentic heritage crafts",
                "status": "published",
                "components": [
                    {
                        "id": str(uuid.uuid4()),
                        "type": "product_showcase",
                        "title": "All Products",
                        "content": {
                            "title": "Our Complete Collection",
                            "show_filters": True,
                            "show_search": True,
                            "products_per_page": 24
                        },
                        "order": 1
                    }
                ],
                "created_at": datetime.now(timezone.utc)
            }
        ]
    
    def get_required_modules(self) -> List[str]:
        return ["d2c_store", "analytics", "payment_processing", "product_management"]