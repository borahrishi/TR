import requests
import sys
from datetime import datetime

class AuthAPITester:
    def __init__(self, base_url="https://fe45f5b3-bb91-4d3e-906c-50dd6745f86e.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.user_id = None

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, data=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)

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

        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return False, {}

    def test_user_registration(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        user_data = {
            "name": f"Test User {timestamp}",
            "email": f"testuser{timestamp}@example.com",
            "password": "TestPassword123!"
        }
        
        success, response = self.run_test("User Registration", "POST", "api/auth/register", 200, user_data)
        
        if success and 'user' in response:
            self.user_id = response['user']['id']
            print(f"   Registered user ID: {self.user_id}")
        
        return success, response

    def test_user_login(self, email, password):
        """Test user login"""
        login_data = {
            "email": email,
            "password": password
        }
        
        return self.run_test("User Login", "POST", "api/auth/login", 200, login_data)

    def test_user_profile(self, user_id):
        """Test get user profile"""
        return self.run_test("Get User Profile", "GET", f"api/users/{user_id}", 200)

    def test_update_profile(self, user_id):
        """Test update user profile"""
        update_data = {
            "name": "Updated Test User",
            "phone": "+1234567890",
            "date_of_birth": "1990-01-01"
        }
        
        return self.run_test("Update User Profile", "PUT", f"api/users/{user_id}", 200, update_data)

    def test_user_orders(self, user_id):
        """Test get user orders"""
        return self.run_test("Get User Orders", "GET", f"api/users/{user_id}/orders", 200)

    def test_user_addresses(self, user_id):
        """Test user address management"""
        # Test get addresses
        success1, _ = self.run_test("Get User Addresses", "GET", f"api/users/{user_id}/addresses", 200)
        
        # Test add address
        address_data = {
            "type": "home",
            "name": "Home Address",
            "full_name": "Test User",
            "street": "123 Test Street",
            "city": "Test City",
            "state": "Test State",
            "zip_code": "12345",
            "country": "Test Country",
            "phone": "+1234567890",
            "is_default": True
        }
        
        success2, _ = self.run_test("Add User Address", "POST", f"api/users/{user_id}/addresses", 200, address_data)
        
        return success1 and success2

    def test_loyalty_points(self, user_id):
        """Test loyalty points update"""
        points_data = {
            "points": 500
        }
        
        return self.run_test("Update User Points", "PUT", f"api/users/{user_id}/points", 200, points_data)

    def test_order_with_user(self, user_id):
        """Test order creation with user_id"""
        order_data = {
            "user_id": user_id,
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
        
        return self.run_test("Create Order with User", "POST", "api/orders", 200, order_data)

    def run_all_auth_tests(self):
        """Run all authentication and user management tests"""
        print("🔐 Starting Authentication & User Management Testing...")
        print(f"Base URL: {self.base_url}")
        print("=" * 60)

        # Test user registration
        reg_success, reg_response = self.test_user_registration()
        
        if reg_success and self.user_id:
            # Extract email and password for login test
            timestamp = datetime.now().strftime('%H%M%S')
            test_email = f"testuser{timestamp}@example.com"
            test_password = "TestPassword123!"
            
            # Test user login
            self.test_user_login(test_email, test_password)
            
            # Test user profile operations
            self.test_user_profile(self.user_id)
            self.test_update_profile(self.user_id)
            
            # Test user orders
            self.test_user_orders(self.user_id)
            
            # Test user addresses
            self.test_user_addresses(self.user_id)
            
            # Test loyalty points
            self.test_loyalty_points(self.user_id)
            
            # Test order creation with user_id
            self.test_order_with_user(self.user_id)

        # Print summary
        print("\n" + "=" * 60)
        print("📊 AUTH TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        return (self.tests_passed / self.tests_run) >= 0.8

def main():
    """Main test execution"""
    tester = AuthAPITester()
    success = tester.run_all_auth_tests()
    
    if success:
        print("\n🎉 Authentication testing completed successfully!")
        return 0
    else:
        print("\n⚠️ Authentication testing completed with issues!")
        return 1

if __name__ == "__main__":
    sys.exit(main())