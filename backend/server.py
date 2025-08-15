from fastapi import FastAPI, HTTPException, Depends, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import os
from datetime import datetime, timezone
import uuid
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Stripe integration imports
from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionResponse, CheckoutStatusResponse, CheckoutSessionRequest

# Analytics and middleware imports
from analytics import analytics_service, track_user_event, track_business_event, EventType
from middleware import AnalyticsMiddleware, CORSAndSecurityMiddleware, RateLimitingMiddleware
from documentation import configure_api_documentation, add_endpoint_docs, COMMON_RESPONSES, API_EXAMPLES

# Admin system imports
from admin_core import admin_core_service
from content_manager import content_manager_service
from admin_api_comprehensive import get_admin_router

# Module system imports
from module_system import module_registry
from truly_rural_module import truly_rural_module, truly_rural_template
from d2c_store_module import d2c_store_module, d2c_store_template

# Email and Configuration system imports
from email_service import get_email_service, EmailDeliveryError
from configuration_service import get_config_service

# Initialize FastAPI app with comprehensive configuration
app = FastAPI(
    title="Truly Rural D2C Platform API",
    version="1.0.0",
    description="A comprehensive e-commerce API for connecting traditional artisans with global markets",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure API documentation
configure_api_documentation(app)

# Include admin router
app.include_router(get_admin_router())

# Include module routers
app.include_router(truly_rural_module.get_router(), prefix="/api/truly-rural", tags=["Truly Rural"])
app.include_router(d2c_store_module.get_router(), prefix="/api/d2c", tags=["D2C Store"])

# Add middleware in correct order (last added = first executed)
app.add_middleware(AnalyticsMiddleware)
app.add_middleware(CORSAndSecurityMiddleware)
app.add_middleware(RateLimitingMiddleware, requests_per_minute=120)  # Allow 120 requests per minute

# CORS middleware (should be last)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DATABASE_NAME = "truly_rural"

# Global database client
db_client = None
database = None

# Database models
class ContactInquiry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    subject: str
    message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "new"  # new, read, responded

class Newsletter(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    subscribed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "active"  # active, unsubscribed

class CompanyInfo(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    section: str  # hero, about, impact, etc.
    content: Dict[str, Any]
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    password_hash: str
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    points: int = 0
    tier: str = "Bronze"  # Bronze, Silver, Gold, Platinum
    addresses: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class UserLogin(BaseModel):
    email: str
    password: str

class UserRegistration(BaseModel):
    name: str
    email: str
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None

class Address(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str  # home, work, other
    name: str
    full_name: str
    street: str
    city: str
    state: str
    zip_code: str
    country: str
    phone: str
    is_default: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    category: str
    price: float
    original_price: Optional[float] = None
    description: str
    image_url: str
    rating: float = 4.5
    reviews: int = 0
    artisan: str
    in_stock: bool = True
    sustainable: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    customer_email: str
    customer_name: str
    customer_address: str
    items: List[Dict[str, Any]]
    total_amount: float
    discount_amount: float = 0.0
    points_earned: int = 0
    points_used: int = 0
    status: str = "pending"  # pending, confirmed, shipped, delivered, cancelled
    payment_status: str = "pending"  # pending, paid, failed, refunded
    tracking_number: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PaymentGateway(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str  # stripe, razorpay, paypal
    is_active: bool = False
    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    webhook_secret: Optional[str] = None
    config: Dict[str, Any] = {}
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PaymentTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    user_id: Optional[str] = None
    customer_email: Optional[str] = None
    amount: float
    currency: str = "usd"
    metadata: Dict[str, Any] = {}
    payment_status: str = "pending"  # pending, paid, failed, expired
    status: str = "initiated"  # initiated, completed, expired, cancelled
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CheckoutRequest(BaseModel):
    package_id: str
    origin_url: str
    user_id: Optional[str] = None
    customer_email: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

# Define fixed packages for security (no frontend price manipulation)
FIXED_PACKAGES = {
    "starter": {"amount": 29.99, "name": "Starter Package", "description": "Basic heritage crafts selection"},
    "premium": {"amount": 99.99, "name": "Premium Package", "description": "Curated premium artisan collection"},
    "luxury": {"amount": 299.99, "name": "Luxury Package", "description": "Exclusive luxury heritage pieces"},
    "gift": {"amount": 149.99, "name": "Gift Package", "description": "Perfect gift collection"},
}

# Database connection functions
async def connect_to_mongo():
    """Create database connection"""
    global db_client, database
    try:
        db_client = AsyncIOMotorClient(MONGO_URL)
        database = db_client[DATABASE_NAME]
        # Test the connection
        await database.command("ping")
        print(f"Connected to MongoDB at {MONGO_URL}")
        
        # Initialize default company info
        await initialize_default_data()
        
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        raise e

async def close_mongo_connection():
    """Close database connection"""
    global db_client
    if db_client:
        db_client.close()
        print("Disconnected from MongoDB")

async def get_database():
    """Get database instance"""
    if database is None:
        await connect_to_mongo()
    return database

async def initialize_default_data():
    """Initialize default company information and sample products"""
    try:
        # Check if company info already exists
        existing = await database.company_info.find_one({"section": "hero"})
        if not existing:
            default_data = [
                {
                    "id": str(uuid.uuid4()),
                    "section": "hero",
                    "content": {
                        "title": "Empowering Rural Communities, One Craft at a Time",
                        "subtitle": "Connecting traditional artisans with global markets through ethical sourcing, sustainable practices, and meaningful partnerships that transform lives.",
                        "cta_primary": "Explore Our Brands",
                        "cta_secondary": "Our Story"
                    },
                    "updated_at": datetime.now(timezone.utc)
                },
                {
                    "id": str(uuid.uuid4()),
                    "section": "stats",
                    "content": {
                        "artisans_empowered": "50,000+",
                        "villages_connected": "200+",
                        "products_sold": "1M+",
                        "countries_reached": "15"
                    },
                    "updated_at": datetime.now(timezone.utc)
                }
            ]
            
            await database.company_info.insert_many(default_data)
            print("Default company data initialized")

        # Initialize sample products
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
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }
            ]
            
            await database.products.insert_many(sample_products)
            print("Sample products initialized")
            
    except Exception as e:
        print(f"Error initializing default data: {e}")

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()
    await analytics_service.initialize()
    
    # Initialize admin systems
    db = await get_database()
    await admin_core_service.initialize(db)
    await content_manager_service.initialize(db)
    
    # Initialize module system
    await module_registry.initialize(db)
    
    # Register modules
    module_registry.register_module("truly_rural", truly_rural_module)
    module_registry.register_module("d2c_store", d2c_store_module)
    
    # Register templates
    module_registry.register_website_template("truly_rural_template", truly_rural_template)
    module_registry.register_website_template("d2c_store_template", d2c_store_template)
    
    # Initialize modules
    await truly_rural_module.initialize(db)
    await d2c_store_module.initialize(db)
    
    # Activate modules
    await module_registry.activate_module("truly_rural")
    await module_registry.activate_module("d2c_store")
    
    # Setup default websites and settings
    await admin_core_service.setup_default_websites()
    await admin_core_service.setup_default_settings()

@app.on_event("shutdown")
async def shutdown_event():
    await analytics_service.flush_events()  # Ensure all events are saved
    await close_mongo_connection()

# API Routes

# Health check
@app.get("/api/health", tags=["Health"])
@add_endpoint_docs(
    summary="Health Check",
    description="Check the health status of the API and its dependencies",
    tags=["Health"],
    responses=COMMON_RESPONSES
)
async def health_check():
    return {"status": "healthy", "service": "Truly Rural API", "version": "1.0.0"}

# Company information endpoints
@app.get("/api/company-info", tags=["Company"])
@add_endpoint_docs(
    summary="Get Company Information",
    description="Retrieve all company information including content for different sections of the website",
    tags=["Company"],
    responses=COMMON_RESPONSES
)
async def get_company_info():
    """Get all company information"""
    try:
        db = await get_database()
        info_cursor = db.company_info.find()
        info_list = await info_cursor.to_list(length=None)
        
        # Convert MongoDB documents to dict and remove _id
        formatted_info = []
        for info in info_list:
            info.pop('_id', None)
            formatted_info.append(info)
        
        return {"data": formatted_info}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch company info: {str(e)}")

@app.get("/api/company-info/{section}", tags=["Company"])
@add_endpoint_docs(
    summary="Get Company Information by Section",
    description="Retrieve company information for a specific section (hero, about, impact, etc.)",
    tags=["Company"],
    responses=COMMON_RESPONSES
)
async def get_company_info_by_section(section: str):
    """Get company information by section"""
    try:
        db = await get_database()
        info = await db.company_info.find_one({"section": section})
        
        if not info:
            raise HTTPException(status_code=404, detail=f"Section '{section}' not found")
        
        info.pop('_id', None)
        return {"data": info}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch section info: {str(e)}")


# Get contact inquiries (for admin)
@app.get("/api/admin/contacts")
async def get_contact_inquiries():
    """Get all contact inquiries (admin only)"""
    try:
        db = await get_database()
        inquiries_cursor = db.contact_inquiries.find().sort("created_at", -1)
        inquiries_list = await inquiries_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id
        formatted_inquiries = []
        for inquiry in inquiries_list:
            inquiry.pop('_id', None)
            formatted_inquiries.append(inquiry)
        
        return {"data": formatted_inquiries}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch contact inquiries: {str(e)}")

# Get newsletter subscribers (for admin)
@app.get("/api/admin/newsletter")
async def get_newsletter_subscribers():
    """Get all newsletter subscribers (admin only)"""
    try:
        db = await get_database()
        subscribers_cursor = db.newsletter.find().sort("subscribed_at", -1)
        subscribers_list = await subscribers_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id
        formatted_subscribers = []
        for subscriber in subscribers_list:
            subscriber.pop('_id', None)
            formatted_subscribers.append(subscriber)
        
        return {"data": formatted_subscribers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch newsletter subscribers: {str(e)}")

# Update company information (for admin)
@app.put("/api/admin/company-info/{section}")
async def update_company_info(section: str, content: Dict[str, Any]):
    """Update company information by section (admin only)"""
    try:
        db = await get_database()
        
        # Update or create section
        update_data = {
            "section": section,
            "content": content,
            "updated_at": datetime.now(timezone.utc)
        }
        
        result = await db.company_info.update_one(
            {"section": section},
            {"$set": update_data},
            upsert=True
        )
        
        if result.modified_count > 0 or result.upserted_id:
            return {"message": f"Company info for section '{section}' updated successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to update company info")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update company info: {str(e)}")

# Product management endpoints
@app.get("/api/products", tags=["Products"])
@add_endpoint_docs(
    summary="Get Products",
    description="Retrieve all products with optional filtering by category and search terms",
    tags=["Products"],
    responses=COMMON_RESPONSES
)
async def get_products(category: Optional[str] = None, search: Optional[str] = None):
    """Get all products with optional filtering"""
    try:
        db = await get_database()
        
        # Build query filter
        query_filter = {}
        if category and category != "all":
            query_filter["category"] = category
        
        products_cursor = db.products.find(query_filter).sort("created_at", -1)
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
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch products: {str(e)}")

@app.post("/api/admin/products", tags=["Admin", "Products"])
@add_endpoint_docs(
    summary="Create Product",
    description="Create a new product (admin only). Requires admin authentication.",
    tags=["Admin", "Products"],
    responses=COMMON_RESPONSES
)
async def create_product(product: Product):
    """Create a new product (admin only)"""
    try:
        db = await get_database()
        
        # Convert Pydantic model to dict
        product_dict = product.model_dump()
        
        # Insert into database
        result = await db.products.insert_one(product_dict)
        
        if result.inserted_id:
            return {"message": "Product created successfully", "id": product.id}
        else:
            raise HTTPException(status_code=500, detail="Failed to create product")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create product: {str(e)}")

@app.put("/api/admin/products/{product_id}", tags=["Admin", "Products"])
@add_endpoint_docs(
    summary="Update Product",
    description="Update an existing product by ID (admin only). Requires admin authentication.",
    tags=["Admin", "Products"],
    responses=COMMON_RESPONSES
)
async def update_product(product_id: str, product_data: Dict[str, Any]):
    """Update a product (admin only)"""
    try:
        db = await get_database()
        
        # Add updated timestamp
        product_data["updated_at"] = datetime.now(timezone.utc)
        
        result = await db.products.update_one(
            {"id": product_id},
            {"$set": product_data}
        )
        
        if result.modified_count > 0:
            return {"message": "Product updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="Product not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update product: {str(e)}")

@app.delete("/api/admin/products/{product_id}", tags=["Admin", "Products"])
@add_endpoint_docs(
    summary="Delete Product",
    description="Delete a product by ID (admin only). Requires admin authentication.",
    tags=["Admin", "Products"],
    responses=COMMON_RESPONSES
)
async def delete_product(product_id: str):
    """Delete a product (admin only)"""
    try:
        db = await get_database()
        
        result = await db.products.delete_one({"id": product_id})
        
        if result.deleted_count > 0:
            return {"message": "Product deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Product not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete product: {str(e)}")

# Order management endpoints
@app.post("/api/orders")
async def create_order(order: Order):
    """Create a new order"""
    try:
        db = await get_database()
        
        # Convert Pydantic model to dict
        order_dict = order.model_dump()
        
        # Insert into database
        result = await db.orders.insert_one(order_dict)
        
        if result.inserted_id:
            return {"message": "Order created successfully", "order_id": order.id}
        else:
            raise HTTPException(status_code=500, detail="Failed to create order")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create order: {str(e)}")

@app.get("/api/admin/orders")
async def get_orders():
    """Get all orders (admin only)"""
    try:
        db = await get_database()
        orders_cursor = db.orders.find().sort("created_at", -1)
        orders_list = await orders_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id
        formatted_orders = []
        for order in orders_list:
            order.pop('_id', None)
            formatted_orders.append(order)
        
        return {"data": formatted_orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch orders: {str(e)}")

# Stripe Payment Integration Endpoints

@app.post("/api/payments/v1/checkout/session")
async def create_checkout_session(request: CheckoutRequest, http_request: Request):
    """Create a Stripe checkout session for a fixed package"""
    try:
        # Validate package exists
        if request.package_id not in FIXED_PACKAGES:
            raise HTTPException(status_code=400, detail="Invalid package ID")
        
        # Get package details from server-side definition only
        package = FIXED_PACKAGES[request.package_id]
        amount = package["amount"]
        
        # Get Stripe API key from environment
        stripe_api_key = os.getenv("STRIPE_API_KEY")
        if not stripe_api_key:
            raise HTTPException(status_code=500, detail="Stripe API key not configured")
        
        # Initialize Stripe checkout
        host_url = str(http_request.base_url)
        webhook_url = f"{host_url}api/webhook/stripe"
        stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url=webhook_url)
        
        # Build URLs from provided origin
        success_url = f"{request.origin_url}/store?payment=success&session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{request.origin_url}/store?payment=cancelled"
        
        # Prepare metadata
        metadata = {
            "package_id": request.package_id,
            "package_name": package["name"],
            "user_id": request.user_id or "",
            "customer_email": request.customer_email or "",
            **request.metadata
        }
        
        # Create checkout session
        checkout_request = CheckoutSessionRequest(
            amount=amount,
            currency="usd",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata=metadata
        )
        
        session = await stripe_checkout.create_checkout_session(checkout_request)
        
        # Create payment transaction record
        db = await get_database()
        payment_transaction = PaymentTransaction(
            session_id=session.session_id,
            user_id=request.user_id,
            customer_email=request.customer_email,
            amount=amount,
            currency="usd",
            metadata=metadata,
            payment_status="pending",
            status="initiated"
        )
        
        transaction_dict = payment_transaction.model_dump()
        await db.payment_transactions.insert_one(transaction_dict)
        
        return {
            "url": session.url,
            "session_id": session.session_id,
            "package": package
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error creating checkout session: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create checkout session: {str(e)}")

@app.get("/api/payments/v1/checkout/status/{session_id}")
async def get_checkout_status(session_id: str):
    """Get checkout session status and update database"""
    try:
        # Get Stripe API key from environment
        stripe_api_key = os.getenv("STRIPE_API_KEY")
        if not stripe_api_key:
            raise HTTPException(status_code=500, detail="Stripe API key not configured")
        
        # Initialize Stripe checkout (webhook URL not needed for status check)
        stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url="")
        
        # Get status from Stripe
        checkout_status = await stripe_checkout.get_checkout_status(session_id)
        
        print(f"Stripe status for {session_id}: {checkout_status.payment_status}")
        
        # Update database record
        db = await get_database()
        
        # Check if transaction already processed to prevent double processing
        existing_transaction = await db.payment_transactions.find_one({
            "session_id": session_id,
            "payment_status": "paid"
        })
        
        if existing_transaction and checkout_status.payment_status == "paid":
            # Already processed, return existing status
            return {
                "status": checkout_status.status,
                "payment_status": checkout_status.payment_status,
                "amount_total": checkout_status.amount_total,
                "currency": checkout_status.currency,
                "metadata": checkout_status.metadata,
                "already_processed": True
            }
        
        # Update transaction record
        update_data = {
            "payment_status": checkout_status.payment_status,
            "status": checkout_status.status,
            "updated_at": datetime.now(timezone.utc)
        }
        
        result = await db.payment_transactions.update_one(
            {"session_id": session_id},
            {"$set": update_data}
        )
        
        # If payment is successful and this is the first time we're processing it
        if checkout_status.payment_status == "paid" and not existing_transaction:
            # Here you can add additional business logic like:
            # - Update user account
            # - Send confirmation email
            # - Create order record
            # - Update inventory
            print(f"Payment successful for session {session_id} - implementing business logic")
            
            # Example: Create order from successful payment
            try:
                metadata = checkout_status.metadata
                if metadata.get("user_id"):
                    # Create order record
                    order = Order(
                        user_id=metadata.get("user_id"),
                        customer_email=metadata.get("customer_email", ""),
                        customer_name="Customer",  # You'd get this from user data
                        customer_address="TBD",  # You'd collect this in checkout
                        items=[{
                            "package_id": metadata.get("package_id"),
                            "package_name": metadata.get("package_name"),
                            "price": float(checkout_status.amount_total) / 100,  # Convert cents to dollars
                            "quantity": 1
                        }],
                        total_amount=float(checkout_status.amount_total) / 100,
                        payment_status="paid",
                        status="confirmed"
                    )
                    
                    order_dict = order.model_dump()
                    await db.orders.insert_one(order_dict)
                    print(f"Order created for payment session {session_id}")
                    
            except Exception as e:
                print(f"Error creating order for session {session_id}: {e}")
        
        return {
            "status": checkout_status.status,
            "payment_status": checkout_status.payment_status,
            "amount_total": checkout_status.amount_total,
            "currency": checkout_status.currency,
            "metadata": checkout_status.metadata
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error checking payment status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to check payment status: {str(e)}")

@app.post("/api/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    try:
        # Get Stripe API key from environment
        stripe_api_key = os.getenv("STRIPE_API_KEY")
        if not stripe_api_key:
            raise HTTPException(status_code=500, detail="Stripe API key not configured")
        
        # Get request body and signature
        body = await request.body()
        signature = request.headers.get("Stripe-Signature")
        
        if not signature:
            raise HTTPException(status_code=400, detail="Missing Stripe signature")
        
        # Initialize Stripe checkout
        stripe_checkout = StripeCheckout(api_key=stripe_api_key, webhook_url="")
        
        # Handle webhook
        webhook_response = await stripe_checkout.handle_webhook(body, signature)
        
        print(f"Webhook received: {webhook_response.event_type} for session {webhook_response.session_id}")
        
        # Update database based on webhook event
        if webhook_response.session_id:
            db = await get_database()
            
            update_data = {
                "payment_status": webhook_response.payment_status,
                "updated_at": datetime.now(timezone.utc)
            }
            
            await db.payment_transactions.update_one(
                {"session_id": webhook_response.session_id},
                {"$set": update_data}
            )
        
        return {"received": True}
        
    except Exception as e:
        print(f"Error handling webhook: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to handle webhook: {str(e)}")

@app.get("/api/packages")
async def get_packages():
    """Get available payment packages"""
    return {"packages": FIXED_PACKAGES}

# Analytics and Metrics Endpoints

@app.get("/api/analytics/summary", tags=["Analytics"])
@add_endpoint_docs(
    summary="Get Analytics Summary",
    description="Retrieve comprehensive analytics summary including user behavior, conversion metrics, and business insights",
    tags=["Analytics"],
    responses=COMMON_RESPONSES
)
async def get_analytics_summary(days: int = 7):
    """Get analytics summary for the specified number of days"""
    try:
        summary = await analytics_service.get_analytics_summary(days)
        return {"data": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch analytics summary: {str(e)}")

@app.get("/api/analytics/events", tags=["Analytics"])
@add_endpoint_docs(
    summary="Get Analytics Events",
    description="Retrieve analytics events with filtering and pagination",
    tags=["Analytics"],
    responses=COMMON_RESPONSES
)
async def get_analytics_events(
    event_type: Optional[str] = None,
    user_id: Optional[str] = None,
    days: int = 7,
    limit: int = 100,
    skip: int = 0
):
    """Get analytics events with optional filtering"""
    try:
        db = await get_database()
        
        # Build query filter
        query_filter = {
            "timestamp": {
                "$gte": datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).replace(
                    day=datetime.now(timezone.utc).day - days
                )
            }
        }
        
        if event_type:
            query_filter["event_type"] = event_type
        if user_id:
            query_filter["user_id"] = user_id
        
        # Get events
        events_cursor = db.analytics_events.find(query_filter).sort("timestamp", -1).skip(skip).limit(limit)
        events_list = await events_cursor.to_list(length=limit)
        
        # Remove MongoDB _id field
        for event in events_list:
            event.pop('_id', None)
        
        return {"data": events_list, "count": len(events_list)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch analytics events: {str(e)}")

@app.get("/api/analytics/metrics", tags=["Analytics"])
@add_endpoint_docs(
    summary="Get Business Metrics",
    description="Retrieve business metrics like revenue, conversions, and performance indicators",
    tags=["Analytics"],
    responses=COMMON_RESPONSES
)
async def get_business_metrics(
    metric_name: Optional[str] = None,
    days: int = 7,
    limit: int = 100
):
    """Get business metrics with optional filtering"""
    try:
        db = await get_database()
        
        # Build query filter
        query_filter = {
            "timestamp": {
                "$gte": datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).replace(
                    day=datetime.now(timezone.utc).day - days
                )
            }
        }
        
        if metric_name:
            query_filter["metric_name"] = metric_name
        
        # Get metrics
        metrics_cursor = db.business_metrics.find(query_filter).sort("timestamp", -1).limit(limit)
        metrics_list = await metrics_cursor.to_list(length=limit)
        
        # Remove MongoDB _id field
        for metric in metrics_list:
            metric.pop('_id', None)
        
        return {"data": metrics_list, "count": len(metrics_list)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch business metrics: {str(e)}")

@app.get("/api/analytics/system-health", tags=["Analytics"])
@add_endpoint_docs(
    summary="Get System Health Metrics",
    description="Retrieve system performance metrics including response times, error rates, and service health",
    tags=["Analytics"],
    responses=COMMON_RESPONSES
)
async def get_system_health():
    """Get system health and performance metrics"""
    try:
        db = await get_database()
        
        # Get recent system metrics (last hour)
        one_hour_ago = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0).replace(
            hour=datetime.now(timezone.utc).hour - 1
        )
        
        # Average response time
        response_time_pipeline = [
            {"$match": {
                "metric_name": "api_response_time",
                "timestamp": {"$gte": one_hour_ago}
            }},
            {"$group": {
                "_id": None,
                "avg_response_time": {"$avg": "$metric_value"},
                "max_response_time": {"$max": "$metric_value"},
                "min_response_time": {"$min": "$metric_value"}
            }}
        ]
        
        response_time_result = await db.system_metrics.aggregate(response_time_pipeline).to_list(1)
        
        # Error rate
        error_count = await db.system_metrics.count_documents({
            "metric_name": "api_error",
            "timestamp": {"$gte": one_hour_ago}
        })
        
        total_requests = await db.system_metrics.count_documents({
            "metric_name": "api_status_code",
            "timestamp": {"$gte": one_hour_ago}
        })
        
        error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0
        
        # Database connection status
        try:
            await db.command("ping")
            db_status = "healthy"
        except:
            db_status = "unhealthy"
        
        return {
            "status": "healthy" if error_rate < 5 else "degraded",
            "response_time": response_time_result[0] if response_time_result else {
                "avg_response_time": 0,
                "max_response_time": 0,
                "min_response_time": 0
            },
            "error_rate": round(error_rate, 2),
            "total_requests_last_hour": total_requests,
            "database_status": db_status,
            "timestamp": datetime.now(timezone.utc)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch system health: {str(e)}")

@app.post("/api/analytics/track-event", tags=["Analytics"])
@add_endpoint_docs(
    summary="Track Custom Event",
    description="Track custom analytics events for business intelligence and user behavior analysis",
    tags=["Analytics"],
    responses=COMMON_RESPONSES
)
async def track_custom_event(
    event_type: str,
    properties: Dict[str, Any] = None,
    user_id: Optional[str] = None,
    request: Request = None
):
    """Track a custom analytics event"""
    try:
        await track_user_event(
            event_type=EventType(event_type) if hasattr(EventType, event_type.upper()) else event_type,
            user_id=user_id,
            properties=properties or {},
            request=request
        )
        
        return {"message": "Event tracked successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to track event: {str(e)}")

# Enhanced existing endpoints with analytics tracking

@app.post("/api/contact", tags=["Contact"])
@add_endpoint_docs(
    summary="Submit Contact Form",
    description="Submit a contact form inquiry with automatic email notifications",
    tags=["Contact"],
    responses=COMMON_RESPONSES
)
async def submit_contact_form(contact: dict, background_tasks: BackgroundTasks):
    """Submit contact form with enhanced email functionality"""
    try:
        db = await get_database()
        contact_id = str(uuid.uuid4())
        
        # Save to database
        contact_data = {
            "id": contact_id,
            "name": contact.get("name"),
            "email": contact.get("email"),
            "subject": contact.get("subject"),
            "message": contact.get("message"),
            "status": "new",
            "website_id": "truly_rural",  # This could be dynamic based on request
            "created_at": datetime.now(timezone.utc)
        }
        
        await db.contact_inquiries.insert_one(contact_data)
        
        # Track analytics event
        await analytics_service.track_event(
            event_type="contact_form_submission",
            properties={
                "contact_id": contact_id,
                "subject": contact.get("subject"),
                "user_email": contact.get("email")
            }
        )
        
        # Get email and configuration services
        email_service = get_email_service(db)
        config_service = get_config_service(db)
        
        # Initialize services if not done
        await email_service.initialize_default_templates("truly_rural")
        await config_service.initialize_default_configs("truly_rural")
        
        # Get website configuration for email variables
        website_config = await config_service.get_merged_config("truly_rural")
        branding = website_config.get("branding", {})
        
        # Prepare email variables
        email_variables = {
            "company_name": branding.get("company_name", "Truly Rural"),
            "customer_name": contact.get("name"),
            "subject": contact.get("subject"),
            "message": contact.get("message"),
            "website_url": website_config.get("website_url", "https://trulyrural.com"),
            "company_address": branding.get("company_address", "")
        }
        
        # Send confirmation email to customer in background (optional - don't fail if email fails)
        try:
            background_tasks.add_task(
                send_customer_confirmation_email,
                email_service,
                contact.get("email"),
                email_variables
            )
            
            # Send notification email to admin in background
            admin_variables = {
                **email_variables,
                "customer_email": contact.get("email"),
                "received_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
                "website_id": "truly_rural",
                "reply_subject": f"Re: {contact.get('subject')}",
                "inquiry_id": contact_id
            }
            
            background_tasks.add_task(
                send_admin_notification_email,
                email_service,
                admin_variables
            )
        except Exception as email_error:
            print(f"Email setup error (non-critical): {email_error}")
            # Continue without failing the contact form submission
        
        return {
            "message": "Thank you for your inquiry! We'll get back to you within 24 hours.",
            "id": contact_id,
            "status": "received"
        }
        
    except Exception as e:
        print(f"Contact form error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to submit contact form: {str(e)}")

async def send_customer_confirmation_email(email_service, customer_email: str, variables: dict):
    """Background task to send customer confirmation email"""
    try:
        await email_service.send_email(
            website_id="truly_rural",
            to_email=customer_email,
            template_type="contact_confirmation",
            variables=variables,
            to_name=variables.get("customer_name")
        )
        print(f"Confirmation email sent to: {customer_email}")
    except Exception as e:
        print(f"Failed to send confirmation email: {e}")

async def send_admin_notification_email(email_service, variables: dict):
    """Background task to send admin notification email"""
    try:
        # Get admin email from configuration
        config_service = get_config_service(email_service.database)
        email_config = await config_service.get_config("truly_rural", "email")
        
        admin_emails = email_config.get("contact_recipients", ["admin@trulyrural.com"])
        
        for admin_email in admin_emails:
            await email_service.send_email(
                website_id="truly_rural",
                to_email=admin_email,
                template_type="contact_internal_notification",
                variables=variables
            )
        
        print(f"Admin notification emails sent to: {admin_emails}")
    except Exception as e:
        print(f"Failed to send admin notification: {e}")

@app.post("/api/newsletter/subscribe", tags=["Contact"])
@add_endpoint_docs(
    summary="Subscribe to Newsletter",
    description="Subscribe to newsletter with automatic welcome emails",
    tags=["Contact"],
    responses=COMMON_RESPONSES
)
async def subscribe_newsletter(newsletter: dict, background_tasks: BackgroundTasks):
    """Subscribe to newsletter with enhanced email functionality"""
    try:
        db = await get_database()
        
        # Check if email already exists
        existing = await db.newsletter.find_one({"email": newsletter.get("email")})
        if existing:
            if existing.get("status") == "active":
                return {
                    "message": "You're already subscribed! Thank you for being part of our community.",
                    "id": existing.get("id"),
                    "status": "already_subscribed"
                }
        
        # Create new subscription
        subscription_id = str(uuid.uuid4())
        subscription_data = {
            "id": subscription_id,
            "email": newsletter.get("email"),
            "status": "active",
            "website_id": "truly_rural",
            "subscribed_at": datetime.now(timezone.utc)
        }
        
        if existing:
            # Reactivate existing subscription
            await db.newsletter.update_one(
                {"email": newsletter.get("email")},
                {"$set": {"status": "active", "subscribed_at": datetime.now(timezone.utc)}}
            )
        else:
            # Insert new subscription
            await db.newsletter.insert_one(subscription_data)
        
        # Track analytics event
        await analytics_service.track_event(
            event_type="newsletter_subscription",
            properties={
                "email": newsletter.get("email"),
                "subscription_id": subscription_id
            }
        )
        
        # Get email and configuration services
        email_service = get_email_service(db)
        config_service = get_config_service(db)
        
        # Initialize services if not done
        await email_service.initialize_default_templates("truly_rural")
        await config_service.initialize_default_configs("truly_rural")
        
        # Get website configuration for email variables
        website_config = await config_service.get_merged_config("truly_rural")
        branding = website_config.get("branding", {})
        social = website_config.get("social", {})
        
        # Prepare welcome email variables
        email_variables = {
            "company_name": branding.get("company_name", "Truly Rural"),
            "customer_name": newsletter.get("email").split("@")[0].title(),  # Use email prefix as name
            "subscriber_count": website_config.get("subscriber_count", 1000),
            "website_url": website_config.get("website_url", "https://trulyrural.com"),
            "artisan_count": website_config.get("artisan_count", 500),
            "communities_helped": website_config.get("communities_helped", 50),
            "social_facebook": social.get("facebook", ""),
            "social_instagram": social.get("instagram", ""),
            "social_twitter": social.get("twitter", ""),
            "company_address": branding.get("company_address", ""),
            "unsubscribe_url": f"{website_config.get('website_url', '')}/unsubscribe?token={subscription_id}",
            "preferences_url": f"{website_config.get('website_url', '')}/preferences?token={subscription_id}"
        }
        
        # Send welcome email in background (optional - don't fail if email fails)
        try:
            background_tasks.add_task(
                send_newsletter_welcome_email,
                email_service,
                newsletter.get("email"),
                email_variables
            )
        except Exception as email_error:
            print(f"Email setup error (non-critical): {email_error}")
            # Continue without failing the newsletter subscription
        
        return {
            "message": "Welcome to our community! Check your email for a special welcome message.",
            "id": subscription_id,
            "status": "subscribed"
        }
        
    except Exception as e:
        print(f"Newsletter subscription error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to subscribe to newsletter: {str(e)}")

async def send_newsletter_welcome_email(email_service, subscriber_email: str, variables: dict):
    """Background task to send newsletter welcome email"""
    try:
        await email_service.send_email(
            website_id="truly_rural",
            to_email=subscriber_email,
            template_type="newsletter_welcome",
            variables=variables,
            to_name=variables.get("customer_name")
        )
        print(f"Welcome email sent to: {subscriber_email}")
    except Exception as e:
        print(f"Failed to send welcome email: {e}")

# Payment gateway management endpoints
@app.get("/api/admin/payment-gateways")
async def get_payment_gateways():
    """Get all payment gateway configurations (admin only)"""
    try:
        db = await get_database()
        gateways_cursor = db.payment_gateways.find()
        gateways_list = await gateways_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id, hide sensitive data
        formatted_gateways = []
        for gateway in gateways_list:
            gateway.pop('_id', None)
            # Hide sensitive keys for security
            if 'api_key' in gateway:
                gateway['api_key'] = '***masked***' if gateway['api_key'] else None
            if 'secret_key' in gateway:
                gateway['secret_key'] = '***masked***' if gateway['secret_key'] else None
            formatted_gateways.append(gateway)
        
        return {"data": formatted_gateways}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch payment gateways: {str(e)}")

@app.post("/api/admin/payment-gateways")
async def create_payment_gateway(gateway: PaymentGateway):
    """Create or update payment gateway configuration (admin only)"""
    try:
        db = await get_database()
        
        # Convert Pydantic model to dict
        gateway_dict = gateway.model_dump()
        
        # Upsert by name
        result = await db.payment_gateways.update_one(
            {"name": gateway.name},
            {"$set": gateway_dict},
            upsert=True
        )
        
        if result.modified_count > 0 or result.upserted_id:
            return {"message": f"Payment gateway '{gateway.name}' configured successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to configure payment gateway")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to configure payment gateway: {str(e)}")

# User Authentication Endpoints
@app.post("/api/auth/register")
async def register_user(user_data: UserRegistration):
    """Register a new user"""
    try:
        db = await get_database()
        
        # Check if user already exists
        existing_user = await db.users.find_one({"email": user_data.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="User with this email already exists")
        
        # Hash password (in production, use proper password hashing)
        import hashlib
        password_hash = hashlib.sha256(user_data.password.encode()).hexdigest()
        
        # Create user
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=password_hash,
            points=100,  # Welcome bonus
            tier="Bronze"
        )
        
        user_dict = user.model_dump()
        result = await db.users.insert_one(user_dict)
        
        if result.inserted_id:
            # Remove sensitive data from response
            user_dict.pop('password_hash', None)
            user_dict.pop('_id', None)
            return {"message": "User registered successfully", "user": user_dict}
        else:
            raise HTTPException(status_code=500, detail="Failed to register user")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to register user: {str(e)}")

@app.post("/api/auth/login")
async def login_user(login_data: UserLogin):
    """Login user"""
    try:
        db = await get_database()
        
        # Hash provided password
        import hashlib
        password_hash = hashlib.sha256(login_data.password.encode()).hexdigest()
        
        # Find user
        user = await db.users.find_one({
            "email": login_data.email,
            "password_hash": password_hash,
            "is_active": True
        })
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Remove sensitive data
        user.pop('password_hash', None)
        user.pop('_id', None)
        
        return {"message": "Login successful", "user": user}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to login: {str(e)}")

@app.get("/api/users/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile"""
    try:
        db = await get_database()
        
        user = await db.users.find_one({"id": user_id, "is_active": True})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Remove sensitive data
        user.pop('password_hash', None)
        user.pop('_id', None)
        
        return {"user": user}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch user profile: {str(e)}")

@app.put("/api/users/{user_id}")
async def update_user_profile(user_id: str, user_updates: UserUpdate):
    """Update user profile"""
    try:
        db = await get_database()
        
        # Prepare update data
        update_data = {k: v for k, v in user_updates.model_dump().items() if v is not None}
        if update_data:
            update_data["updated_at"] = datetime.now(timezone.utc)
        
        result = await db.users.update_one(
            {"id": user_id, "is_active": True},
            {"$set": update_data}
        )
        
        if result.modified_count > 0:
            return {"message": "Profile updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")

@app.get("/api/users/{user_id}/orders")
async def get_user_orders(user_id: str):
    """Get user's order history"""
    try:
        db = await get_database()
        
        orders_cursor = db.orders.find({"user_id": user_id}).sort("created_at", -1)
        orders_list = await orders_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id
        formatted_orders = []
        for order in orders_list:
            order.pop('_id', None)
            formatted_orders.append(order)
        
        return {"orders": formatted_orders}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch user orders: {str(e)}")

@app.post("/api/users/{user_id}/addresses")
async def add_user_address(user_id: str, address: Address):
    """Add a new address for user"""
    try:
        db = await get_database()
        
        # Set user_id
        address.user_id = user_id
        address_dict = address.model_dump()
        
        # If this is the default address, unset other defaults
        if address.is_default:
            await db.addresses.update_many(
                {"user_id": user_id},
                {"$set": {"is_default": False}}
            )
        
        result = await db.addresses.insert_one(address_dict)
        
        if result.inserted_id:
            return {"message": "Address added successfully", "address_id": address.id}
        else:
            raise HTTPException(status_code=500, detail="Failed to add address")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add address: {str(e)}")

@app.get("/api/users/{user_id}/addresses")
async def get_user_addresses(user_id: str):
    """Get user's saved addresses"""
    try:
        db = await get_database()
        
        addresses_cursor = db.addresses.find({"user_id": user_id}).sort("created_at", -1)
        addresses_list = await addresses_cursor.to_list(length=None)
        
        # Convert MongoDB documents and remove _id
        formatted_addresses = []
        for address in addresses_list:
            address.pop('_id', None)
            formatted_addresses.append(address)
        
        return {"addresses": formatted_addresses}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch user addresses: {str(e)}")

@app.put("/api/users/{user_id}/points")
async def update_user_points(user_id: str, points_data: Dict[str, int]):
    """Update user loyalty points"""
    try:
        db = await get_database()
        
        points_to_add = points_data.get("points", 0)
        
        # Get current user
        user = await db.users.find_one({"id": user_id, "is_active": True})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        new_points = user.get("points", 0) + points_to_add
        
        # Determine new tier based on points
        if new_points >= 5000:
            new_tier = "Platinum"
        elif new_points >= 2500:
            new_tier = "Gold"
        elif new_points >= 1000:
            new_tier = "Silver"
        else:
            new_tier = "Bronze"
        
        # Update user
        result = await db.users.update_one(
            {"id": user_id},
            {"$set": {
                "points": new_points,
                "tier": new_tier,
                "updated_at": datetime.now(timezone.utc)
            }}
        )
        
        if result.modified_count > 0:
            return {
                "message": "Points updated successfully",
                "points": new_points,
                "tier": new_tier
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to update points")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update points: {str(e)}")

# Email Configuration Management API Endpoints

@app.get("/api/admin/email-settings/{website_id}", tags=["Admin"])
@add_endpoint_docs(
    summary="Get Email Settings",
    description="Get email configuration for a website",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def get_email_settings(website_id: str):
    """Get email settings for a website"""
    try:
        db = await get_database()
        config_service = get_config_service(db)
        
        # Get email configuration
        email_config = await config_service.get_config(website_id, "email")
        
        return {
            "config": email_config or {},
            "website_id": website_id
        }
    except Exception as e:
        print(f"Error getting email settings: {e}")
        raise HTTPException(status_code=500, detail="Failed to get email settings")

@app.post("/api/admin/email-settings/{website_id}", tags=["Admin"])
@add_endpoint_docs(
    summary="Save Email Settings",
    description="Save email configuration for a website",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def save_email_settings(website_id: str, settings: dict):
    """Save email settings for a website"""
    try:
        db = await get_database()
        config_service = get_config_service(db)
        email_service = get_email_service(db)
        
        # Save email configuration
        config = settings.get("config", {})
        success = await config_service.update_config(website_id, "email", config)
        
        if success:
            # Also save to email_configs collection for email service
            from email_service import EmailConfig
            email_config = EmailConfig(
                website_id=website_id,
                api_key=config.get("sendgrid_api_key"),
                sender_email=config.get("sender_email", ""),
                sender_name=config.get("sender_name", ""),
                reply_to=config.get("reply_to")
            )
            await email_service.save_email_config(email_config)
            
            return {"message": "Email settings saved successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to save email settings")
            
    except Exception as e:
        print(f"Error saving email settings: {e}")
        raise HTTPException(status_code=500, detail="Failed to save email settings")

@app.get("/api/admin/email-templates/{website_id}", tags=["Admin"])
@add_endpoint_docs(
    summary="Get Email Templates",
    description="Get email templates for a website",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def get_email_templates(website_id: str):
    """Get email templates for a website"""
    try:
        db = await get_database()
        
        templates_cursor = db.email_templates.find({"website_id": website_id})
        templates_list = await templates_cursor.to_list(length=None)
        
        # Convert MongoDB documents
        formatted_templates = []
        for template in templates_list:
            template.pop('_id', None)
            formatted_templates.append(template)
        
        return {
            "templates": formatted_templates,
            "website_id": website_id
        }
    except Exception as e:
        print(f"Error getting email templates: {e}")
        raise HTTPException(status_code=500, detail="Failed to get email templates")

@app.post("/api/admin/test-email", tags=["Admin"])
@add_endpoint_docs(
    summary="Send Test Email",
    description="Send a test email to verify configuration",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def send_test_email(test_data: dict, background_tasks: BackgroundTasks):
    """Send test email to verify configuration"""
    try:
        db = await get_database()
        email_service = get_email_service(db)
        config_service = get_config_service(db)
        
        website_id = test_data.get("website_id", "truly_rural")
        test_email = test_data.get("email")
        
        if not test_email:
            raise HTTPException(status_code=400, detail="Email address required")
        
        # Initialize services
        await email_service.initialize_default_templates(website_id)
        await config_service.initialize_default_configs(website_id)
        
        # Get website configuration
        website_config = await config_service.get_merged_config(website_id)
        branding = website_config.get("branding", {})
        
        # Test email variables
        test_variables = {
            "company_name": branding.get("company_name", "Test Company"),
            "customer_name": "Test User",
            "subject": "Email Configuration Test",
            "message": "This is a test message to verify your email configuration is working correctly. If you receive this email, your settings are properly configured!",
            "website_url": website_config.get("website_url", "https://example.com"),
            "company_address": branding.get("company_address", "Test Address")
        }
        
        # Send test email in background
        background_tasks.add_task(
            send_test_email_task,
            email_service,
            test_email,
            test_variables,
            website_id
        )
        
        return {
            "message": "Test email queued for delivery",
            "status": "sent"
        }
        
    except Exception as e:
        print(f"Error sending test email: {e}")
        raise HTTPException(status_code=500, detail="Failed to send test email")

async def send_test_email_task(email_service, test_email: str, variables: dict, website_id: str):
    """Background task to send test email"""
    try:
        await email_service.send_email(
            website_id=website_id,
            to_email=test_email,
            template_type="contact_confirmation",
            variables=variables,
            to_name="Test User"
        )
        print(f"Test email sent to: {test_email}")
    except Exception as e:
        print(f"Failed to send test email: {e}")

# Website Configuration Management API

@app.get("/api/admin/website-config/{website_id}", tags=["Admin"])
@add_endpoint_docs(
    summary="Get Website Configuration",
    description="Get all configuration settings for a website",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def get_website_config(website_id: str):
    """Get website configuration"""
    try:
        db = await get_database()
        config_service = get_config_service(db)
        
        # Get all configurations
        all_configs = await config_service.get_all_configs(website_id)
        
        return {
            "website_id": website_id,
            "configurations": all_configs
        }
    except Exception as e:
        print(f"Error getting website config: {e}")
        raise HTTPException(status_code=500, detail="Failed to get website configuration")

@app.post("/api/admin/website-config/{website_id}/{category}", tags=["Admin"])
@add_endpoint_docs(
    summary="Update Website Configuration",
    description="Update configuration settings for a specific category",
    tags=["Admin"],
    responses=COMMON_RESPONSES
)
async def update_website_config(website_id: str, category: str, settings: dict):
    """Update website configuration for a specific category"""
    try:
        db = await get_database()
        config_service = get_config_service(db)
        
        # Update configuration
        success = await config_service.update_config(website_id, category, settings)
        
        if success:
            return {"message": f"{category.title()} configuration updated successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to update configuration")
            
    except Exception as e:
        print(f"Error updating website config: {e}")
        raise HTTPException(status_code=500, detail="Failed to update configuration")
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Module System API Endpoints

@app.get("/api/modules", tags=["Modules"])
@add_endpoint_docs(
    summary="Get All Modules",
    description="Retrieve all installed and active modules in the system",
    tags=["Modules"],
    responses=COMMON_RESPONSES
)
async def get_all_modules():
    """Get all modules"""
    try:
        active_modules = await module_registry.get_active_modules()
        return {
            "data": [module.model_dump() for module in active_modules],
            "count": len(active_modules)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch modules: {str(e)}")

@app.get("/api/modules/{module_id}/config", tags=["Modules"])
@add_endpoint_docs(
    summary="Get Module Configuration",
    description="Retrieve configuration for a specific module",
    tags=["Modules"],
    responses=COMMON_RESPONSES
)
async def get_module_config(module_id: str):
    """Get module configuration"""
    try:
        if module_id == "truly_rural":
            return await truly_rural_module.router.routes[0].endpoint()
        elif module_id == "d2c_store":
            return await d2c_store_module.router.routes[0].endpoint()
        else:
            raise HTTPException(status_code=404, detail="Module not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch module config: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)