"""
Production-ready Middleware for Analytics, Logging, and Performance Monitoring
"""

from fastapi import Request, Response
from fastapi.responses import JSONResponse
import time
import json
from typing import Callable
import asyncio
from .analytics import analytics_service, track_user_event, track_business_event, EventType, SystemMetric
import traceback

class AnalyticsMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        start_time = time.time()
        
        # Track API request
        await self._track_api_request(request)
        
        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                # Calculate response time
                response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                
                # Track system metrics
                await self._track_system_metrics(request, message, response_time)
                
                # Track business events based on endpoint
                await self._track_business_events(request, message)
                
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as e:
            # Track errors
            await self._track_error(request, e)
            # Re-raise the exception
            raise

    async def _track_api_request(self, request: Request):
        """Track API request event"""
        try:
            await track_user_event(
                event_type=EventType.API_REQUEST,
                properties={
                    "method": request.method,
                    "path": request.url.path,
                    "query_params": dict(request.query_params)
                },
                request=request
            )
        except Exception as e:
            print(f"Error tracking API request: {e}")

    async def _track_system_metrics(self, request: Request, response_message: dict, response_time: float):
        """Track system performance metrics"""
        try:
            status_code = response_message.get("status", 200)
            
            # Track response time
            metric = SystemMetric(
                metric_name="api_response_time",
                metric_value=response_time,
                service_name="truly_rural_api",
                tags={
                    "endpoint": request.url.path,
                    "method": request.method,
                    "status_code": str(status_code)
                }
            )
            await analytics_service.track_system_metric(metric)
            
            # Track status code distribution
            metric = SystemMetric(
                metric_name="api_status_code",
                metric_value=1,
                service_name="truly_rural_api",
                tags={
                    "endpoint": request.url.path,
                    "method": request.method,
                    "status_code": str(status_code)
                }
            )
            await analytics_service.track_system_metric(metric)
            
        except Exception as e:
            print(f"Error tracking system metrics: {e}")

    async def _track_business_events(self, request: Request, response_message: dict):
        """Track business events based on API endpoints"""
        try:
            path = request.url.path
            method = request.method
            status_code = response_message.get("status", 200)
            
            # Only track successful requests
            if status_code >= 400:
                return
            
            # Track specific business events
            if path == "/api/contact" and method == "POST":
                await track_business_event("contact_form_submission", 1)
                
            elif path == "/api/newsletter/subscribe" and method == "POST":
                await track_business_event("newsletter_subscription", 1)
                
            elif path.startswith("/api/payments/v1/checkout/session") and method == "POST":
                await track_business_event("checkout_initiated", 1)
                
            elif path == "/api/orders" and method == "POST":
                await track_business_event("order_created", 1)
                
        except Exception as e:
            print(f"Error tracking business events: {e}")

    async def _track_error(self, request: Request, error: Exception):
        """Track API errors"""
        try:
            await track_user_event(
                event_type=EventType.API_ERROR,
                properties={
                    "method": request.method,
                    "path": request.url.path,
                    "error_type": type(error).__name__,
                    "error_message": str(error),
                    "traceback": traceback.format_exc()
                },
                request=request
            )
            
            # Track system error metric
            metric = SystemMetric(
                metric_name="api_error",
                metric_value=1,
                service_name="truly_rural_api",
                tags={
                    "endpoint": request.url.path,
                    "method": request.method,
                    "error_type": type(error).__name__
                }
            )
            await analytics_service.track_system_metric(metric)
            
        except Exception as e:
            print(f"Error tracking error: {e}")

class CORSAndSecurityMiddleware:
    """Enhanced CORS and Security Headers Middleware"""
    
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                headers = dict(message.get("headers", []))
                
                # Add security headers
                security_headers = {
                    b"x-content-type-options": b"nosniff",
                    b"x-frame-options": b"DENY",
                    b"x-xss-protection": b"1; mode=block",
                    b"strict-transport-security": b"max-age=31536000; includeSubDomains",
                    b"referrer-policy": b"strict-origin-when-cross-origin",
                    b"permissions-policy": b"camera=(), microphone=(), geolocation=()"
                }
                
                # Add security headers to response
                for key, value in security_headers.items():
                    headers[key] = value
                
                message["headers"] = list(headers.items())

            await send(message)

        await self.app(scope, receive, send_wrapper)

class RateLimitingMiddleware:
    """Simple rate limiting middleware"""
    
    def __init__(self, app, requests_per_minute: int = 60):
        self.app = app
        self.requests_per_minute = requests_per_minute
        self.request_times = {}

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()
        
        # Clean old requests
        self._clean_old_requests(current_time)
        
        # Check rate limit
        if self._is_rate_limited(client_ip, current_time):
            response = JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded"}
            )
            await response(scope, receive, send)
            return

        # Add request to tracking
        if client_ip not in self.request_times:
            self.request_times[client_ip] = []
        self.request_times[client_ip].append(current_time)

        await self.app(scope, receive, send)

    def _clean_old_requests(self, current_time: float):
        """Remove requests older than 1 minute"""
        cutoff_time = current_time - 60  # 1 minute ago
        
        for ip in list(self.request_times.keys()):
            self.request_times[ip] = [
                req_time for req_time in self.request_times[ip] 
                if req_time > cutoff_time
            ]
            
            # Remove empty lists
            if not self.request_times[ip]:
                del self.request_times[ip]

    def _is_rate_limited(self, client_ip: str, current_time: float) -> bool:
        """Check if client is rate limited"""
        if client_ip not in self.request_times:
            return False
            
        # Count requests in the last minute
        cutoff_time = current_time - 60
        recent_requests = [
            req_time for req_time in self.request_times[client_ip]
            if req_time > cutoff_time
        ]
        
        return len(recent_requests) >= self.requests_per_minute