from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid

# Import our new models and services
from models import *
from admin_auth import get_current_admin, require_permissions
from shipping_integration import MockShippingCalculator, TrackingService
from email_automation import EmailAutomation, email_service

# Enhanced API endpoints for world-class D2C functionality

class ReviewCreate(BaseModel):
    product_id: str
    rating: int
    title: str
    content: str
    images: List[str] = []

class ShippingCalculationRequest(BaseModel):
    items: List[Dict[str, Any]]
    destination_address: Dict[str, str]

# REVIEWS AND RATINGS SYSTEM
@app.post("/api/reviews")
async def create_review(review_data: ReviewCreate, background_tasks: BackgroundTasks):
    """Create a new product review"""
    try:
        db = await get_database()
        
        # Create review
        review = Review(
            product_id=review_data.product_id,
            user_id="current_user_id",  # Get from auth
            rating=review_data.rating,
            title=review_data.title,
            content=review_data.content,
            images=review_data.images,
            is_verified=True,  # Check if user purchased the product
            is_approved=False  # Admin moderation required
        )
        
        review_dict = review.model_dump()
        result = await db.reviews.insert_one(review_dict)
        
        if result.inserted_id:
            # Update product rating
            await update_product_rating(review_data.product_id)
            
            return {"message": "Review submitted successfully", "review_id": review.id}
        else:
            raise HTTPException(status_code=500, detail="Failed to create review")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create review: {str(e)}")

@app.get("/api/products/{product_id}/reviews")
async def get_product_reviews(product_id: str, page: int = 1, limit: int = 10):
    """Get reviews for a specific product"""
    try:
        db = await get_database()
        
        skip = (page - 1) * limit
        reviews_cursor = db.reviews.find({
            "product_id": product_id,
            "is_approved": True
        }).sort("created_at", -1).skip(skip).limit(limit)
        
        reviews = await reviews_cursor.to_list(length=limit)
        total_reviews = await db.reviews.count_documents({
            "product_id": product_id,
            "is_approved": True
        })
        
        # Remove MongoDB _id and format
        formatted_reviews = []
        for review in reviews:
            review.pop('_id', None)
            formatted_reviews.append(review)
        
        return {
            "reviews": formatted_reviews,
            "total": total_reviews,
            "page": page,
            "pages": (total_reviews + limit - 1) // limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch reviews: {str(e)}")

@app.post("/api/reviews/{review_id}/helpful")
async def mark_review_helpful(review_id: str):
    """Mark a review as helpful"""
    try:
        db = await get_database()
        
        # Check if user already marked this review as helpful
        user_id = "current_user_id"  # Get from auth
        existing = await db.review_helpful.find_one({
            "review_id": review_id,
            "user_id": user_id
        })
        
        if existing:
            return {"message": "Already marked as helpful"}
        
        # Add helpful vote
        helpful_vote = ReviewHelpful(review_id=review_id, user_id=user_id)
        await db.review_helpful.insert_one(helpful_vote.model_dump())
        
        # Update review helpful count
        await db.reviews.update_one(
            {"id": review_id},
            {"$inc": {"helpful_count": 1}}
        )
        
        return {"message": "Review marked as helpful"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to mark review helpful: {str(e)}")

# SHIPPING INTEGRATION
@app.post("/api/shipping/calculate")
async def calculate_shipping_rates(request: ShippingCalculationRequest):
    """Calculate shipping rates for order"""
    try:
        from shipping_integration import ShippingItem, ShippingAddress
        
        # Convert request data to shipping objects
        items = []
        for item_data in request.items:
            item = ShippingItem(
                name=item_data['name'],
                quantity=item_data['quantity'],
                weight=item_data.get('weight', 1.0),  # Default 1 lb
                value=item_data['price'] * item_data['quantity'],
                sku=item_data.get('sku')
            )
            items.append(item)
        
        # Create destination address
        addr_data = request.destination_address
        destination = ShippingAddress(
            name=addr_data['name'],
            street1=addr_data['street'],
            city=addr_data['city'],
            state=addr_data.get('state', ''),
            zip=addr_data['zip'],
            country=addr_data.get('country', 'US')
        )
        
        # Calculate rates
        calculator = MockShippingCalculator()
        rates = calculator.calculate_shipping_cost(items, destination)
        
        return {"shipping_rates": [rate.model_dump() for rate in rates]}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate shipping: {str(e)}")

@app.get("/api/orders/{order_id}/tracking")
async def get_order_tracking(order_id: str):
    """Get tracking information for an order"""
    try:
        db = await get_database()
        
        # Get order
        order = await db.orders.find_one({"id": order_id})
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Get tracking info
        tracking = await db.shipment_tracking.find_one({"order_id": order_id})
        if not tracking:
            # Generate mock tracking data
            tracking_service = TrackingService()
            mock_tracking = tracking_service.get_mock_tracking_info(f"TRK{order_id[:8]}")
            return {"tracking": mock_tracking}
        
        tracking.pop('_id', None)
        return {"tracking": tracking}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get tracking info: {str(e)}")

# ADVANCED ANALYTICS
@app.get("/api/admin/analytics/overview")
async def get_analytics_overview(current_admin = Depends(require_permissions(["analytics.read"]))):
    """Get analytics overview for admin dashboard"""
    try:
        db = await get_database()
        
        # Calculate key metrics
        total_orders = await db.orders.count_documents({})
        total_revenue = await db.orders.aggregate([
            {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
        ]).to_list(length=1)
        
        total_customers = await db.users.count_documents({"is_active": True})
        
        # Mock data for now - replace with real calculations
        analytics = {
            "overview": {
                "revenue": {"value": total_revenue[0]["total"] if total_revenue else 0, "change": 12.5, "trend": "up"},
                "orders": {"value": total_orders, "change": 8.3, "trend": "up"},
                "customers": {"value": total_customers, "change": 15.2, "trend": "up"},
                "conversion_rate": {"value": 3.2, "change": -0.5, "trend": "down"},
                "avg_order_value": {"value": 234.56, "change": 5.8, "trend": "up"}
            }
        }
        
        return {"data": analytics}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")

@app.get("/api/admin/analytics/products")
async def get_product_analytics(current_admin = Depends(require_permissions(["analytics.read"]))):
    """Get product performance analytics"""
    try:
        db = await get_database()
        
        # Get top products by revenue
        pipeline = [
            {"$unwind": "$items"},
            {"$group": {
                "_id": "$items.id",
                "name": {"$first": "$items.name"},
                "total_revenue": {"$sum": {"$multiply": ["$items.price", "$items.quantity"]}},
                "total_units": {"$sum": "$items.quantity"}
            }},
            {"$sort": {"total_revenue": -1}},
            {"$limit": 10}
        ]
        
        top_products = await db.orders.aggregate(pipeline).to_list(length=10)
        
        return {"data": {"top_products": top_products}}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get product analytics: {str(e)}")

# CUSTOMER SERVICE INTEGRATION
@app.post("/api/support/tickets")
async def create_support_ticket(ticket_data: Dict[str, Any]):
    """Create a new support ticket"""
    try:
        db = await get_database()
        
        ticket = SupportTicket(
            ticket_number=f"TK-{str(uuid.uuid4())[:6].upper()}",
            email=ticket_data['email'],
            name=ticket_data['name'],
            subject=ticket_data['subject'],
            message=ticket_data['message'],
            category=ticket_data.get('category', 'other'),
            priority=ticket_data.get('priority', 'medium')
        )
        
        ticket_dict = ticket.model_dump()
        result = await db.support_tickets.insert_one(ticket_dict)
        
        if result.inserted_id:
            return {"message": "Support ticket created", "ticket_number": ticket.ticket_number}
        else:
            raise HTTPException(status_code=500, detail="Failed to create ticket")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create support ticket: {str(e)}")

@app.get("/api/admin/support/tickets")
async def get_support_tickets(current_admin = Depends(require_permissions(["support.manage"]))):
    """Get all support tickets for admin"""
    try:
        db = await get_database()
        
        tickets_cursor = db.support_tickets.find().sort("created_at", -1)
        tickets = await tickets_cursor.to_list(length=None)
        
        formatted_tickets = []
        for ticket in tickets:
            ticket.pop('_id', None)
            formatted_tickets.append(ticket)
        
        return {"data": formatted_tickets}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get support tickets: {str(e)}")

# EMAIL AUTOMATION TRIGGERS
@app.post("/api/admin/email/send-welcome")
async def trigger_welcome_email(email_data: Dict[str, str], background_tasks: BackgroundTasks):
    """Trigger welcome email for new user"""
    try:
        automation = EmailAutomation(await get_database())
        background_tasks.add_task(
            automation.send_welcome_email,
            email_data['email'],
            email_data['name']
        )
        
        return {"message": "Welcome email queued"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send welcome email: {str(e)}")

# COUPON AND DISCOUNT SYSTEM
@app.post("/api/admin/coupons")
async def create_coupon(coupon_data: Dict[str, Any], current_admin = Depends(require_permissions(["product.create"]))):
    """Create a new coupon"""
    try:
        db = await get_database()
        
        coupon = Coupon(
            code=coupon_data['code'].upper(),
            name=coupon_data['name'],
            discount_type=coupon_data['discount_type'],
            discount_value=coupon_data['discount_value'],
            minimum_amount=coupon_data.get('minimum_amount'),
            usage_limit=coupon_data.get('usage_limit'),
            valid_from=datetime.fromisoformat(coupon_data['valid_from']),
            valid_until=datetime.fromisoformat(coupon_data['valid_until']),
            applicable_products=coupon_data.get('applicable_products', [])
        )
        
        # Check if coupon code already exists
        existing = await db.coupons.find_one({"code": coupon.code})
        if existing:
            raise HTTPException(status_code=400, detail="Coupon code already exists")
        
        coupon_dict = coupon.model_dump()
        result = await db.coupons.insert_one(coupon_dict)
        
        if result.inserted_id:
            return {"message": "Coupon created successfully", "coupon_id": coupon.id}
        else:
            raise HTTPException(status_code=500, detail="Failed to create coupon")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create coupon: {str(e)}")

@app.post("/api/coupons/validate")
async def validate_coupon(coupon_data: Dict[str, Any]):
    """Validate a coupon code"""
    try:
        db = await get_database()
        
        coupon = await db.coupons.find_one({
            "code": coupon_data['code'].upper(),
            "is_active": True
        })
        
        if not coupon:
            raise HTTPException(status_code=404, detail="Invalid coupon code")
        
        # Check validity dates
        now = datetime.now(timezone.utc)
        valid_from = coupon['valid_from']
        valid_until = coupon['valid_until']
        
        if now < valid_from or now > valid_until:
            raise HTTPException(status_code=400, detail="Coupon has expired")
        
        # Check usage limit
        if coupon.get('usage_limit') and coupon.get('used_count', 0) >= coupon['usage_limit']:
            raise HTTPException(status_code=400, detail="Coupon usage limit reached")
        
        # Check minimum amount
        order_total = coupon_data.get('order_total', 0)
        if coupon.get('minimum_amount') and order_total < coupon['minimum_amount']:
            raise HTTPException(status_code=400, detail=f"Minimum order amount of ${coupon['minimum_amount']} required")
        
        # Calculate discount
        discount_amount = 0
        if coupon['discount_type'] == 'percentage':
            discount_amount = (order_total * coupon['discount_value']) / 100
        elif coupon['discount_type'] == 'fixed_amount':
            discount_amount = coupon['discount_value']
        
        coupon.pop('_id', None)
        return {
            "valid": True,
            "coupon": coupon,
            "discount_amount": discount_amount
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to validate coupon: {str(e)}")

# INVENTORY MANAGEMENT
@app.get("/api/admin/inventory/alerts")
async def get_inventory_alerts(current_admin = Depends(require_permissions(["product.read"]))):
    """Get inventory alerts for low stock items"""
    try:
        db = await get_database()
        
        # Find products with low stock
        low_stock_products = await db.products.find({
            "$expr": {"$lte": ["$stock_quantity", "$low_stock_threshold"]}
        }).to_list(length=None)
        
        alerts = []
        for product in low_stock_products:
            alert_type = "out_of_stock" if product['stock_quantity'] == 0 else "low_stock"
            alerts.append({
                "product_id": product['id'],
                "product_name": product['name'],
                "current_stock": product['stock_quantity'],
                "threshold": product['low_stock_threshold'],
                "alert_type": alert_type,
                "priority": "high" if product['stock_quantity'] == 0 else "medium"
            })
        
        return {"data": alerts}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get inventory alerts: {str(e)}")

# RETURN/REFUND MANAGEMENT
@app.post("/api/returns")
async def create_return_request(return_data: Dict[str, Any]):
    """Create a return request"""
    try:
        db = await get_database()
        
        return_request = ReturnRequest(
            return_number=f"RET-{str(uuid.uuid4())[:8].upper()}",
            order_id=return_data['order_id'],
            user_id=return_data['user_id'],
            items=return_data['items'],
            reason=return_data['reason'],
            condition=return_data.get('condition', 'used'),
            refund_amount=return_data['refund_amount'],
            return_method=return_data.get('return_method', 'mail')
        )
        
        return_dict = return_request.model_dump()
        result = await db.return_requests.insert_one(return_dict)
        
        if result.inserted_id:
            return {"message": "Return request created", "return_number": return_request.return_number}
        else:
            raise HTTPException(status_code=500, detail="Failed to create return request")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create return request: {str(e)}")

# Helper functions
async def update_product_rating(product_id: str):
    """Update product's average rating"""
    db = await get_database()
    
    # Calculate average rating
    pipeline = [
        {"$match": {"product_id": product_id, "is_approved": True}},
        {"$group": {
            "_id": None,
            "avg_rating": {"$avg": "$rating"},
            "review_count": {"$sum": 1}
        }}
    ]
    
    result = await db.reviews.aggregate(pipeline).to_list(length=1)
    
    if result:
        avg_rating = round(result[0]["avg_rating"], 1)
        review_count = result[0]["review_count"]
        
        await db.products.update_one(
            {"id": product_id},
            {"$set": {
                "rating": avg_rating,
                "review_count": review_count,
                "updated_at": datetime.now(timezone.utc)
            }}
        )

# Add these to your main server.py file
# The endpoints above should be added to your existing FastAPI app