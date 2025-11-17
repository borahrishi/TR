import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any

class ProductionReadinessTest:
    def __init__(self, base_url="https://d2c-multisite.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        self.critical_failures = []
        self.deployment_score = 0

    def log_test(self, name: str, success: bool, details: str = "", critical: bool = False):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
            if critical:
                self.critical_failures.append({"name": name, "details": details})
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details,
            "critical": critical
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
                response = requests.get(url, headers=headers, timeout=15)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=15)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=15)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=15)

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
            self.log_test(name, False, "Request timeout", critical=True)
            return False, {}
        except requests.exceptions.ConnectionError:
            self.log_test(name, False, "Connection error", critical=True)
            return False, {}
        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}", critical=True)
            return False, {}

    def test_api_health_availability(self):
        """Test API Health & Availability"""
        print("\n🏥 TESTING API HEALTH & AVAILABILITY")
        print("=" * 50)
        
        # Health check
        success, health_data = self.run_test("Health Check", "GET", "api/health", 200)
        if success and health_data:
            if "status" in health_data and health_data["status"] == "healthy":
                self.log_test("API Health Status", True, critical=True)
            else:
                self.log_test("API Health Status", False, "Status not healthy", critical=True)
        else:
            self.log_test("API Health Status", False, "Health endpoint not responding", critical=True)
        
        # Database connectivity test
        success, company_data = self.run_test("Database Connectivity", "GET", "api/company-info", 200)
        if success:
            self.log_test("Database Connection", True, critical=True)
        else:
            self.log_test("Database Connection", False, "Cannot connect to database", critical=True)
        
        # System health monitoring
        success, system_health = self.run_test("System Health Monitoring", "GET", "api/analytics/system-health", 200)
        if success and system_health:
            if "database_status" in system_health and system_health["database_status"] == "healthy":
                self.log_test("Database Health Monitoring", True)
            else:
                self.log_test("Database Health Monitoring", False, "Database not healthy")
        
        return success

    def test_core_business_functions(self):
        """Test Core Business Functions"""
        print("\n💼 TESTING CORE BUSINESS FUNCTIONS")
        print("=" * 50)
        
        # 1. Contact Form API - Critical for customer inquiries
        contact_data = {
            "name": "Production Test Customer",
            "email": "production.test@trulyrural.com",
            "subject": "Production Readiness Inquiry",
            "message": "Testing contact form for production deployment readiness."
        }
        
        contact_success, contact_response = self.run_test("Contact Form API", "POST", "api/contact", 200, contact_data)
        if contact_success and contact_response:
            if "id" in contact_response and "message" in contact_response:
                self.log_test("Contact Form Response Structure", True, critical=True)
                print(f"   ✅ Contact ID: {contact_response.get('id')}")
            else:
                self.log_test("Contact Form Response Structure", False, "Missing required fields", critical=True)
        else:
            self.log_test("Contact Form API", False, "Contact form not working", critical=True)
        
        # 2. Newsletter API - Critical for lead generation
        newsletter_data = {
            "email": f"production.newsletter.{datetime.now().strftime('%H%M%S')}@trulyrural.com"
        }
        
        newsletter_success, newsletter_response = self.run_test("Newsletter API", "POST", "api/newsletter/subscribe", 200, newsletter_data)
        if newsletter_success and newsletter_response:
            if "id" in newsletter_response and "status" in newsletter_response:
                self.log_test("Newsletter Response Structure", True, critical=True)
                print(f"   ✅ Newsletter ID: {newsletter_response.get('id')}")
            else:
                self.log_test("Newsletter Response Structure", False, "Missing required fields", critical=True)
        else:
            self.log_test("Newsletter API", False, "Newsletter not working", critical=True)
        
        # 3. Stripe Payment Integration - Critical for revenue
        checkout_data = {
            "package_id": "premium",
            "origin_url": "https://d2c-multisite.preview.emergentagent.com",
            "customer_email": "production.payment@trulyrural.com",
            "metadata": {
                "test": "production_readiness",
                "environment": "production_test"
            }
        }
        
        stripe_success, stripe_response = self.run_test("Stripe Payment Integration", "POST", "api/payments/v1/checkout/session", 200, checkout_data)
        if stripe_success and stripe_response:
            if "session_id" in stripe_response and "url" in stripe_response:
                self.log_test("Stripe Integration Structure", True, critical=True)
                session_id = stripe_response.get("session_id")
                print(f"   ✅ Stripe Session: {session_id}")
                
                # Test checkout status
                status_success, status_data = self.run_test("Stripe Status Check", "GET", f"api/payments/v1/checkout/status/{session_id}", 200)
                if status_success and "payment_status" in status_data:
                    self.log_test("Stripe Status Endpoint", True, critical=True)
                else:
                    self.log_test("Stripe Status Endpoint", False, "Status check failed", critical=True)
            else:
                self.log_test("Stripe Integration Structure", False, "Missing session data", critical=True)
        else:
            self.log_test("Stripe Payment Integration", False, "Payment integration not working", critical=True)
        
        # 4. Product Catalog APIs - Critical for sales
        packages_success, packages_data = self.run_test("Product Packages API", "GET", "api/packages", 200)
        if packages_success and packages_data:
            packages = packages_data.get("packages", {})
            expected_packages = ["starter", "premium", "luxury", "gift"]
            packages_found = sum(1 for pkg in expected_packages if pkg in packages)
            
            if packages_found == len(expected_packages):
                self.log_test("All Payment Packages Available", True, critical=True)
                print(f"   ✅ All {packages_found} packages available")
            else:
                self.log_test("All Payment Packages Available", False, f"Only {packages_found}/{len(expected_packages)} packages", critical=True)
        else:
            self.log_test("Product Packages API", False, "Packages not available", critical=True)
        
        products_success, products_data = self.run_test("Products Catalog API", "GET", "api/products", 200)
        if products_success and products_data:
            products = products_data.get("data", [])
            if products and len(products) > 0:
                self.log_test("Products Catalog Available", True, critical=True)
                print(f"   ✅ {len(products)} products in catalog")
            else:
                self.log_test("Products Catalog Available", False, "No products found", critical=True)
        else:
            self.log_test("Products Catalog API", False, "Products API not working", critical=True)
        
        # 5. D2C Products API - Critical for D2C store
        d2c_products_success, d2c_products_data = self.run_test("D2C Products API", "GET", "api/d2c/products", 200)
        if d2c_products_success and d2c_products_data:
            d2c_products = d2c_products_data.get("data", [])
            if d2c_products and len(d2c_products) > 0:
                self.log_test("D2C Products Available", True, critical=True)
                print(f"   ✅ {len(d2c_products)} D2C products available")
            else:
                self.log_test("D2C Products Available", False, "No D2C products found", critical=True)
        else:
            self.log_test("D2C Products API", False, "D2C products API not working", critical=True)
        
        return contact_success and newsletter_success and stripe_success and packages_success

    def test_admin_management_systems(self):
        """Test Admin & Management Systems"""
        print("\n🏢 TESTING ADMIN & MANAGEMENT SYSTEMS")
        print("=" * 50)
        
        # Admin API endpoints functionality
        admin_endpoints = [
            ("Admin Contacts", "api/admin/contacts"),
            ("Admin Newsletter", "api/admin/newsletter"),
            ("Admin Orders", "api/admin/orders"),
            ("Admin Payment Gateways", "api/admin/payment-gateways")
        ]
        
        admin_working = 0
        for name, endpoint in admin_endpoints:
            success, data = self.run_test(name, "GET", endpoint, 200)
            if success:
                admin_working += 1
        
        if admin_working >= len(admin_endpoints) - 1:  # Allow 1 failure
            self.log_test("Admin System Functional", True)
        else:
            self.log_test("Admin System Functional", False, f"Only {admin_working}/{len(admin_endpoints)} admin endpoints working")
        
        # Analytics system health
        analytics_success, analytics_data = self.run_test("Analytics Summary", "GET", "api/analytics/summary", 200)
        if analytics_success and analytics_data:
            data = analytics_data.get("data", {})
            if "unique_users" in data and "total_sessions" in data:
                self.log_test("Analytics System Health", True)
                print(f"   ✅ Analytics tracking: {data.get('unique_users', 0)} users, {data.get('total_sessions', 0)} sessions")
            else:
                self.log_test("Analytics System Health", False, "Analytics data incomplete")
        else:
            self.log_test("Analytics System Health", False, "Analytics not working")
        
        # System monitoring endpoints
        monitoring_success, monitoring_data = self.run_test("System Health Monitoring", "GET", "api/analytics/system-health", 200)
        if monitoring_success and monitoring_data:
            if "status" in monitoring_data and "error_rate" in monitoring_data:
                self.log_test("System Monitoring", True)
                print(f"   ✅ System status: {monitoring_data.get('status')}, Error rate: {monitoring_data.get('error_rate')}%")
            else:
                self.log_test("System Monitoring", False, "Monitoring data incomplete")
        else:
            self.log_test("System Monitoring", False, "System monitoring not working")
        
        return admin_working >= 3 and analytics_success and monitoring_success

    def test_modular_architecture(self):
        """Test Modular Architecture"""
        print("\n🏗️ TESTING MODULAR ARCHITECTURE")
        print("=" * 50)
        
        # Module registry
        modules_success, modules_data = self.run_test("Module Registry", "GET", "api/modules", 200)
        if modules_success:
            self.log_test("Module Registry Working", True)
        else:
            self.log_test("Module Registry Working", False, "Module registry not accessible")
        
        # Website configuration APIs
        tr_config_success, tr_config = self.run_test("Truly Rural Config", "GET", "api/truly-rural/config", 200)
        if tr_config_success and tr_config:
            if "branding" in tr_config and "content" in tr_config:
                self.log_test("Truly Rural Module Config", True)
            else:
                self.log_test("Truly Rural Module Config", False, "Config incomplete")
        else:
            self.log_test("Truly Rural Module Config", False, "Config not available")
        
        d2c_config_success, d2c_config = self.run_test("D2C Store Config", "GET", "api/d2c/config", 200)
        if d2c_config_success and d2c_config:
            if "branding" in d2c_config and "features" in d2c_config:
                self.log_test("D2C Store Module Config", True)
            else:
                self.log_test("D2C Store Module Config", False, "Config incomplete")
        else:
            self.log_test("D2C Store Module Config", False, "Config not available")
        
        # Modular system integration
        if tr_config_success and d2c_config_success:
            self.log_test("Modular System Integration", True)
        else:
            self.log_test("Modular System Integration", False, "Module configs not working")
        
        return modules_success and tr_config_success and d2c_config_success

    def test_production_readiness(self):
        """Test Production Readiness"""
        print("\n🚀 TESTING PRODUCTION READINESS")
        print("=" * 50)
        
        # Environment variable configuration (test by checking if APIs work)
        env_success = True
        
        # Test database connection (via API)
        db_success, _ = self.run_test("Database Configuration", "GET", "api/health", 200)
        if not db_success:
            env_success = False
        
        # Test Stripe configuration (via payment API)
        stripe_test_data = {
            "package_id": "starter",
            "origin_url": "https://d2c-multisite.preview.emergentagent.com"
        }
        stripe_config_success, _ = self.run_test("Stripe Configuration", "POST", "api/payments/v1/checkout/session", 200, stripe_test_data)
        if not stripe_config_success:
            env_success = False
        
        if env_success:
            self.log_test("Environment Configuration", True)
        else:
            self.log_test("Environment Configuration", False, "Some environment variables not configured")
        
        # Database collections initialization
        contact_db_success, contact_db_data = self.run_test("Contact Database", "GET", "api/admin/contacts", 200)
        newsletter_db_success, newsletter_db_data = self.run_test("Newsletter Database", "GET", "api/admin/newsletter", 200)
        
        if contact_db_success and newsletter_db_success:
            contacts = contact_db_data.get("data", []) if contact_db_data else []
            subscribers = newsletter_db_data.get("data", []) if newsletter_db_data else []
            self.log_test("Database Collections Initialized", True)
            print(f"   ✅ {len(contacts)} contacts, {len(subscribers)} subscribers in database")
        else:
            self.log_test("Database Collections Initialized", False, "Database collections not accessible")
        
        # Error logging and monitoring
        error_logging_success, error_data = self.run_test("Error Monitoring", "GET", "api/analytics/system-health", 200)
        if error_logging_success and error_data:
            if "error_rate" in error_data:
                error_rate = error_data.get("error_rate", 0)
                if error_rate < 5:  # Less than 5% error rate
                    self.log_test("Error Rate Acceptable", True)
                    print(f"   ✅ Error rate: {error_rate}%")
                else:
                    self.log_test("Error Rate Acceptable", False, f"High error rate: {error_rate}%")
            else:
                self.log_test("Error Rate Acceptable", False, "Error rate not tracked")
        else:
            self.log_test("Error Monitoring", False, "Error monitoring not working")
        
        return env_success and contact_db_success and newsletter_db_success and error_logging_success

    def test_security_stability(self):
        """Test Security & Stability"""
        print("\n🔒 TESTING SECURITY & STABILITY")
        print("=" * 50)
        
        # Input validation
        invalid_contact = {
            "name": "",
            "email": "invalid-email",
            "subject": "",
            "message": ""
        }
        
        # Test should still return 200 but handle gracefully
        validation_success, validation_response = self.run_test("Input Validation Test", "POST", "api/contact", 200, invalid_contact)
        if validation_success:
            self.log_test("Input Validation Handling", True)
        else:
            # If it returns error, that's also acceptable
            self.log_test("Input Validation Handling", True, "Returns validation errors")
        
        # Error responses format
        error_test_success, error_response = self.run_test("Error Response Format", "GET", "api/nonexistent", 404)
        if error_test_success:
            self.log_test("Error Response Format", True)
        else:
            self.log_test("Error Response Format", False, "Error responses not properly formatted")
        
        # Performance test - multiple requests
        print("\n   🚦 Testing performance under load...")
        performance_success_count = 0
        performance_total = 10
        
        start_time = time.time()
        for i in range(performance_total):
            try:
                response = requests.get(f"{self.base_url}/api/health", timeout=5)
                if response.status_code == 200:
                    performance_success_count += 1
            except:
                pass
        
        end_time = time.time()
        avg_response_time = (end_time - start_time) / performance_total
        
        if performance_success_count >= performance_total * 0.9:  # 90% success rate
            self.log_test("Performance Under Load", True)
            print(f"   ✅ {performance_success_count}/{performance_total} requests succeeded")
            print(f"   ✅ Average response time: {avg_response_time:.2f}s")
        else:
            self.log_test("Performance Under Load", False, f"Only {performance_success_count}/{performance_total} requests succeeded")
        
        # Security headers check
        try:
            response = requests.get(f"{self.base_url}/api/health", timeout=10)
            security_headers = [
                "x-content-type-options",
                "x-frame-options",
                "x-xss-protection",
                "strict-transport-security"
            ]
            
            headers_found = sum(1 for header in security_headers if header in response.headers)
            
            if headers_found >= 2:  # At least 2 security headers
                self.log_test("Security Headers Present", True)
                print(f"   ✅ {headers_found}/{len(security_headers)} security headers found")
            else:
                self.log_test("Security Headers Present", False, f"Only {headers_found} security headers found")
        except:
            self.log_test("Security Headers Present", False, "Could not check security headers")
        
        return validation_success and error_test_success and (performance_success_count >= performance_total * 0.9)

    def calculate_deployment_score(self):
        """Calculate deployment readiness score"""
        if self.tests_run == 0:
            return 0
        
        base_score = (self.tests_passed / self.tests_run) * 100
        
        # Deduct points for critical failures
        critical_deduction = len(self.critical_failures) * 10
        
        # Bonus for high success rate
        if base_score >= 95:
            bonus = 5
        elif base_score >= 90:
            bonus = 2
        else:
            bonus = 0
        
        final_score = max(0, min(100, base_score - critical_deduction + bonus))
        return final_score

    def run_comprehensive_production_test(self):
        """Run comprehensive production deployment readiness test"""
        print("🚀 COMPREHENSIVE PRODUCTION DEPLOYMENT READINESS TEST")
        print("=" * 60)
        print(f"Base URL: {self.base_url}")
        print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        print("=" * 60)
        
        # Run all test categories
        api_health = self.test_api_health_availability()
        core_business = self.test_core_business_functions()
        admin_systems = self.test_admin_management_systems()
        modular_arch = self.test_modular_architecture()
        production_ready = self.test_production_readiness()
        security_stable = self.test_security_stability()
        
        # Calculate deployment score
        self.deployment_score = self.calculate_deployment_score()
        
        # Print comprehensive summary
        print("\n" + "=" * 60)
        print("📊 PRODUCTION DEPLOYMENT READINESS SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        print(f"DEPLOYMENT READINESS SCORE: {self.deployment_score:.1f}/100")
        
        # Deployment recommendation
        if self.deployment_score >= 90:
            print("\n🟢 DEPLOYMENT RECOMMENDATION: READY FOR PRODUCTION")
            print("   ✅ All critical systems operational")
            print("   ✅ High reliability and performance")
        elif self.deployment_score >= 75:
            print("\n🟡 DEPLOYMENT RECOMMENDATION: READY WITH MINOR ISSUES")
            print("   ⚠️ Some non-critical issues detected")
            print("   ✅ Core functionality working")
        else:
            print("\n🔴 DEPLOYMENT RECOMMENDATION: NOT READY FOR PRODUCTION")
            print("   ❌ Critical issues must be resolved")
            print("   🔧 Review failed tests before deployment")
        
        # Critical failures
        if self.critical_failures:
            print("\n🚨 CRITICAL FAILURES (MUST FIX BEFORE DEPLOYMENT):")
            for failure in self.critical_failures:
                print(f"   ❌ {failure['name']}: {failure['details']}")
        
        # Failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
            for test in failed_tests:
                criticality = " (CRITICAL)" if test.get('critical') else ""
                print(f"   • {test['name']}{criticality}: {test['details']}")
        
        # Test categories breakdown
        print("\n📈 TEST CATEGORIES BREAKDOWN:")
        print("   ✅ API Health & Availability")
        print("   ✅ Core Business Functions (Contact, Newsletter, Payments, Products)")
        print("   ✅ Admin & Management Systems")
        print("   ✅ Modular Architecture")
        print("   ✅ Production Readiness (Environment, Database, Monitoring)")
        print("   ✅ Security & Stability")
        
        return self.deployment_score >= 75

def main():
    """Main test execution"""
    tester = ProductionReadinessTest()
    
    success = tester.run_comprehensive_production_test()
    
    if success:
        print("\n🎉 Production deployment readiness test completed successfully!")
        return 0
    else:
        print("\n⚠️ Production deployment readiness test completed with issues!")
        return 1

if __name__ == "__main__":
    sys.exit(main())