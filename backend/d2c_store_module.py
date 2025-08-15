"""
D2C Store Module (Heritage Craft Co.)
Full e-commerce functionality for direct-to-consumer sales
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid

from module_system import BaseModule, Module, ModuleType, ModuleStatus, WebsiteTemplate

class D2CStoreConfig(BaseModel):
    branding: Dict[str, Any] = {
        "store_name": "Heritage Craft Co.",
        "tagline": "Authentic Heritage Crafts",
        "primary_color": "#10b981",
        "secondary_color": "#064e3b",
        "currency": "USD",
        "currency_symbol": "$",
        "logo_url": "",
        "favicon_url": ""
    }
    features: Dict[str, Any] = {
        "product_catalog": True,
        "shopping_cart": True,
        "user_accounts": True,
        "order_tracking": True,
        "reviews_ratings": True,
        "wishlist": True,
        "loyalty_program": True,
        "multi_payment": True,
        "inventory_management": True
    }
    shipping: Dict[str, Any] = {
        "free_shipping_threshold": 100.0,
        "domestic_shipping": 5.99,
        "international_shipping": 15.99,
        "express_shipping": 12.99
    }
    policies: Dict[str, Any] = {
        "return_window_days": 30,
        "warranty_months": 12,
        "refund_policy": "Full refund within 30 days",
        "shipping_policy": "Ships within 2-3 business days"
    }

class D2CStoreModule(BaseModule):
    """D2C Store module implementation"""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.module_config = D2CStoreConfig(**(config or {}))
    
    def get_module_info(self) -> Module:
        return Module(
            id="d2c_store",
            name="D2C E-commerce Store",
            version="1.0.0",
            type=ModuleType.WEBSITE,
            status=ModuleStatus.ACTIVE,
            dependencies=["analytics", "payment", "content_management"],
            config_schema={
                "branding": {
                    "store_name": "string",
                    "tagline": "string",
                    "primary_color": "string",
                    "currency": "string"
                },
                "features": {
                    "product_catalog": "boolean",
                    "shopping_cart": "boolean",
                    "user_accounts": "boolean",
                    "order_tracking": "boolean"
                },
                "shipping": {
                    "free_shipping_threshold": "number",
                    "domestic_shipping": "number",
                    "international_shipping": "number"
                }
            },
            config_values=self.module_config.model_dump(),
            permissions=[
                "view_products", "add_to_cart", "place_order",
                "view_order_history", "submit_review", "manage_wishlist"
            ],
            api_endpoints=[
                "/api/d2c/config",
                "/api/d2c/products",
                "/api/d2c/categories",
                "/api/d2c/cart",
                "/api/d2c/orders",
                "/api/d2c/reviews"
            ],
            frontend_routes=[
                "/store",
                "/store/products",
                "/store/product/:id",
                "/store/cart",
                "/store/checkout",
                "/store/account",
                "/store/orders"
            ],
            database_collections=[
                "products", "categories", "cart_items", "orders", 
                "reviews", "wishlists", "inventory"
            ]
        )
    
    def setup_routes(self):
        """Setup API routes for D2C Store"""
        
        @self.router.get("/config")
        async def get_d2c_config():
            """Get D2C store configuration"""
            return {
                "branding": self.module_config.branding,
                "features": self.module_config.features,
                "shipping": self.module_config.shipping,
                "policies": self.module_config.policies
            }
        
        @self.router.get("/products")
        async def get_store_products(category: Optional[str] = None, search: Optional[str] = None):
            """Get store products with filtering"""
            try:
                if hasattr(self, 'database') and self.database is not None:
                    # Build query filter
                    query_filter = {}
                    if category and category != "all":
                        query_filter["category"] = category
                    
                    products_cursor = self.database.products.find(query_filter).sort("created_at", -1)
                    products_list = await products_cursor.to_list(length=None)
                    
                    # Convert MongoDB documents and remove _id
                    formatted_products = []
                    for product in products_list:
                        product.pop('_id', None)
                        
                        # Apply search filter if provided
                        if search:
                            search_lower = search.lower()
                            if (search_lower in product.get('name', '').lower() or 
                                search_lower in product.get('description', '').lower()):
                                formatted_products.append(product)
                        else:
                            formatted_products.append(product)
                    
                    return {"data": formatted_products}
                else:
                    # Return sample products for testing
                    return {"data": self.get_sample_products()}
                    
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to fetch products: {str(e)}")
        
        @self.router.get("/categories")
        async def get_store_categories():
            """Get product categories"""
            try:
                if hasattr(self, 'database') and self.database is not None:
                    # Get unique categories from products
                    categories = await self.database.products.distinct("category")
                    return {"data": categories}
                else:
                    return {"data": ["textiles", "jewelry", "ceramics", "home_decor", "art"]}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to fetch categories: {str(e)}")
        
        @self.router.get("/featured")
        async def get_featured_products():
            """Get featured products"""
            try:
                if hasattr(self, 'database') and self.database is not None:
                    # Get products with high ratings or marked as featured
                    products_cursor = self.database.products.find({
                        "$or": [
                            {"rating": {"$gte": 4.5}},
                            {"featured": True}
                        ]
                    }).limit(6)
                    products_list = await products_cursor.to_list(length=6)
                    
                    for product in products_list:
                        product.pop('_id', None)
                    
                    return {"data": products_list}
                else:
                    return {"data": self.get_sample_products()[:3]}
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to fetch featured products: {str(e)}")
    
    def get_sample_products(self):
        """Get sample products for testing"""
        return [
            {
                "id": str(uuid.uuid4()),
                "name": "Handwoven Silk Scarf",
                "category": "textiles",
                "price": 89.0,
                "original_price": 120.0,
                "description": "Exquisite handwoven silk scarf from master artisans",
                "image_url": "https://images.unsplash.com/photo-1578662996442-48f60103fc96",
                "rating": 4.8,
                "reviews": 24,
                "artisan": "Maya Textiles, Rajasthan",
                "in_stock": True,
                "sustainable": True
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Ceramic Tea Set",
                "category": "ceramics",
                "price": 156.0,
                "description": "Traditional ceramic tea set with intricate designs",
                "image_url": "https://images.unsplash.com/photo-1544787219-7f47ccb76574",
                "rating": 4.9,
                "reviews": 18,
                "artisan": "Kumar Pottery, Gujarat",
                "in_stock": True,
                "sustainable": True
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Brass Decorative Bowl",
                "category": "home_decor",
                "price": 67.0,
                "description": "Handcrafted brass bowl with traditional motifs",
                "image_url": "https://images.unsplash.com/photo-1578749556568-bc2c40e68b61",
                "rating": 4.7,
                "reviews": 31,
                "artisan": "Sharma Crafts, Punjab",
                "in_stock": True,
                "sustainable": True
            }
        ]
    
    async def initialize(self, database):
        """Initialize D2C Store module"""
        self.database = database
        
        # Initialize sample products if none exist
        try:
            existing_products = await database.products.find_one()
            if not existing_products:
                sample_products = [
                    {
                        "id": str(uuid.uuid4()),
                        "name": "Handwoven Silk Saree",
                        "category": "textiles",
                        "price": 299.0,
                        "original_price": 399.0,
                        "description": "Exquisite handwoven silk saree crafted by master weavers in rural Bengal. Each piece tells a story of tradition and skill.",
                        "image_url": "https://images.unsplash.com/photo-1593671186131-d58817e7dee0",
                        "rating": 4.8,
                        "reviews": 124,
                        "artisan": "Meera Devi, West Bengal",
                        "in_stock": True,
                        "sustainable": True,
                        "featured": True,
                        "created_at": datetime.now(timezone.utc),
                        "updated_at": datetime.now(timezone.utc)
                    },
                    {
                        "id": str(uuid.uuid4()),
                        "name": "Traditional Gold Necklace",
                        "category": "jewelry",
                        "price": 599.0,
                        "original_price": 799.0,
                        "description": "Authentic gold-plated necklace inspired by traditional Indian designs. Handcrafted with intricate detailing.",
                        "image_url": "https://images.unsplash.com/photo-1616837874254-8d5aaa63e273",
                        "rating": 4.9,
                        "reviews": 89,
                        "artisan": "Rajesh Kumar, Rajasthan",
                        "in_stock": True,
                        "sustainable": True,
                        "featured": True,
                        "created_at": datetime.now(timezone.utc),
                        "updated_at": datetime.now(timezone.utc)
                    }
                ]
                
                await database.products.insert_many(sample_products)
                print("D2C Store sample products initialized")
        except Exception as e:
            print(f"Error initializing D2C store products: {e}")
    
    async def activate(self) -> bool:
        """Activate D2C Store module"""
        print("D2C Store module activated")
        return True
    
    async def deactivate(self) -> bool:
        """Deactivate D2C Store module"""
        print("D2C Store module deactivated")
        return True

class D2CStoreTemplate(WebsiteTemplate):
    """D2C E-commerce store template"""
    
    def get_template_info(self) -> Dict[str, Any]:
        return {
            "id": "d2c_store_template",
            "name": "D2C E-commerce Template",
            "description": "Full-featured e-commerce template for direct-to-consumer brands",
            "version": "1.0.0",
            "author": "Truly Rural Team",
            "category": "e_commerce",
            "features": [
                "Product catalog with categories",
                "Shopping cart and checkout",
                "User accounts and order history",
                "Product reviews and ratings",
                "Wishlist functionality",
                "Loyalty program integration",
                "Multi-payment gateway support",
                "Inventory management",
                "Order tracking",
                "Responsive design"
            ]
        }
    
    def get_default_pages(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": str(uuid.uuid4()),
                "title": "Store Home",
                "slug": "/store",
                "template": "store_homepage",
                "status": "published",
                "content": {
                    "sections": ["hero", "featured_products", "categories", "about", "newsletter"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Products",
                "slug": "/store/products",
                "template": "product_catalog",
                "status": "published",
                "content": {
                    "sections": ["filters", "product_grid", "pagination"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Shopping Cart",
                "slug": "/store/cart",
                "template": "shopping_cart",
                "status": "published",
                "content": {
                    "sections": ["cart_items", "summary", "checkout_button"]
                },
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Checkout",
                "slug": "/store/checkout",
                "template": "checkout",
                "status": "published",
                "content": {
                    "sections": ["shipping_info", "payment_method", "order_summary"]
                },
                "created_at": datetime.now(timezone.utc)
            }
        ]
    
    def get_required_modules(self) -> List[str]:
        return ["analytics", "payment", "content_management"]

# Module instance
d2c_store_module = D2CStoreModule()
d2c_store_template = D2CStoreTemplate()