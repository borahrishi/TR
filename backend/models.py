from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, timezone
import uuid

# Admin Role Management Models
class Role(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # super_admin, admin, manager, editor, viewer
    display_name: str
    permissions: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
class AdminUser(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    password_hash: str
    role_id: str
    permissions: List[str] = []  # Additional permissions beyond role
    is_active: bool = True
    last_login: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

# Multi-currency Support
class Currency(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str  # USD, EUR, INR, GBP
    name: str
    symbol: str
    exchange_rate: float = 1.0  # Rate to base currency (USD)
    is_active: bool = True
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductPrice(BaseModel):
    currency_code: str
    price: float
    compare_at_price: Optional[float] = None

# Reviews System
class Review(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str
    user_id: str
    order_id: Optional[str] = None
    rating: int  # 1-5
    title: str
    content: str
    images: List[str] = []  # Review image URLs
    is_verified: bool = False  # Verified purchase
    is_approved: bool = False
    helpful_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ReviewHelpful(BaseModel):
    review_id: str
    user_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Enhanced Product Model
class ProductVariant(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # Size, Color, Material
    value: str  # Large, Red, Cotton
    price_adjustment: float = 0.0
    stock_quantity: int = 0
    sku: str

class InventoryAlert(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str
    variant_id: Optional[str] = None
    alert_type: str  # low_stock, out_of_stock, reorder
    threshold: int
    current_stock: int
    is_resolved: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EnhancedProduct(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    slug: str
    category: str
    description: str
    short_description: str
    prices: List[ProductPrice] = []  # Multi-currency pricing
    variants: List[ProductVariant] = []
    images: List[str] = []
    artisan: str
    artisan_story: str
    features: List[str] = []
    materials: List[str] = []
    dimensions: Dict[str, str] = {}
    weight: Optional[float] = None
    sku: str
    stock_quantity: int = 0
    low_stock_threshold: int = 5
    track_inventory: bool = True
    is_active: bool = True
    is_featured: bool = False
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    tags: List[str] = []
    rating: float = 0.0
    review_count: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Email Marketing
class EmailTemplate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    template_type: str  # welcome, abandoned_cart, order_confirmation, etc.
    subject: str
    html_content: str
    variables: List[str] = []  # {{customer_name}}, {{product_name}}
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EmailCampaign(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    template_id: str
    trigger_type: str  # manual, automated, scheduled
    trigger_conditions: Dict[str, Any] = {}
    target_audience: Dict[str, Any] = {}
    sent_count: int = 0
    opened_count: int = 0
    clicked_count: int = 0
    status: str = "draft"  # draft, active, paused, completed
    scheduled_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Customer Service
class SupportTicket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ticket_number: str
    user_id: Optional[str] = None
    email: str
    name: str
    subject: str
    message: str
    category: str  # order, product, shipping, return, other
    priority: str = "medium"  # low, medium, high, urgent
    status: str = "open"  # open, in_progress, resolved, closed
    assigned_to: Optional[str] = None
    tags: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TicketMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ticket_id: str
    sender_type: str  # customer, admin
    sender_id: str
    message: str
    attachments: List[str] = []
    is_internal: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Return/Refund Management
class ReturnRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    return_number: str
    order_id: str
    user_id: str
    items: List[Dict[str, Any]] = []  # Product details and quantities
    reason: str
    condition: str  # new, used, damaged
    refund_amount: float
    status: str = "requested"  # requested, approved, rejected, processing, completed
    return_method: str  # mail, pickup
    tracking_number: Optional[str] = None
    admin_notes: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Analytics Models
class CustomerAnalytics(BaseModel):
    user_id: str
    total_orders: int = 0
    total_spent: float = 0.0
    average_order_value: float = 0.0
    last_order_date: Optional[datetime] = None
    first_order_date: Optional[datetime] = None
    lifetime_value: float = 0.0
    preferred_categories: List[str] = []
    risk_score: float = 0.0  # For fraud detection
    segment: str = "new"  # new, regular, vip, at_risk, churned

class ProductAnalytics(BaseModel):
    product_id: str
    views: int = 0
    cart_additions: int = 0
    purchases: int = 0
    revenue: float = 0.0
    conversion_rate: float = 0.0
    avg_time_on_page: float = 0.0
    bounce_rate: float = 0.0
    return_rate: float = 0.0

# Shipping Integration
class ShippingProvider(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # FedEx, UPS, DHL, Local
    api_key: str
    api_secret: str
    webhook_url: Optional[str] = None
    supported_countries: List[str] = []
    is_active: bool = True
    settings: Dict[str, Any] = {}

class ShippingRate(BaseModel):
    provider: str
    service_name: str
    estimated_days: str
    price: float
    currency: str

class ShipmentTracking(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    tracking_number: str
    provider: str
    status: str
    estimated_delivery: Optional[datetime] = None
    tracking_events: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Tax Management
class TaxRate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    country: str
    state_province: Optional[str] = None
    tax_type: str  # VAT, sales_tax, GST
    rate: float  # Percentage
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Coupon/Discount System
class Coupon(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    name: str
    discount_type: str  # percentage, fixed_amount, free_shipping
    discount_value: float
    minimum_amount: Optional[float] = None
    usage_limit: Optional[int] = None
    used_count: int = 0
    valid_from: datetime
    valid_until: datetime
    is_active: bool = True
    applicable_products: List[str] = []  # Empty means all products
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Audit Log
class AuditLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    user_type: str  # admin, customer
    action: str  # create, update, delete, login, etc.
    resource_type: str  # product, order, user, etc.
    resource_id: str
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    ip_address: str
    user_agent: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))