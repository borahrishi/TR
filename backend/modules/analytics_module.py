"""
Analytics Module
Modular analytics system for tracking and business intelligence
"""

from fastapi import APIRouter, Request
from typing import Dict, Any, List
from datetime import datetime, timezone

from module_system import FeatureModule, Module, ModuleType, ModuleStatus
from analytics import analytics_service, EventType

class AnalyticsModule(FeatureModule):
    """Analytics feature module"""
    
    def get_module_info(self) -> Module:
        return Module(
            id="analytics",
            name="Analytics & Business Intelligence",
            version="1.0.0",
            type=ModuleType.ANALYTICS,
            status=ModuleStatus.ACTIVE,
            dependencies=[],
            config_schema={
                "tracking_enabled": {"type": "boolean", "default": True},
                "data_retention_days": {"type": "integer", "default": 365},
                "google_analytics_id": {"type": "string", "default": ""},
                "facebook_pixel_id": {"type": "string", "default": ""},
                "custom_events_enabled": {"type": "boolean", "default": True},
                "real_time_analytics": {"type": "boolean", "default": True}
            },
            api_endpoints=[
                "/api/analytics/summary",
                "/api/analytics/events",
                "/api/analytics/metrics",
                "/api/analytics/system-health",
                "/api/analytics/track-event"
            ],
            database_collections=["analytics_events", "business_metrics", "system_metrics", "user_sessions"]
        )
    
    def setup_routes(self):
        """Setup analytics routes"""
        
        @self.router.get("/analytics/dashboard/{website_id}")
        async def get_website_analytics(website_id: str, days: int = 7):
            """Get analytics dashboard for specific website"""
            try:
                # Filter analytics by website
                summary = await analytics_service.get_analytics_summary(days)
                
                # Add website-specific filtering here
                website_summary = {
                    **summary,
                    "website_id": website_id,
                    "period": f"Last {days} days"
                }
                
                return {"data": website_summary}
            except Exception as e:
                return {"error": f"Failed to fetch analytics: {str(e)}"}
        
        @self.router.post("/analytics/track")
        async def track_custom_event(event_data: dict, request: Request):
            """Track custom analytics event"""
            try:
                from analytics import track_user_event
                
                await track_user_event(
                    event_type=event_data.get("event_type"),
                    user_id=event_data.get("user_id"),
                    properties={
                        **event_data.get("properties", {}),
                        "website": event_data.get("website"),
                        "module": "custom_tracking"
                    },
                    request=request
                )
                
                return {"message": "Event tracked successfully"}
            except Exception as e:
                return {"error": f"Failed to track event: {str(e)}"}
        
        @self.router.get("/analytics/config/{website_id}")
        async def get_analytics_config(website_id: str):
            """Get analytics configuration for website"""
            return {
                "website_id": website_id,
                "config": self.config,
                "tracking_enabled": self.config.get("tracking_enabled", True),
                "integrations": {
                    "google_analytics": bool(self.config.get("google_analytics_id")),
                    "facebook_pixel": bool(self.config.get("facebook_pixel_id")),
                    "custom_events": self.config.get("custom_events_enabled", True)
                }
            }
    
    def get_frontend_components(self) -> List[Dict[str, Any]]:
        """Return frontend components for analytics module"""
        return [
            {
                "id": "analytics_dashboard",
                "name": "Analytics Dashboard",
                "description": "Comprehensive analytics dashboard component",
                "props": ["website_id", "time_range", "metrics"]
            },
            {
                "id": "event_tracker",
                "name": "Event Tracker",
                "description": "Component for tracking custom events",
                "props": ["event_type", "properties", "auto_track"]
            },
            {
                "id": "conversion_funnel",
                "name": "Conversion Funnel",
                "description": "Visualization of conversion funnel",
                "props": ["steps", "website_id", "time_range"]
            },
            {
                "id": "real_time_metrics",
                "name": "Real-time Metrics",
                "description": "Live metrics display component",
                "props": ["metrics", "refresh_interval", "website_id"]
            }
        ]
    
    async def initialize(self, database):
        """Initialize analytics module"""
        self.database = database
        # Analytics service is already initialized globally
        print("Analytics module initialized")
    
    async def activate(self) -> bool:
        """Activate analytics module"""
        return True
    
    async def deactivate(self) -> bool:
        """Deactivate analytics module"""
        return True