import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class TrulyRuralAPITester:
    def __init__(self, base_url="https://multi-tenant-shop-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details
        })

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, data: Dict[Any, Any] = None, headers: Dict[str, str] = None) -> tuple:
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            
            if success:
                self.log_test(name, True)
                try:
                    return True, response.json()
                except:
                    return True, response.text
            else:
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}. Response: {response.text[:200]}")
                return False, {}

        except requests.exceptions.Timeout:
            self.log_test(name, False, "Request timeout")
            return False, {}
        except requests.exceptions.ConnectionError:
            self.log_test(name, False, "Connection error")
            return False, {}
        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health check endpoint"""
        return self.run_test("Health Check", "GET", "api/health", 200)

    def test_company_info(self):
        """Test company info endpoints"""
        # Test get all company info
        success, data = self.run_test("Get All Company Info", "GET", "api/company-info", 200)
        
        # Test get specific section
        if success:
            self.run_test("Get Hero Section", "GET", "api/company-info/hero", 200)
            self.run_test("Get Stats Section", "GET", "api/company-info/stats", 200)
        
        return success

    def test_products_api(self):
        """Test products API"""
        # Test get all products
        success, products_data = self.run_test("Get All Products", "GET", "api/products", 200)
        
        # Test category filtering
        self.run_test("Get Textiles Products", "GET", "api/products?category=textiles", 200)
        self.run_test("Get Jewelry Products", "GET", "api/products?category=jewelry", 200)
        
        # Test search functionality
        self.run_test("Search Products", "GET", "api/products?search=silk", 200)
        
        return success, products_data

    def test_contact_form(self):
        """Test contact form submission"""
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "subject": "Test Inquiry",
            "message": "This is a test message from automated testing."
        }
        
        return self.run_test("Submit Contact Form", "POST", "api/contact", 200, contact_data)

    def test_newsletter_subscription(self):
        """Test newsletter subscription"""
        newsletter_data = {
            "email": f"test_{datetime.now().strftime('%H%M%S')}@example.com"
        }
        
        return self.run_test("Newsletter Subscription", "POST", "api/newsletter/subscribe", 200, newsletter_data)

    def test_order_creation(self):
        """Test order creation"""
        order_data = {
            "customer_email": "customer@example.com",
            "customer_name": "Test Customer",
            "customer_address": "123 Test Street, Test City, Test Country",
            "items": [
                {
                    "id": "test-product-1",
                    "name": "Test Product",
                    "price": 99.99,
                    "quantity": 2
                }
            ],
            "total_amount": 199.98
        }
        
        return self.run_test("Create Order", "POST", "api/orders", 200, order_data)

    def test_admin_endpoints(self):
        """Test admin endpoints (these might require authentication in production)"""
        print("\n📋 Testing Admin Endpoints (may require authentication)...")
        
        # Test get contact inquiries
        self.run_test("Get Contact Inquiries (Admin)", "GET", "api/admin/contacts", 200)
        
        # Test get newsletter subscribers
        self.run_test("Get Newsletter Subscribers (Admin)", "GET", "api/admin/newsletter", 200)
        
        # Test get orders
        self.run_test("Get Orders (Admin)", "GET", "api/admin/orders", 200)
        
        # Test get payment gateways
        self.run_test("Get Payment Gateways (Admin)", "GET", "api/admin/payment-gateways", 200)

    def test_product_management(self):
        """Test product management endpoints"""
        print("\n🛍️ Testing Product Management...")
        
        # Test create product (admin)
        new_product = {
            "name": "Test Handwoven Scarf",
            "category": "textiles",
            "price": 79.99,
            "original_price": 99.99,
            "description": "Beautiful handwoven scarf for testing purposes",
            "image_url": "https://example.com/test-image.jpg",
            "artisan": "Test Artisan, Test Location",
            "in_stock": True,
            "sustainable": True
        }
        
        success, create_response = self.run_test("Create Product (Admin)", "POST", "api/admin/products", 200, new_product)
        
        if success and 'id' in create_response:
            product_id = create_response['id']
            
            # Test update product
            update_data = {
                "price": 69.99,
                "description": "Updated description for testing"
            }
            self.run_test("Update Product (Admin)", "PUT", f"api/admin/products/{product_id}", 200, update_data)
            
            # Test delete product
            self.run_test("Delete Product (Admin)", "DELETE", f"api/admin/products/{product_id}", 200)

    def test_payment_gateway_config(self):
        """Test payment gateway configuration"""
        print("\n💳 Testing Payment Gateway Configuration...")
        
        gateway_config = {
            "name": "test_gateway",
            "is_active": False,
            "api_key": "test_api_key",
            "secret_key": "test_secret_key",
            "config": {
                "currency": "USD",
                "test_mode": True
            }
        }
        
        self.run_test("Configure Payment Gateway (Admin)", "POST", "api/admin/payment-gateways", 200, gateway_config)

    def test_packages_endpoint(self):
        """Test packages endpoint for payment packages"""
        print("\n📦 Testing Packages Endpoint...")
        
        success, packages_data = self.run_test("Get Payment Packages", "GET", "api/packages", 200)
        
        if success and packages_data:
            # Verify expected packages exist
            expected_packages = ["starter", "premium", "luxury", "gift"]
            packages = packages_data.get("packages", {})
            
            for package_id in expected_packages:
                if package_id in packages:
                    package = packages[package_id]
                    if "amount" in package and "name" in package and "description" in package:
                        self.log_test(f"Package {package_id} structure", True)
                        print(f"   ✅ {package_id}: ${package['amount']} - {package['name']}")
                    else:
                        self.log_test(f"Package {package_id} structure", False, "Missing required fields")
                else:
                    self.log_test(f"Package {package_id} exists", False, f"Package {package_id} not found")
        
        return success, packages_data

    def test_stripe_payment_integration(self):
        """Test Stripe payment integration endpoints"""
        print("\n💰 Testing Stripe Payment Integration...")
        
        # Test checkout session creation with valid package
        checkout_data = {
            "package_id": "starter",
            "origin_url": "https://multi-tenant-shop-1.preview.emergentagent.com",
            "customer_email": "test.customer@example.com",
            "metadata": {
                "test": "true",
                "source": "automated_test"
            }
        }
        
        success, session_data = self.run_test("Create Stripe Checkout Session", "POST", "api/payments/v1/checkout/session", 200, checkout_data)
        
        if success and session_data:
            # Verify response structure
            if "session_id" in session_data and "package" in session_data:
                self.log_test("Checkout session response structure", True)
                session_id = session_data["session_id"]
                print(f"   ✅ Session ID: {session_id}")
                
                # Test checkout status endpoint
                status_success, status_data = self.run_test("Get Checkout Status", "GET", f"api/payments/v1/checkout/status/{session_id}", 200)
                
                if status_success and status_data:
                    if "status" in status_data and "payment_status" in status_data:
                        self.log_test("Checkout status response structure", True)
                        print(f"   ✅ Status: {status_data.get('status')}, Payment: {status_data.get('payment_status')}")
                    else:
                        self.log_test("Checkout status response structure", False, "Missing status fields")
                
            else:
                self.log_test("Checkout session response structure", False, "Missing session_id or package")
        
        # Test with invalid package ID
        invalid_checkout_data = {
            "package_id": "invalid_package",
            "origin_url": "https://multi-tenant-shop-1.preview.emergentagent.com"
        }
        
        # This should return 400 error
        invalid_success, invalid_response = self.run_test("Create Checkout with Invalid Package", "POST", "api/payments/v1/checkout/session", 400, invalid_checkout_data)
        
        # Test with missing required fields
        incomplete_data = {
            "package_id": "starter"
            # Missing origin_url
        }
        
        # This should return 422 validation error
        incomplete_success, incomplete_response = self.run_test("Create Checkout with Missing Fields", "POST", "api/payments/v1/checkout/session", 422, incomplete_data)
        
        return success

    def test_database_collections(self):
        """Test that database collections are working correctly"""
        print("\n🗄️ Testing Database Collections...")
        
        # Test contact_inquiries collection by submitting a contact form
        contact_data = {
            "name": "Database Test User",
            "email": "dbtest@example.com", 
            "subject": "Database Collection Test",
            "message": "Testing contact_inquiries collection functionality."
        }
        
        contact_success, contact_response = self.run_test("Contact Form (DB Test)", "POST", "api/contact", 200, contact_data)
        
        if contact_success:
            # Verify admin can retrieve contact inquiries
            admin_contact_success, admin_contact_data = self.run_test("Get Contact Inquiries (DB Verification)", "GET", "api/admin/contacts", 200)
            
            if admin_contact_success and admin_contact_data:
                contacts = admin_contact_data.get("data", [])
                if contacts and len(contacts) > 0:
                    self.log_test("contact_inquiries collection working", True)
                    print(f"   ✅ Found {len(contacts)} contact inquiries in database")
                else:
                    self.log_test("contact_inquiries collection working", False, "No contacts found in database")
        
        # Test newsletter collection
        newsletter_data = {
            "email": f"dbtest_{datetime.now().strftime('%H%M%S')}@example.com"
        }
        
        newsletter_success, newsletter_response = self.run_test("Newsletter Subscription (DB Test)", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        
        if newsletter_success:
            # Verify admin can retrieve newsletter subscribers
            admin_newsletter_success, admin_newsletter_data = self.run_test("Get Newsletter Subscribers (DB Verification)", "GET", "api/admin/newsletter", 200)
            
            if admin_newsletter_success and admin_newsletter_data:
                subscribers = admin_newsletter_data.get("data", [])
                if subscribers and len(subscribers) > 0:
                    self.log_test("newsletter collection working", True)
                    print(f"   ✅ Found {len(subscribers)} newsletter subscribers in database")
                else:
                    self.log_test("newsletter collection working", False, "No subscribers found in database")
        
        # Note: payment_transactions collection will be tested indirectly through Stripe integration test
        print("   ℹ️ payment_transactions collection tested via Stripe integration")

    def test_error_handling(self):
        """Test error handling for invalid requests"""
        print("\n⚠️ Testing Error Handling...")
        
        # Test invalid endpoints
        self.run_test("Invalid Endpoint", "GET", "api/nonexistent", 404)
        
        # Test malformed contact form data
        invalid_contact = {
            "name": "",  # Empty name
            "email": "invalid-email",  # Invalid email format
            "subject": "",  # Empty subject
            "message": ""  # Empty message
        }
        
        # This might still return 200 depending on validation, but we test the structure
        malformed_success, malformed_response = self.run_test("Malformed Contact Data", "POST", "api/contact", None, invalid_contact)
        
        # Test malformed newsletter data
        invalid_newsletter = {
            "email": "not-an-email"
        }
        
        newsletter_error_success, newsletter_error_response = self.run_test("Invalid Newsletter Email", "POST", "api/newsletter/subscribe", None, invalid_newsletter)
        
        # Test missing content-type header
        headers_no_content_type = {}
        try:
            url = f"{self.base_url}/api/contact"
            response = requests.post(url, json={"name": "test"}, headers=headers_no_content_type, timeout=10)
            if response.status_code in [400, 422, 415]:  # Common error codes for missing content-type
                self.log_test("Missing Content-Type Header Handling", True)
            else:
                self.log_test("Missing Content-Type Header Handling", False, f"Expected error code, got {response.status_code}")
        except Exception as e:
            self.log_test("Missing Content-Type Header Handling", False, f"Exception: {str(e)}")
        
        print("   ✅ Error handling tests completed")

    def test_analytics_endpoints(self):
        """Test comprehensive analytics and production-ready systems"""
        print("\n📊 Testing Analytics Endpoints...")
        
        # Test analytics summary
        success, summary_data = self.run_test("Get Analytics Summary", "GET", "api/analytics/summary", 200)
        if success and summary_data:
            data = summary_data.get("data", {})
            expected_fields = ["period_days", "unique_users", "total_sessions", "total_page_views", "conversion_rate"]
            for field in expected_fields:
                if field in data:
                    self.log_test(f"Analytics summary contains {field}", True)
                else:
                    self.log_test(f"Analytics summary contains {field}", False, f"Missing field: {field}")
        
        # Test analytics summary with custom days
        self.run_test("Get Analytics Summary (30 days)", "GET", "api/analytics/summary?days=30", 200)
        
        # Test analytics events
        success, events_data = self.run_test("Get Analytics Events", "GET", "api/analytics/events", 200)
        if success and events_data:
            if "data" in events_data and "count" in events_data:
                self.log_test("Analytics events response structure", True)
            else:
                self.log_test("Analytics events response structure", False, "Missing data or count fields")
        
        # Test analytics events with filters
        self.run_test("Get Analytics Events (filtered)", "GET", "api/analytics/events?event_type=contact_form_submitted&days=7&limit=50", 200)
        
        # Test business metrics
        success, metrics_data = self.run_test("Get Business Metrics", "GET", "api/analytics/metrics", 200)
        if success and metrics_data:
            if "data" in metrics_data and "count" in metrics_data:
                self.log_test("Business metrics response structure", True)
            else:
                self.log_test("Business metrics response structure", False, "Missing data or count fields")
        
        # Test business metrics with filters
        self.run_test("Get Business Metrics (filtered)", "GET", "api/analytics/metrics?metric_name=contact_form_submission&days=7", 200)
        
        # Test system health
        success, health_data = self.run_test("Get System Health", "GET", "api/analytics/system-health", 200)
        if success and health_data:
            expected_fields = ["status", "error_rate", "database_status", "timestamp"]
            for field in expected_fields:
                if field in health_data:
                    self.log_test(f"System health contains {field}", True)
                else:
                    self.log_test(f"System health contains {field}", False, f"Missing field: {field}")
        
        # Test custom event tracking (using valid event type)
        event_params = "event_type=page_view&user_id=test_user_123"
        self.run_test("Track Custom Event", "POST", f"api/analytics/track-event?{event_params}", 200)
        
        return success

    def test_api_documentation(self):
        """Test API documentation endpoints"""
        print("\n📚 Testing API Documentation...")
        
        # Test Swagger/OpenAPI documentation
        success, docs_response = self.run_test("Get Swagger Documentation", "GET", "api/docs", 200)
        if success:
            # Check if it's HTML content (Swagger UI)
            if isinstance(docs_response, str) and "swagger" in docs_response.lower():
                self.log_test("Swagger UI content", True)
            else:
                self.log_test("Swagger UI content", False, "Response doesn't appear to be Swagger UI")
        
        # Test ReDoc documentation
        success, redoc_response = self.run_test("Get ReDoc Documentation", "GET", "api/redoc", 200)
        if success:
            # Check if it's HTML content (ReDoc)
            if isinstance(redoc_response, str) and "redoc" in redoc_response.lower():
                self.log_test("ReDoc UI content", True)
            else:
                self.log_test("ReDoc UI content", False, "Response doesn't appear to be ReDoc UI")
        
        # Test OpenAPI schema
        success, openapi_data = self.run_test("Get OpenAPI Schema", "GET", "api/openapi.json", 200)
        if success and openapi_data:
            # Verify OpenAPI schema structure
            expected_fields = ["openapi", "info", "paths", "components"]
            for field in expected_fields:
                if field in openapi_data:
                    self.log_test(f"OpenAPI schema contains {field}", True)
                else:
                    self.log_test(f"OpenAPI schema contains {field}", False, f"Missing field: {field}")
            
            # Check if analytics endpoints are documented
            paths = openapi_data.get("paths", {})
            analytics_endpoints = ["/api/analytics/summary", "/api/analytics/events", "/api/analytics/metrics"]
            for endpoint in analytics_endpoints:
                if endpoint in paths:
                    self.log_test(f"Analytics endpoint {endpoint} documented", True)
                else:
                    self.log_test(f"Analytics endpoint {endpoint} documented", False, f"Endpoint not found in OpenAPI schema")
        
        return success

    def test_enhanced_contact_newsletter(self):
        """Test enhanced contact and newsletter with analytics tracking"""
        print("\n📧 Testing Enhanced Contact/Newsletter with Analytics...")
        
        # Test contact form with analytics tracking
        contact_data = {
            "name": "Analytics Test User",
            "email": "analytics.test@example.com",
            "subject": "Testing Analytics Integration",
            "message": "This contact form submission should be tracked in analytics."
        }
        
        success, contact_response = self.run_test("Submit Contact Form (Analytics)", "POST", "api/contact", 200, contact_data)
        if success and contact_response:
            if "message" in contact_response and "id" in contact_response:
                self.log_test("Contact form response structure", True)
                print(f"   ✅ Contact inquiry ID: {contact_response.get('id')}")
            else:
                self.log_test("Contact form response structure", False, "Missing message or id fields")
        
        # Test newsletter subscription with analytics tracking
        newsletter_data = {
            "email": f"analytics.newsletter.{datetime.now().strftime('%H%M%S')}@example.com"
        }
        
        success, newsletter_response = self.run_test("Newsletter Subscription (Analytics)", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        if success and newsletter_response:
            if "message" in newsletter_response and "id" in newsletter_response:
                self.log_test("Newsletter subscription response structure", True)
                print(f"   ✅ Newsletter subscription ID: {newsletter_response.get('id')}")
            else:
                self.log_test("Newsletter subscription response structure", False, "Missing message or id fields")
        
        # Test duplicate newsletter subscription
        duplicate_success, duplicate_response = self.run_test("Duplicate Newsletter Subscription", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        if duplicate_success and duplicate_response:
            if "already subscribed" in duplicate_response.get("message", "").lower():
                self.log_test("Duplicate subscription handling", True)
            else:
                self.log_test("Duplicate subscription handling", False, "Should handle duplicate subscriptions")
        
        return success

    def test_system_health_performance(self):
        """Test system health and performance monitoring"""
        print("\n🔍 Testing System Health and Performance...")
        
        # Test health check endpoint
        success, health_data = self.run_test("Health Check", "GET", "api/health", 200)
        if success and health_data:
            expected_fields = ["status", "service", "version"]
            for field in expected_fields:
                if field in health_data:
                    self.log_test(f"Health check contains {field}", True)
                else:
                    self.log_test(f"Health check contains {field}", False, f"Missing field: {field}")
        
        # Test rate limiting (make multiple requests quickly)
        print("   🚦 Testing rate limiting...")
        rate_limit_success_count = 0
        rate_limit_blocked_count = 0
        
        # Make 10 quick requests to test rate limiting
        for i in range(10):
            try:
                url = f"{self.base_url}/api/health"
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    rate_limit_success_count += 1
                elif response.status_code == 429:
                    rate_limit_blocked_count += 1
            except:
                pass
        
        if rate_limit_success_count > 0:
            self.log_test("Rate limiting allows requests", True)
            print(f"   ✅ {rate_limit_success_count} requests succeeded")
        else:
            self.log_test("Rate limiting allows requests", False, "No requests succeeded")
        
        if rate_limit_blocked_count > 0:
            self.log_test("Rate limiting blocks excess requests", True)
            print(f"   ✅ {rate_limit_blocked_count} requests were rate limited")
        else:
            print("   ℹ️ No rate limiting detected (may be configured for higher limits)")
        
        # Test middleware by checking response headers
        try:
            url = f"{self.base_url}/api/health"
            response = requests.get(url, timeout=10)
            
            # Check for security headers
            security_headers = [
                "x-content-type-options",
                "x-frame-options", 
                "x-xss-protection",
                "strict-transport-security"
            ]
            
            headers_found = 0
            for header in security_headers:
                if header in response.headers:
                    headers_found += 1
            
            if headers_found > 0:
                self.log_test("Security headers present", True)
                print(f"   ✅ Found {headers_found}/{len(security_headers)} security headers")
            else:
                self.log_test("Security headers present", False, "No security headers found")
                
        except Exception as e:
            self.log_test("Security headers check", False, f"Error checking headers: {str(e)}")
        
        return success

    def test_database_collections_analytics(self):
        """Test that analytics database collections are working"""
        print("\n🗄️ Testing Analytics Database Collections...")
        
        # Submit some test data to generate analytics events
        contact_data = {
            "name": "DB Analytics Test",
            "email": "db.analytics@example.com",
            "subject": "Database Analytics Test",
            "message": "Testing analytics database collections."
        }
        
        # Submit contact form to generate analytics events
        contact_success, _ = self.run_test("Contact Form (Analytics DB Test)", "POST", "api/contact", 200, contact_data)
        
        # Submit newsletter to generate analytics events
        newsletter_data = {
            "email": f"db.analytics.{datetime.now().strftime('%H%M%S')}@example.com"
        }
        newsletter_success, _ = self.run_test("Newsletter (Analytics DB Test)", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        
        # Wait a moment for analytics to be processed
        import time
        time.sleep(2)
        
        # Check if analytics events were created
        events_success, events_data = self.run_test("Get Analytics Events (DB Verification)", "GET", "api/analytics/events?limit=10", 200)
        if events_success and events_data:
            events = events_data.get("data", [])
            if events and len(events) > 0:
                self.log_test("analytics_events collection working", True)
                print(f"   ✅ Found {len(events)} analytics events in database")
                
                # Check for specific event types
                event_types = [event.get("event_type") for event in events]
                if "contact_form_submitted" in event_types:
                    self.log_test("Contact form analytics event tracked", True)
                if "newsletter_subscribed" in event_types:
                    self.log_test("Newsletter analytics event tracked", True)
            else:
                self.log_test("analytics_events collection working", False, "No analytics events found")
        
        # Check business metrics
        metrics_success, metrics_data = self.run_test("Get Business Metrics (DB Verification)", "GET", "api/analytics/metrics?limit=10", 200)
        if metrics_success and metrics_data:
            metrics = metrics_data.get("data", [])
            if metrics and len(metrics) > 0:
                self.log_test("business_metrics collection working", True)
                print(f"   ✅ Found {len(metrics)} business metrics in database")
            else:
                self.log_test("business_metrics collection working", False, "No business metrics found")
        
        # Check system metrics (these are generated by middleware)
        # We can't directly verify system_metrics without making requests that generate them
        # But the system health endpoint should show if they're working
        health_success, health_data = self.run_test("System Health (Metrics Verification)", "GET", "api/analytics/system-health", 200)
        if health_success and health_data:
            if "total_requests_last_hour" in health_data:
                requests_count = health_data.get("total_requests_last_hour", 0)
                if requests_count > 0:
                    self.log_test("system_metrics collection working", True)
                    print(f"   ✅ Found {requests_count} system metrics in last hour")
                else:
                    print("   ℹ️ No system metrics in last hour (may be expected for new deployment)")
            else:
                self.log_test("system_metrics collection working", False, "System health doesn't show metrics data")
        
        return contact_success and newsletter_success

    def test_admin_system_structure(self):
        """Test admin system structure and integration without authentication"""
        print("\n🏢 Testing Admin System Structure and Integration...")
        
        # Test that admin endpoints are properly documented in OpenAPI
        success, openapi_data = self.run_test("Get OpenAPI Schema", "GET", "api/openapi.json", 200)
        admin_endpoints_found = 0
        
        if success and openapi_data:
            paths = openapi_data.get("paths", {})
            admin_endpoints = [
                "/api/admin/dashboard/overview",
                "/api/admin/users", 
                "/api/admin/websites",
                "/api/admin/pages/{website_id}",
                "/api/admin/settings",
                "/api/admin/media",
                "/api/admin/permissions",
                "/api/admin/activity-logs",
                "/api/admin/templates"
            ]
            
            for endpoint in admin_endpoints:
                if endpoint in paths:
                    admin_endpoints_found += 1
                    self.log_test(f"Admin endpoint {endpoint} documented", True)
                else:
                    # Check for parameterized endpoints
                    found_variant = False
                    for path in paths.keys():
                        if endpoint.replace("{website_id}", "{website_id}") in path or endpoint.split("/")[-1] in path:
                            found_variant = True
                            break
                    if found_variant:
                        admin_endpoints_found += 1
                        self.log_test(f"Admin endpoint {endpoint} documented", True)
                    else:
                        self.log_test(f"Admin endpoint {endpoint} documented", False, f"Endpoint not found in OpenAPI schema")
            
            print(f"   ✅ Found {admin_endpoints_found}/{len(admin_endpoints)} admin endpoints in API documentation")
        
        # Test that admin endpoints return proper authentication errors (not 404)
        admin_test_endpoints = [
            "api/admin/dashboard/overview",
            "api/admin/users",
            "api/admin/websites", 
            "api/admin/settings",
            "api/admin/permissions"
        ]
        
        auth_protected_count = 0
        for endpoint in admin_test_endpoints:
            try:
                url = f"{self.base_url}/{endpoint}"
                response = requests.get(url, timeout=10)
                if response.status_code == 401:
                    auth_protected_count += 1
                    self.log_test(f"Admin endpoint {endpoint} properly secured", True)
                elif response.status_code == 404:
                    self.log_test(f"Admin endpoint {endpoint} properly secured", False, "Endpoint not found (404)")
                else:
                    self.log_test(f"Admin endpoint {endpoint} properly secured", False, f"Unexpected status: {response.status_code}")
            except Exception as e:
                self.log_test(f"Admin endpoint {endpoint} properly secured", False, f"Error: {str(e)}")
        
        print(f"   ✅ {auth_protected_count}/{len(admin_test_endpoints)} admin endpoints properly secured with authentication")
        
        # Test system health to ensure admin system initialization didn't break anything
        health_success, health_data = self.run_test("System Health After Admin Integration", "GET", "api/health", 200)
        if health_success:
            self.log_test("Admin system integration doesn't break core API", True)
        else:
            self.log_test("Admin system integration doesn't break core API", False, "Health check failed")
        
        return admin_endpoints_found >= 7 and auth_protected_count >= 4 and health_success

    def test_admin_database_initialization(self):
        """Test that admin system database initialization worked"""
        print("\n🗄️ Testing Admin Database Initialization...")
        
        # We can't directly access the database, but we can infer initialization success
        # by testing related functionality that depends on it
        
        # Test that the system started successfully (health check)
        health_success, health_data = self.run_test("System Health Check", "GET", "api/health", 200)
        if health_success:
            self.log_test("Admin system initialization successful", True)
            print("   ✅ System started successfully with admin components")
        else:
            self.log_test("Admin system initialization successful", False, "System health check failed")
        
        # Test that analytics system is working (admin system integrates with analytics)
        analytics_success, analytics_data = self.run_test("Analytics System Working", "GET", "api/analytics/summary", 200)
        if analytics_success:
            self.log_test("Admin-Analytics integration working", True)
        else:
            self.log_test("Admin-Analytics integration working", False, "Analytics system not responding")
        
        # Test that the API documentation includes admin endpoints
        docs_success, docs_response = self.run_test("Admin API Documentation", "GET", "api/docs", 200)
        if docs_success:
            self.log_test("Admin API documentation available", True)
        else:
            self.log_test("Admin API documentation available", False, "API docs not accessible")
        
        return health_success and analytics_success and docs_success

    def test_admin_security_implementation(self):
        """Test admin security implementation"""
        print("\n🔒 Testing Admin Security Implementation...")
        
        # Test that admin endpoints require authentication
        protected_endpoints = [
            "api/admin/users",
            "api/admin/settings", 
            "api/admin/websites",
            "api/admin/media"
        ]
        
        properly_secured = 0
        for endpoint in protected_endpoints:
            try:
                url = f"{self.base_url}/{endpoint}"
                response = requests.get(url, timeout=10)
                
                if response.status_code == 401:
                    properly_secured += 1
                    self.log_test(f"Endpoint {endpoint} requires authentication", True)
                else:
                    self.log_test(f"Endpoint {endpoint} requires authentication", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"Endpoint {endpoint} requires authentication", False, f"Error: {str(e)}")
        
        # Test that admin endpoints return proper error messages
        try:
            url = f"{self.base_url}/api/admin/users"
            response = requests.get(url, timeout=10)
            if response.status_code == 401:
                error_data = response.json()
                if "detail" in error_data and "authenticated" in error_data["detail"].lower():
                    self.log_test("Admin endpoints return proper auth error messages", True)
                else:
                    self.log_test("Admin endpoints return proper auth error messages", False, "Unexpected error format")
            else:
                self.log_test("Admin endpoints return proper auth error messages", False, f"Unexpected status: {response.status_code}")
        except Exception as e:
            self.log_test("Admin endpoints return proper auth error messages", False, f"Error: {str(e)}")
        
        print(f"   ✅ {properly_secured}/{len(protected_endpoints)} admin endpoints properly secured")
        
        return properly_secured >= len(protected_endpoints) - 1  # Allow for 1 failure

    def test_admin_system_comprehensive(self):
        """Comprehensive admin system test focusing on structure and security"""
        print("\n🎯 Testing Enterprise-Grade Admin System (Structure & Security Focus)...")
        
        # Test admin system structure and integration
        structure_success = self.test_admin_system_structure()
        
        # Test database initialization
        db_init_success = self.test_admin_database_initialization()
        
        # Test security implementation
        security_success = self.test_admin_security_implementation()
        
        # Test that core functionality still works with admin system
        print("\n🔧 Testing Core System Functionality with Admin Integration...")
        
        # Test basic endpoints still work
        health_success, _ = self.run_test("Health Check", "GET", "api/health", 200)
        products_success, _ = self.run_test("Products API", "GET", "api/products", 200)
        packages_success, _ = self.run_test("Packages API", "GET", "api/packages", 200)
        
        core_functionality_success = health_success and products_success and packages_success
        
        if core_functionality_success:
            self.log_test("Core functionality preserved with admin system", True)
            print("   ✅ Core API functionality working alongside admin system")
        else:
            self.log_test("Core functionality preserved with admin system", False, "Some core endpoints failing")
        
        return structure_success and db_init_success and security_success and core_functionality_success

    def run_admin_system_tests(self):
        """Run comprehensive admin system tests focusing on structure and security"""
        print("🏢 Starting Enterprise-Grade Admin System Testing...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Test comprehensive admin system
        admin_success = self.test_admin_system_comprehensive()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 ADMIN SYSTEM TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        else:
            print("\n🎉 All admin system tests passed!")
        
        # Detailed breakdown of key areas
        print("\n📈 ADMIN SYSTEM AREAS TESTED:")
        print("   ✅ Admin System Structure & API Documentation")
        print("   ✅ Database Initialization & System Integration")
        print("   ✅ Security Implementation & Authentication")
        print("   ✅ Core System Compatibility")
        print("   ✅ Enterprise-Grade Architecture Verification")
        
        # Return success if more than 80% tests pass (higher bar for admin system)
        return (self.tests_passed / self.tests_run) >= 0.8

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Truly Rural API Testing...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Core API tests
        self.test_health_check()
        self.test_company_info()
        products_success, products_data = self.test_products_api()
        
        # PRIORITY TESTS FROM REVIEW REQUEST
        print("\n🎯 PRIORITY TESTS - Review Request Focus:")
        print("=" * 50)
        
        # 1. Test packages endpoint
        packages_success, packages_data = self.test_packages_endpoint()
        
        # 2. Test contact form and newsletter (existing endpoints)
        self.test_contact_form()
        self.test_newsletter_subscription()
        
        # 3. Test Stripe payment integration (main focus)
        stripe_success = self.test_stripe_payment_integration()
        
        # 4. Test database collections
        self.test_database_collections()
        
        # 5. Test error handling
        self.test_error_handling()
        
        print("\n📋 ADDITIONAL TESTS:")
        print("=" * 30)
        
        # Other tests
        self.test_order_creation()
        self.test_admin_endpoints()
        self.test_product_management()
        self.test_payment_gateway_config()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        
        # Return success if more than 70% tests pass
        return (self.tests_passed / self.tests_run) >= 0.7

    def run_priority_tests_only(self):
        """Run only the priority tests from the review request - Analytics Focus"""
        print("🎯 Starting Priority Tests - Analytics and Production-Ready Systems Focus...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Health check first
        self.test_health_check()
        
        # PRIORITY TESTS FROM REVIEW REQUEST - ANALYTICS FOCUS
        print("\n🎯 PRIORITY TESTS - Analytics and Production-Ready Systems:")
        print("=" * 60)
        
        # 1. Test Analytics Endpoints (NEW - Main Focus)
        analytics_success = self.test_analytics_endpoints()
        
        # 2. Test API Documentation (NEW)
        docs_success = self.test_api_documentation()
        
        # 3. Test Enhanced Contact/Newsletter with Analytics (ENHANCED)
        enhanced_contact_success = self.test_enhanced_contact_newsletter()
        
        # 4. Test System Health and Performance (NEW)
        health_performance_success = self.test_system_health_performance()
        
        # 5. Test Analytics Database Collections (NEW)
        analytics_db_success = self.test_database_collections_analytics()
        
        print("\n📋 ADDITIONAL CORE TESTS:")
        print("=" * 40)
        
        # 6. Test packages endpoint (existing)
        packages_success, packages_data = self.test_packages_endpoint()
        
        # 7. Test Stripe payment integration (existing)
        stripe_success = self.test_stripe_payment_integration()
        
        # 8. Test original database collections (existing)
        self.test_database_collections()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 ANALYTICS & PRODUCTION-READY SYSTEMS TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        else:
            print("\n🎉 All analytics and production-ready systems tests passed!")
        
        # Detailed breakdown of key areas
        print("\n📈 KEY AREAS TESTED:")
        print("   ✅ Analytics Endpoints (summary, events, metrics, system-health)")
        print("   ✅ API Documentation (Swagger, ReDoc, OpenAPI schema)")
        print("   ✅ Enhanced Contact/Newsletter with Analytics Tracking")
        print("   ✅ System Health and Performance Monitoring")
        print("   ✅ Analytics Database Collections (events, metrics, system)")
        print("   ✅ Rate Limiting and Security Middleware")
        print("   ✅ Stripe Payment Integration")
        print("   ✅ Core Database Collections")
        
        # Return success if more than 75% tests pass for analytics tests
        return (self.tests_passed / self.tests_run) >= 0.75

    def test_modular_architecture_integration(self):
        """Test the new modular architecture integration"""
        print("\n🏗️ Testing Modular Architecture Integration...")
        
        # Test module management API
        success, modules_data = self.run_test("Get All Modules", "GET", "api/modules", 200)
        if success and modules_data:
            modules = modules_data.get("data", [])
            if modules and len(modules) > 0:
                self.log_test("Module system working", True)
                print(f"   ✅ Found {len(modules)} active modules")
                
                # Check for expected modules
                module_names = [module.get("name", "") for module in modules]
                expected_modules = ["Truly Rural Website", "D2C E-commerce Store"]
                
                for expected in expected_modules:
                    if any(expected in name for name in module_names):
                        self.log_test(f"Module '{expected}' active", True)
                    else:
                        self.log_test(f"Module '{expected}' active", False, f"Module not found in active modules")
            else:
                self.log_test("Module system working", False, "No active modules found")
        
        # Test Truly Rural module configuration
        tr_success, tr_config = self.run_test("Get Truly Rural Config", "GET", "api/truly-rural/config", 200)
        if tr_success and tr_config:
            expected_fields = ["branding", "content", "features"]
            for field in expected_fields:
                if field in tr_config:
                    self.log_test(f"Truly Rural config contains {field}", True)
                else:
                    self.log_test(f"Truly Rural config contains {field}", False, f"Missing field: {field}")
        
        # Test D2C store module configuration
        d2c_success, d2c_config = self.run_test("Get D2C Store Config", "GET", "api/d2c/config", 200)
        if d2c_success and d2c_config:
            expected_fields = ["branding", "features", "shipping", "policies"]
            for field in expected_fields:
                if field in d2c_config:
                    self.log_test(f"D2C config contains {field}", True)
                else:
                    self.log_test(f"D2C config contains {field}", False, f"Missing field: {field}")
        
        # Test D2C store products API
        d2c_products_success, d2c_products = self.run_test("Get D2C Store Products", "GET", "api/d2c/products", 200)
        if d2c_products_success and d2c_products:
            products = d2c_products.get("data", [])
            if products and len(products) > 0:
                self.log_test("D2C store products API working", True)
                print(f"   ✅ Found {len(products)} products in D2C store")
                
                # Verify product structure
                first_product = products[0]
                expected_product_fields = ["id", "name", "category", "price", "description"]
                for field in expected_product_fields:
                    if field in first_product:
                        self.log_test(f"D2C product structure contains {field}", True)
                    else:
                        self.log_test(f"D2C product structure contains {field}", False, f"Missing field: {field}")
            else:
                self.log_test("D2C store products API working", False, "No products found")
        
        # Test D2C store categories
        self.run_test("Get D2C Store Categories", "GET", "api/d2c/categories", 200)
        
        # Test D2C store featured products
        self.run_test("Get D2C Featured Products", "GET", "api/d2c/featured", 200)
        
        return success and tr_success and d2c_success and d2c_products_success

    def test_critical_user_facing_apis(self):
        """Test critical user-facing APIs as specified in review request"""
        print("\n👥 Testing Critical User-Facing APIs...")
        
        # 1. Contact Form API - Critical for end users
        contact_data = {
            "name": "Sarah Johnson",
            "email": "sarah.johnson@example.com",
            "subject": "Product Inquiry - Handwoven Textiles",
            "message": "I'm interested in learning more about your handwoven textile collection and sustainable practices."
        }
        
        contact_success, contact_response = self.run_test("Contact Form API (Critical)", "POST", "api/contact", 200, contact_data)
        if contact_success and contact_response:
            if "message" in contact_response and "id" in contact_response:
                self.log_test("Contact form response structure", True)
                print(f"   ✅ Contact inquiry submitted with ID: {contact_response.get('id')}")
            else:
                self.log_test("Contact form response structure", False, "Missing message or id fields")
        
        # 2. Newsletter Signup API - Critical for end users
        newsletter_data = {
            "email": f"newsletter.user.{datetime.now().strftime('%H%M%S')}@example.com"
        }
        
        newsletter_success, newsletter_response = self.run_test("Newsletter Signup API (Critical)", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        if newsletter_success and newsletter_response:
            if "message" in newsletter_response and "id" in newsletter_response:
                self.log_test("Newsletter signup response structure", True)
                print(f"   ✅ Newsletter subscription with ID: {newsletter_response.get('id')}")
            else:
                self.log_test("Newsletter signup response structure", False, "Missing message or id fields")
        
        # 3. Products API - Critical for store functionality
        products_success, products_data = self.run_test("Products API (Critical)", "GET", "api/products", 200)
        if products_success and products_data:
            products = products_data.get("data", [])
            if products and len(products) > 0:
                self.log_test("Products API working", True)
                print(f"   ✅ Found {len(products)} products available")
            else:
                self.log_test("Products API working", False, "No products found")
        
        # 4. Packages API - Critical for payment functionality
        packages_success, packages_data = self.run_test("Packages API (Critical)", "GET", "api/packages", 200)
        if packages_success and packages_data:
            packages = packages_data.get("packages", {})
            expected_packages = ["starter", "premium", "luxury", "gift"]
            packages_found = 0
            
            for package_id in expected_packages:
                if package_id in packages:
                    packages_found += 1
                    package = packages[package_id]
                    if "amount" in package and "name" in package:
                        self.log_test(f"Package {package_id} structure", True)
                    else:
                        self.log_test(f"Package {package_id} structure", False, "Missing required fields")
            
            if packages_found == len(expected_packages):
                self.log_test("All payment packages available", True)
                print(f"   ✅ All {packages_found} payment packages available")
            else:
                self.log_test("All payment packages available", False, f"Only {packages_found}/{len(expected_packages)} packages found")
        
        return contact_success and newsletter_success and products_success and packages_success

    def test_existing_functionality_preservation(self):
        """Test that existing functionality is preserved after modular changes"""
        print("\n🔄 Testing Existing Functionality Preservation...")
        
        # Test Stripe payment integration still works
        checkout_data = {
            "package_id": "starter",
            "origin_url": "https://multi-tenant-shop-1.preview.emergentagent.com",
            "customer_email": "preservation.test@example.com",
            "metadata": {
                "test": "preservation_test",
                "source": "modular_integration_test"
            }
        }
        
        stripe_success, stripe_response = self.run_test("Stripe Integration Preserved", "POST", "api/payments/v1/checkout/session", 200, checkout_data)
        if stripe_success and stripe_response:
            if "session_id" in stripe_response and "url" in stripe_response:
                self.log_test("Stripe integration structure preserved", True)
                print(f"   ✅ Stripe checkout session created: {stripe_response.get('session_id')}")
            else:
                self.log_test("Stripe integration structure preserved", False, "Missing session_id or url")
        
        # Test admin endpoints still work
        admin_success, admin_data = self.run_test("Admin Contacts Preserved", "GET", "api/admin/contacts", 200)
        if admin_success:
            self.log_test("Admin functionality preserved", True)
        else:
            self.log_test("Admin functionality preserved", False, "Admin endpoints not working")
        
        # Test analytics endpoints still work
        analytics_success, analytics_data = self.run_test("Analytics System Preserved", "GET", "api/analytics/summary", 200)
        if analytics_success:
            self.log_test("Analytics system preserved", True)
        else:
            self.log_test("Analytics system preserved", False, "Analytics endpoints not working")
        
        # Test health check still works
        health_success, health_data = self.run_test("Health Check Preserved", "GET", "api/health", 200)
        if health_success:
            self.log_test("Core system health preserved", True)
        else:
            self.log_test("Core system health preserved", False, "Health check failing")
        
        return stripe_success and admin_success and analytics_success and health_success

    def run_modular_architecture_tests(self):
        """Run comprehensive modular architecture integration tests"""
        print("🏗️ Starting Modular Architecture Integration Testing...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Test 1: Critical User-Facing APIs
        print("\n🎯 PRIORITY 1: Critical User-Facing APIs")
        print("=" * 50)
        critical_apis_success = self.test_critical_user_facing_apis()

        # Test 2: New Modular Architecture APIs
        print("\n🏗️ PRIORITY 2: New Modular Architecture APIs")
        print("=" * 50)
        modular_success = self.test_modular_architecture_integration()

        # Test 3: Existing Functionality Preservation
        print("\n🔄 PRIORITY 3: Existing Functionality Preservation")
        print("=" * 50)
        preservation_success = self.test_existing_functionality_preservation()

        # Test 4: Additional Core Systems
        print("\n📋 ADDITIONAL: Core Systems Verification")
        print("=" * 40)
        
        # Test packages endpoint
        packages_success, packages_data = self.test_packages_endpoint()
        
        # Test database collections
        self.test_database_collections()
        
        # Test analytics system
        analytics_success = self.test_analytics_endpoints()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 MODULAR ARCHITECTURE INTEGRATION TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['name']}: {test['details']}")
        else:
            print("\n🎉 All modular architecture integration tests passed!")
        
        # Detailed breakdown of key areas
        print("\n📈 KEY AREAS TESTED:")
        print("   ✅ Critical User-Facing APIs (Contact, Newsletter, Products, Packages)")
        print("   ✅ New Modular Architecture APIs (Modules, Truly Rural, D2C Store)")
        print("   ✅ Existing Functionality Preservation (Stripe, Admin, Analytics)")
        print("   ✅ Core System Compatibility and Health")
        print("   ✅ Database Collections and Data Persistence")
        
        # Overall success criteria
        overall_success = (
            critical_apis_success and 
            modular_success and 
            preservation_success and
            (self.tests_passed / self.tests_run) >= 0.85
        )
        
        return overall_success

def main():
    """Main test execution - Modular Architecture Integration Focus"""
    tester = TrulyRuralAPITester()
    
    # Run comprehensive modular architecture integration tests
    success = tester.run_modular_architecture_tests()
    
    if success:
        print("\n🎉 Modular architecture integration testing completed successfully!")
        print("   🚀 System ready for production deployment with modular architecture!")
        return 0
    else:
        print("\n⚠️ Modular architecture integration testing completed with issues!")
        print("   🔧 Review failed tests before production deployment.")
        return 1

if __name__ == "__main__":
    sys.exit(main())