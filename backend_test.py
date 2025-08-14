import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class TrulyRuralAPITester:
    def __init__(self, base_url="https://ethical-fashion-hub.preview.emergentagent.com"):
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
            "origin_url": "https://ethical-fashion-hub.preview.emergentagent.com",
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
            "origin_url": "https://ethical-fashion-hub.preview.emergentagent.com"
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

    def test_advanced_features(self):
        """Test advanced D2C features claimed by main agent"""
        print("\n🚀 Testing Advanced D2C Features...")
        
        # Test Reviews System
        review_data = {
            "product_id": "test-product-1",
            "rating": 5,
            "title": "Amazing product!",
            "content": "This is a fantastic handcrafted item with excellent quality.",
            "images": []
        }
        self.run_test("Create Product Review", "POST", "api/reviews", 200, review_data)
        self.run_test("Get Product Reviews", "GET", "api/products/test-product-1/reviews", 200)
        
        # Test Shipping Integration
        shipping_request = {
            "items": [
                {
                    "name": "Test Product",
                    "quantity": 1,
                    "weight": 2.0,
                    "price": 99.99,
                    "sku": "TEST-001"
                }
            ],
            "destination_address": {
                "name": "Test Customer",
                "street": "123 Test St",
                "city": "Test City",
                "state": "NY",
                "zip": "10001",
                "country": "US"
            }
        }
        self.run_test("Calculate Shipping Rates", "POST", "api/shipping/calculate", 200, shipping_request)
        
        # Test Analytics
        self.run_test("Get Analytics Overview", "GET", "api/admin/analytics/overview", 200)
        self.run_test("Get Product Analytics", "GET", "api/admin/analytics/products", 200)
        
        # Test Support System
        support_ticket = {
            "email": "customer@example.com",
            "name": "Test Customer",
            "subject": "Need help with order",
            "message": "I have a question about my recent order.",
            "category": "order",
            "priority": "medium"
        }
        self.run_test("Create Support Ticket", "POST", "api/support/tickets", 200, support_ticket)
        self.run_test("Get Support Tickets (Admin)", "GET", "api/admin/support/tickets", 200)
        
        # Test Coupon System
        coupon_data = {
            "code": "TEST10",
            "name": "Test Discount",
            "discount_type": "percentage",
            "discount_value": 10,
            "minimum_amount": 50,
            "valid_from": "2024-01-01T00:00:00Z",
            "valid_until": "2024-12-31T23:59:59Z"
        }
        self.run_test("Create Coupon (Admin)", "POST", "api/admin/coupons", 200, coupon_data)
        
        validate_coupon = {
            "code": "TEST10",
            "order_total": 100
        }
        self.run_test("Validate Coupon", "POST", "api/coupons/validate", 200, validate_coupon)
        
        # Test Inventory Management
        self.run_test("Get Inventory Alerts", "GET", "api/admin/inventory/alerts", 200)
        
        # Test Return System
        return_request = {
            "order_id": "test-order-1",
            "user_id": "test-user-1",
            "items": [{"product_id": "test-product-1", "quantity": 1}],
            "reason": "Product damaged",
            "refund_amount": 99.99
        }
        self.run_test("Create Return Request", "POST", "api/returns", 200, return_request)
        
        # Test Email Automation
        email_data = {
            "email": "test@example.com",
            "name": "Test User"
        }
        self.run_test("Send Welcome Email", "POST", "api/admin/email/send-welcome", 200, email_data)
        
        # Test Order Tracking
        self.run_test("Get Order Tracking", "GET", "api/orders/test-order-1/tracking", 200)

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
        """Run only the priority tests from the review request"""
        print("🎯 Starting Priority Tests - Stripe Payment Integration Focus...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Health check first
        self.test_health_check()
        
        # PRIORITY TESTS FROM REVIEW REQUEST
        print("\n🎯 PRIORITY TESTS - Review Request Focus:")
        print("=" * 50)
        
        # 1. Test packages endpoint
        packages_success, packages_data = self.test_packages_endpoint()
        
        # 2. Test contact form and newsletter (existing endpoints)
        contact_success, contact_data = self.test_contact_form()
        newsletter_success, newsletter_data = self.test_newsletter_subscription()
        
        # 3. Test Stripe payment integration (main focus)
        stripe_success = self.test_stripe_payment_integration()
        
        # 4. Test database collections
        self.test_database_collections()
        
        # 5. Test error handling
        self.test_error_handling()

        # Print summary
        print("\n" + "=" * 60)
        print("📊 PRIORITY TEST SUMMARY")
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
            print("\n🎉 All priority tests passed!")
        
        # Return success if more than 80% tests pass for priority tests
        return (self.tests_passed / self.tests_run) >= 0.8

def main():
    """Main test execution"""
    tester = TrulyRuralAPITester()
    
    # Run priority tests focused on the review request
    success = tester.run_priority_tests_only()
    
    if success:
        print("\n🎉 Priority backend API testing completed successfully!")
        return 0
    else:
        print("\n⚠️ Priority backend API testing completed with issues!")
        return 1

if __name__ == "__main__":
    sys.exit(main())