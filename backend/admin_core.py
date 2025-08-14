"""
Enterprise-Grade Admin Core System
Comprehensive admin platform for multi-website management
"""

from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timezone
import uuid
import json
import os
from enum import Enum
from motor.motor_asyncio import AsyncIOMotorClient
import bcrypt
import jwt
from analytics import track_user_event, track_business_event, EventType

# Admin Core Models

class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"
    CUSTOMER_SERVICE = "customer_service"
    MARKETING = "marketing"

class AdminUser(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    role: UserRole
    permissions: List[str] = []
    is_active: bool = True
    last_login: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None
    profile_image: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None

class Permission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    category: str  # user_management, content, products, orders, analytics, settings
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Website(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    domain: str
    type: str  # main_site, d2c_store, client_site
    status: str = "active"  # active, inactive, maintenance
    template_id: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    settings: Dict[str, Any] = {}
    branding: Dict[str, Any] = {}

class ContentBlock(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    website_id: str
    page: str  # homepage, about, contact, product_page
    section: str  # hero, features, testimonials, footer
    type: str  # text, image, video, html, component
    content: Dict[str, Any] = {}
    order: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_by: Optional[str] = None

class ThemeTemplate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    category: str  # d2c_store, corporate, blog, portfolio
    preview_image: str
    is_premium: bool = False
    price: float = 0.0
    settings_schema: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AdminSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str  # company, email, payment, shipping, seo, integrations
    key: str
    value: Union[str, int, float, bool, Dict, List]
    description: str
    is_public: bool = False  # Whether this setting can be accessed by frontend
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_by: Optional[str] = None

class ActivityLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    action: str  # create, update, delete, login, logout
    resource_type: str  # user, product, order, content, settings
    resource_id: Optional[str] = None
    details: Dict[str, Any] = {}
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Admin Core Service

class AdminCoreService:
    def __init__(self):
        self.db_client = None
        self.database = None
        self.jwt_secret = os.getenv("JWT_SECRET", "your-jwt-secret-key")
        
    async def initialize(self, database):
        """Initialize admin core service"""
        self.database = database
        await self.create_indexes()
        await self.setup_default_permissions()
        await self.create_default_admin()
        
    async def create_indexes(self):
        """Create database indexes for admin collections"""
        try:
            # Admin users indexes
            await self.database.admin_users.create_index([("email", 1)], unique=True)
            await self.database.admin_users.create_index([("role", 1)])
            await self.database.admin_users.create_index([("is_active", 1)])
            
            # Websites indexes
            await self.database.websites.create_index([("domain", 1)], unique=True)
            await self.database.websites.create_index([("type", 1)])
            await self.database.websites.create_index([("status", 1)])
            
            # Content blocks indexes
            await self.database.content_blocks.create_index([("website_id", 1), ("page", 1)])
            await self.database.content_blocks.create_index([("website_id", 1), ("section", 1)])
            
            # Settings indexes
            await self.database.admin_settings.create_index([("category", 1), ("key", 1)], unique=True)
            
            # Activity logs indexes
            await self.database.activity_logs.create_index([("timestamp", -1)])
            await self.database.activity_logs.create_index([("user_id", 1), ("timestamp", -1)])
            await self.database.activity_logs.create_index([("action", 1), ("timestamp", -1)])
            
            print("Admin core indexes created successfully")
        except Exception as e:
            print(f"Error creating admin indexes: {e}")
    
    async def setup_default_permissions(self):
        """Setup default permission system"""
        try:
            default_permissions = [
                # User Management
                {"name": "user.create", "description": "Create new admin users", "category": "user_management"},
                {"name": "user.read", "description": "View admin users", "category": "user_management"},
                {"name": "user.update", "description": "Update admin users", "category": "user_management"},
                {"name": "user.delete", "description": "Delete admin users", "category": "user_management"},
                {"name": "user.permissions", "description": "Manage user permissions", "category": "user_management"},
                
                # Content Management
                {"name": "content.create", "description": "Create content", "category": "content"},
                {"name": "content.read", "description": "View content", "category": "content"},
                {"name": "content.update", "description": "Update content", "category": "content"},
                {"name": "content.delete", "description": "Delete content", "category": "content"},
                {"name": "content.publish", "description": "Publish content", "category": "content"},
                
                # Product Management
                {"name": "product.create", "description": "Create products", "category": "products"},
                {"name": "product.read", "description": "View products", "category": "products"},
                {"name": "product.update", "description": "Update products", "category": "products"},
                {"name": "product.delete", "description": "Delete products", "category": "products"},
                {"name": "inventory.manage", "description": "Manage inventory", "category": "products"},
                
                # Order Management
                {"name": "order.read", "description": "View orders", "category": "orders"},
                {"name": "order.update", "description": "Update order status", "category": "orders"},
                {"name": "order.refund", "description": "Process refunds", "category": "orders"},
                {"name": "order.cancel", "description": "Cancel orders", "category": "orders"},
                
                # Analytics
                {"name": "analytics.read", "description": "View analytics", "category": "analytics"},
                {"name": "analytics.export", "description": "Export analytics data", "category": "analytics"},
                {"name": "analytics.advanced", "description": "Access advanced analytics", "category": "analytics"},
                
                # Settings
                {"name": "settings.read", "description": "View settings", "category": "settings"},
                {"name": "settings.update", "description": "Update settings", "category": "settings"},
                {"name": "settings.system", "description": "System configuration", "category": "settings"},
                
                # Website Management
                {"name": "website.create", "description": "Create websites", "category": "websites"},
                {"name": "website.read", "description": "View websites", "category": "websites"},
                {"name": "website.update", "description": "Update websites", "category": "websites"},
                {"name": "website.delete", "description": "Delete websites", "category": "websites"},
                {"name": "theme.manage", "description": "Manage themes", "category": "websites"},
                
                # Customer Service
                {"name": "customer.read", "description": "View customer data", "category": "customer_service"},
                {"name": "customer.update", "description": "Update customer data", "category": "customer_service"},
                {"name": "support.manage", "description": "Manage support tickets", "category": "customer_service"},
                
                # Marketing
                {"name": "marketing.campaigns", "description": "Manage marketing campaigns", "category": "marketing"},
                {"name": "marketing.emails", "description": "Manage email marketing", "category": "marketing"},
                {"name": "marketing.promotions", "description": "Manage promotions", "category": "marketing"},
            ]
            
            for perm_data in default_permissions:
                permission = Permission(**perm_data)
                await self.database.permissions.update_one(
                    {"name": permission.name},
                    {"$set": permission.model_dump()},
                    upsert=True
                )
            
            print("Default permissions setup completed")
        except Exception as e:
            print(f"Error setting up permissions: {e}")
    
    async def create_default_admin(self):
        """Create default super admin user"""
        try:
            # Check if super admin exists
            existing_admin = await self.database.admin_users.find_one({"role": UserRole.SUPER_ADMIN})
            
            if not existing_admin:
                # Create default super admin
                default_admin = AdminUser(
                    email="admin@trulyrural.com",  # TO BE CONFIGURED
                    name="Super Administrator",
                    role=UserRole.SUPER_ADMIN,
                    permissions=["*"],  # All permissions
                    created_by="system"
                )
                
                await self.database.admin_users.insert_one(default_admin.model_dump())
                print("Default super admin created: admin@trulyrural.com")
                
                # Log the creation
                await self.log_activity(
                    user_id="system",
                    action="create",
                    resource_type="user",
                    resource_id=default_admin.id,
                    details={"email": default_admin.email, "role": default_admin.role}
                )
        except Exception as e:
            print(f"Error creating default admin: {e}")
    
    async def setup_default_websites(self):
        """Setup default websites (Truly Rural and D2C Store)"""
        try:
            default_websites = [
                {
                    "name": "Truly Rural - Parent Company",
                    "domain": "trulyrural.com",  # TO BE CONFIGURED
                    "type": "main_site",
                    "status": "active",
                    "settings": {
                        "theme": "corporate",
                        "primary_color": "#10b981",  # emerald-600
                        "secondary_color": "#064e3b",  # emerald-900
                        "font_family": "Inter"
                    },
                    "branding": {
                        "logo": "/images/truly-rural-logo.png",  # TO BE CONFIGURED
                        "tagline": "Empowering rural communities through ethical sourcing",
                        "description": "Connecting traditional artisans with global markets"
                    }
                },
                {
                    "name": "Heritage Craft Co. - D2C Store",
                    "domain": "store.trulyrural.com",  # TO BE CONFIGURED
                    "type": "d2c_store",
                    "status": "active",
                    "settings": {
                        "theme": "ecommerce",
                        "primary_color": "#10b981",
                        "secondary_color": "#064e3b",
                        "font_family": "Inter",
                        "currency": "USD",
                        "shipping_regions": ["US", "EU", "IN"]
                    },
                    "branding": {
                        "logo": "/images/heritage-craft-logo.png",  # TO BE CONFIGURED
                        "tagline": "Authentic heritage crafts, ethically sourced",
                        "description": "Discover unique handcrafted treasures from skilled artisans"
                    }
                }
            ]
            
            for website_data in default_websites:
                website = Website(**website_data)
                await self.database.websites.update_one(
                    {"domain": website.domain},
                    {"$set": website.model_dump()},
                    upsert=True
                )
            
            print("Default websites setup completed")
        except Exception as e:
            print(f"Error setting up websites: {e}")
    
    async def setup_default_settings(self):
        """Setup default system settings"""
        try:
            default_settings = [
                # Company Information
                {"category": "company", "key": "name", "value": "Truly Rural", "description": "Company name", "is_public": True},
                {"category": "company", "key": "email", "value": "hello@trulyrural.com", "description": "Primary contact email", "is_public": True},
                {"category": "company", "key": "phone", "value": "+1 (555) 123-4567", "description": "Contact phone number", "is_public": True},
                {"category": "company", "key": "address", "value": "New Delhi, India", "description": "Business address", "is_public": True},
                
                # Email Configuration
                {"category": "email", "key": "smtp_host", "value": "", "description": "SMTP server host", "is_public": False},
                {"category": "email", "key": "smtp_port", "value": 587, "description": "SMTP server port", "is_public": False},
                {"category": "email", "key": "smtp_username", "value": "", "description": "SMTP username", "is_public": False},
                {"category": "email", "key": "from_email", "value": "no-reply@trulyrural.com", "description": "Default from email", "is_public": False},
                {"category": "email", "key": "support_email", "value": "support@trulyrural.com", "description": "Support email address", "is_public": True},
                
                # Payment Configuration
                {"category": "payment", "key": "stripe_publishable_key", "value": "", "description": "Stripe publishable key", "is_public": True},
                {"category": "payment", "key": "default_currency", "value": "USD", "description": "Default currency", "is_public": True},
                {"category": "payment", "key": "supported_currencies", "value": ["USD", "EUR", "GBP", "INR"], "description": "Supported currencies", "is_public": True},
                
                # SEO Settings
                {"category": "seo", "key": "site_title", "value": "Truly Rural - Ethical Sourcing & Heritage Crafts", "description": "Default site title", "is_public": True},
                {"category": "seo", "key": "meta_description", "value": "Discover authentic heritage crafts from skilled artisans worldwide. Ethically sourced, sustainably made.", "description": "Default meta description", "is_public": True},
                {"category": "seo", "key": "keywords", "value": "heritage crafts, ethical sourcing, artisan products, handmade, sustainable", "description": "Default keywords", "is_public": True},
                
                # Social Media
                {"category": "social", "key": "facebook_url", "value": "", "description": "Facebook page URL", "is_public": True},
                {"category": "social", "key": "instagram_url", "value": "", "description": "Instagram profile URL", "is_public": True},
                {"category": "social", "key": "linkedin_url", "value": "", "description": "LinkedIn profile URL", "is_public": True},
                {"category": "social", "key": "twitter_url", "value": "", "description": "Twitter profile URL", "is_public": True},
                
                # Analytics
                {"category": "analytics", "key": "google_analytics_id", "value": "", "description": "Google Analytics tracking ID", "is_public": False},
                {"category": "analytics", "key": "facebook_pixel_id", "value": "", "description": "Facebook Pixel ID", "is_public": False},
                
                # Shipping
                {"category": "shipping", "key": "default_shipping_rate", "value": 9.99, "description": "Default shipping rate", "is_public": True},
                {"category": "shipping", "key": "free_shipping_threshold", "value": 100.00, "description": "Free shipping threshold", "is_public": True},
                {"category": "shipping", "key": "shipping_regions", "value": ["US", "CA", "EU", "IN"], "description": "Supported shipping regions", "is_public": True},
                
                # System
                {"category": "system", "key": "maintenance_mode", "value": False, "description": "Maintenance mode", "is_public": False},
                {"category": "system", "key": "api_version", "value": "1.0.0", "description": "API version", "is_public": True},
                {"category": "system", "key": "max_upload_size", "value": 10485760, "description": "Max file upload size (bytes)", "is_public": False},
            ]
            
            for setting_data in default_settings:
                setting = AdminSettings(**setting_data, updated_by="system")
                await self.database.admin_settings.update_one(
                    {"category": setting.category, "key": setting.key},
                    {"$set": setting.model_dump()},
                    upsert=True
                )
            
            print("Default settings setup completed")
        except Exception as e:
            print(f"Error setting up settings: {e}")
    
    async def log_activity(self, user_id: str, action: str, resource_type: str, 
                          resource_id: str = None, details: Dict = None, 
                          request: Request = None):
        """Log admin activity"""
        try:
            activity = ActivityLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details or {},
                ip_address=request.client.host if request and request.client else None,
                user_agent=request.headers.get("user-agent") if request else None
            )
            
            await self.database.activity_logs.insert_one(activity.model_dump())
            
            # Track analytics event
            await track_user_event(
                event_type=EventType(f"admin_{action}".upper()) if hasattr(EventType, f"admin_{action}".upper()) else "admin_action",
                user_id=user_id,
                properties={
                    "action": action,
                    "resource_type": resource_type,
                    "resource_id": resource_id
                },
                request=request
            )
            
        except Exception as e:
            print(f"Error logging activity: {e}")
    
    async def get_user_permissions(self, user_id: str) -> List[str]:
        """Get user permissions"""
        try:
            user = await self.database.admin_users.find_one({"id": user_id})
            if not user:
                return []
            
            # Super admin has all permissions
            if user.get("role") == UserRole.SUPER_ADMIN:
                return ["*"]
            
            return user.get("permissions", [])
        except Exception as e:
            print(f"Error getting user permissions: {e}")
            return []
    
    async def has_permission(self, user_id: str, permission: str) -> bool:
        """Check if user has specific permission"""
        try:
            permissions = await self.get_user_permissions(user_id)
            
            # Super admin or wildcard permission
            if "*" in permissions:
                return True
            
            # Specific permission
            return permission in permissions
        except Exception as e:
            print(f"Error checking permission: {e}")
            return False

# Global admin core service instance
admin_core_service = AdminCoreService()

# Dependency for getting current admin user
async def get_current_admin_user(request: Request) -> Optional[AdminUser]:
    """Get current authenticated admin user"""
    try:
        # Get authorization header
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return None
        
        # Extract token
        token = auth_header.split(" ")[1]
        
        # Decode JWT token
        payload = jwt.decode(token, admin_core_service.jwt_secret, algorithms=["HS256"])
        user_id = payload.get("user_id")
        
        # Get user from database
        if admin_core_service.database:
            user_data = await admin_core_service.database.admin_users.find_one({"id": user_id})
            if user_data:
                user_data.pop('_id', None)
                return AdminUser(**user_data)
        
        return None
    except Exception as e:
        print(f"Error getting current admin user: {e}")
        return None

# Permission checker dependency
def require_permission(permission: str):
    """Dependency to require specific permission"""
    async def permission_checker(current_user: AdminUser = Depends(get_current_admin_user)):
        if not current_user:
            raise HTTPException(status_code=401, detail="Not authenticated")
        
        if not current_user.is_active:
            raise HTTPException(status_code=403, detail="Account disabled")
        
        has_perm = await admin_core_service.has_permission(current_user.id, permission)
        if not has_perm:
            raise HTTPException(status_code=403, detail=f"Permission denied: {permission}")
        
        return current_user
    
    return permission_checker