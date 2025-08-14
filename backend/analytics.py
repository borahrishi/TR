"""
Production-ready Analytics and Event Tracking System
Handles all user behavior tracking, business metrics, and system performance monitoring
"""

from fastapi import Request, Response
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
import json
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from enum import Enum

class EventType(str, Enum):
    # User Events
    USER_SIGNUP = "user_signup"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    
    # Page Events
    PAGE_VIEW = "page_view"
    PAGE_EXIT = "page_exit"
    
    # E-commerce Events
    PRODUCT_VIEW = "product_view"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_INITIATED = "checkout_initiated"
    PAYMENT_INITIATED = "payment_initiated"
    PAYMENT_SUCCESS = "payment_success"
    PAYMENT_FAILED = "payment_failed"
    ORDER_COMPLETED = "order_completed"
    
    # Engagement Events
    CONTACT_FORM_SUBMITTED = "contact_form_submitted"
    NEWSLETTER_SUBSCRIBED = "newsletter_subscribed"
    SEARCH_PERFORMED = "search_performed"
    FILTER_APPLIED = "filter_applied"
    
    # System Events
    API_REQUEST = "api_request"
    API_ERROR = "api_error"
    SYSTEM_ERROR = "system_error"

class AnalyticsEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: EventType
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    properties: Dict[str, Any] = {}
    context: Dict[str, Any] = {}  # Browser, device, location info
    page_url: Optional[str] = None
    referrer: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None

class BusinessMetric(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metric_name: str
    metric_value: float
    metric_unit: str  # count, currency, percentage, seconds, etc.
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    dimensions: Dict[str, Any] = {}  # Additional context like channel, product_category, etc.

class SystemMetric(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metric_name: str
    metric_value: float
    service_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    tags: Dict[str, str] = {}

class UserSession(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: Optional[str] = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: Optional[datetime] = None
    page_views: int = 0
    events_count: int = 0
    device_info: Dict[str, Any] = {}
    location_info: Dict[str, Any] = {}
    referrer: Optional[str] = None
    utm_params: Dict[str, str] = {}

class AnalyticsService:
    def __init__(self):
        self.db_client = None
        self.database = None
        self.events_buffer = []
        self.buffer_size = 100  # Batch events for performance
        
    async def initialize(self):
        """Initialize database connection for analytics"""
        try:
            mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
            self.db_client = AsyncIOMotorClient(mongo_url)
            self.database = self.db_client["truly_rural"]
            
            # Create indexes for better performance
            await self.create_indexes()
            print("Analytics service initialized successfully")
        except Exception as e:
            print(f"Failed to initialize analytics service: {e}")
    
    async def create_indexes(self):
        """Create database indexes for optimal query performance"""
        try:
            # Events collection indexes
            await self.database.analytics_events.create_index([("timestamp", -1)])
            await self.database.analytics_events.create_index([("event_type", 1), ("timestamp", -1)])
            await self.database.analytics_events.create_index([("user_id", 1), ("timestamp", -1)])
            await self.database.analytics_events.create_index([("session_id", 1)])
            
            # Metrics collection indexes
            await self.database.business_metrics.create_index([("timestamp", -1)])
            await self.database.business_metrics.create_index([("metric_name", 1), ("timestamp", -1)])
            await self.database.system_metrics.create_index([("timestamp", -1)])
            await self.database.system_metrics.create_index([("service_name", 1), ("timestamp", -1)])
            
            # Sessions collection indexes
            await self.database.user_sessions.create_index([("user_id", 1)])
            await self.database.user_sessions.create_index([("started_at", -1)])
            
        except Exception as e:
            print(f"Failed to create analytics indexes: {e}")
    
    async def track_event(self, event: AnalyticsEvent):
        """Track a single analytics event"""
        try:
            # Add to buffer for batch processing
            self.events_buffer.append(event.model_dump())
            
            # Flush buffer if it's full
            if len(self.events_buffer) >= self.buffer_size:
                await self.flush_events()
                
        except Exception as e:
            print(f"Error tracking event: {e}")
    
    async def flush_events(self):
        """Flush events buffer to database"""
        if not self.events_buffer or self.database is None:
            return
            
        try:
            await self.database.analytics_events.insert_many(self.events_buffer)
            self.events_buffer.clear()
        except Exception as e:
            print(f"Error flushing events: {e}")
    
    async def track_business_metric(self, metric: BusinessMetric):
        """Track a business metric"""
        try:
            if self.database is not None:
                await self.database.business_metrics.insert_one(metric.model_dump())
        except Exception as e:
            print(f"Error tracking business metric: {e}")
    
    async def track_system_metric(self, metric: SystemMetric):
        """Track a system metric"""
        try:
            if self.database is not None:
                await self.database.system_metrics.insert_one(metric.model_dump())
        except Exception as e:
            print(f"Error tracking system metric: {e}")
    
    async def get_analytics_summary(self, days: int = 7) -> Dict[str, Any]:
        """Get analytics summary for the dashboard"""
        try:
            if self.database is None:
                return {}
            
            from_date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            from_date = from_date.replace(day=from_date.day - days)
            
            # Get key metrics
            total_users = await self.database.analytics_events.distinct("user_id", {
                "timestamp": {"$gte": from_date},
                "user_id": {"$ne": None}
            })
            
            total_sessions = await self.database.user_sessions.count_documents({
                "started_at": {"$gte": from_date}
            })
            
            total_page_views = await self.database.analytics_events.count_documents({
                "event_type": EventType.PAGE_VIEW,
                "timestamp": {"$gte": from_date}
            })
            
            # E-commerce metrics
            total_orders = await self.database.analytics_events.count_documents({
                "event_type": EventType.ORDER_COMPLETED,
                "timestamp": {"$gte": from_date}
            })
            
            # Get conversion funnel
            checkout_initiated = await self.database.analytics_events.count_documents({
                "event_type": EventType.CHECKOUT_INITIATED,
                "timestamp": {"$gte": from_date}
            })
            
            payment_success = await self.database.analytics_events.count_documents({
                "event_type": EventType.PAYMENT_SUCCESS,
                "timestamp": {"$gte": from_date}
            })
            
            # Calculate conversion rates
            conversion_rate = (payment_success / checkout_initiated * 100) if checkout_initiated > 0 else 0
            
            return {
                "period_days": days,
                "unique_users": len(total_users),
                "total_sessions": total_sessions,
                "total_page_views": total_page_views,
                "total_orders": total_orders,
                "checkout_initiated": checkout_initiated,
                "payment_success": payment_success,
                "conversion_rate": round(conversion_rate, 2),
                "avg_session_duration": await self._get_avg_session_duration(from_date),
                "top_pages": await self._get_top_pages(from_date),
                "revenue_metrics": await self._get_revenue_metrics(from_date)
            }
            
        except Exception as e:
            print(f"Error getting analytics summary: {e}")
            return {}
    
    async def _get_avg_session_duration(self, from_date: datetime) -> float:
        """Calculate average session duration in minutes"""
        try:
            pipeline = [
                {"$match": {
                    "started_at": {"$gte": from_date},
                    "ended_at": {"$ne": None}
                }},
                {"$project": {
                    "duration": {"$subtract": ["$ended_at", "$started_at"]}
                }},
                {"$group": {
                    "_id": None,
                    "avg_duration": {"$avg": "$duration"}
                }}
            ]
            
            result = await self.database.user_sessions.aggregate(pipeline).to_list(1)
            if result:
                # Convert milliseconds to minutes
                return round(result[0]["avg_duration"] / (1000 * 60), 2)
            return 0
        except:
            return 0
    
    async def _get_top_pages(self, from_date: datetime, limit: int = 10) -> List[Dict]:
        """Get top pages by views"""
        try:
            pipeline = [
                {"$match": {
                    "event_type": EventType.PAGE_VIEW,
                    "timestamp": {"$gte": from_date},
                    "page_url": {"$ne": None}
                }},
                {"$group": {
                    "_id": "$page_url",
                    "views": {"$sum": 1},
                    "unique_users": {"$addToSet": "$user_id"}
                }},
                {"$project": {
                    "page": "$_id",
                    "views": 1,
                    "unique_users": {"$size": "$unique_users"}
                }},
                {"$sort": {"views": -1}},
                {"$limit": limit}
            ]
            
            return await self.database.analytics_events.aggregate(pipeline).to_list(limit)
        except:
            return []
    
    async def _get_revenue_metrics(self, from_date: datetime) -> Dict[str, float]:
        """Get revenue-related metrics"""
        try:
            pipeline = [
                {"$match": {
                    "metric_name": "revenue",
                    "timestamp": {"$gte": from_date}
                }},
                {"$group": {
                    "_id": None,
                    "total_revenue": {"$sum": "$metric_value"},
                    "avg_order_value": {"$avg": "$metric_value"}
                }}
            ]
            
            result = await self.database.business_metrics.aggregate(pipeline).to_list(1)
            if result:
                return {
                    "total_revenue": round(result[0]["total_revenue"], 2),
                    "avg_order_value": round(result[0]["avg_order_value"], 2)
                }
            return {"total_revenue": 0, "avg_order_value": 0}
        except:
            return {"total_revenue": 0, "avg_order_value": 0}

# Global analytics service instance
analytics_service = AnalyticsService()

async def track_user_event(event_type: EventType, user_id: str = None, properties: Dict = None, request: Request = None):
    """Convenience function to track user events"""
    if properties is None:
        properties = {}
    
    context = {}
    if request:
        context = {
            "user_agent": request.headers.get("user-agent"),
            "referer": request.headers.get("referer"),
            "ip_address": request.client.host if request.client else None,
        }
    
    event = AnalyticsEvent(
        event_type=event_type,
        user_id=user_id,
        properties=properties,
        context=context,
        page_url=str(request.url) if request else None,
        referrer=request.headers.get("referer") if request else None,
        user_agent=request.headers.get("user-agent") if request else None,
        ip_address=request.client.host if request and request.client else None
    )
    
    await analytics_service.track_event(event)

async def track_business_event(metric_name: str, value: float, unit: str = "count", dimensions: Dict = None):
    """Convenience function to track business metrics"""
    if dimensions is None:
        dimensions = {}
    
    metric = BusinessMetric(
        metric_name=metric_name,
        metric_value=value,
        metric_unit=unit,
        dimensions=dimensions
    )
    
    await analytics_service.track_business_metric(metric)