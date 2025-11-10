import requests
import sys
import json
from datetime import datetime

class DefineEdgeChatbotTester:
    def __init__(self, base_url="https://edge-learning-bot.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.session_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_create_new_session(self):
        """Test creating a new chat session"""
        success, response = self.run_test("Create New Session", "POST", "chat/new", 200)
        if success and 'id' in response:
            self.session_id = response['id']
            print(f"   Session ID: {self.session_id}")
            return True
        return False

    def test_get_sessions(self):
        """Test getting all chat sessions"""
        return self.run_test("Get Chat Sessions", "GET", "chat/sessions", 200)

    def test_send_message_with_stock(self):
        """Test sending a message with stock symbol"""
        if not self.session_id:
            print("❌ No session ID available for message test")
            return False
        
        message_data = {
            "session_id": self.session_id,
            "content": "Tell me about KSCL stock"
        }
        
        success, response = self.run_test(
            "Send Message with Stock Symbol", 
            "POST", 
            "chat/message", 
            200, 
            data=message_data
        )
        
        if success:
            # Verify response structure
            required_fields = ['user_message', 'ai_message', 'stock_data', 'learning_content']
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"❌ Missing fields in response: {missing_fields}")
                return False
            
            # Verify stock data structure
            stock_data = response.get('stock_data', {})
            if 'r_zone_data' not in stock_data or 'radar_data' not in stock_data:
                print("❌ Missing R Zone or Radar data in stock_data")
                return False
            
            # Verify learning content
            learning_content = response.get('learning_content', [])
            if not learning_content or len(learning_content) == 0:
                print("❌ No learning content recommendations returned")
                return False
            
            print("✅ Stock symbol extraction and mock data generation working")
            return True
        
        return False

    def test_send_message_without_stock(self):
        """Test sending a message without stock symbol"""
        if not self.session_id:
            print("❌ No session ID available for message test")
            return False
        
        message_data = {
            "session_id": self.session_id,
            "content": "What is technical analysis?"
        }
        
        success, response = self.run_test(
            "Send Message without Stock Symbol", 
            "POST", 
            "chat/message", 
            200, 
            data=message_data
        )
        
        if success:
            # Should have user and AI messages but no stock data
            if 'user_message' not in response or 'ai_message' not in response:
                print("❌ Missing user_message or ai_message in response")
                return False
            
            # Stock data should be None for non-stock queries
            if response.get('stock_data') is not None:
                print("❌ Stock data should be None for non-stock queries")
                return False
            
            print("✅ Non-stock message handling working correctly")
            return True
        
        return False

    def test_get_chat_history(self):
        """Test getting chat history for a session"""
        if not self.session_id:
            print("❌ No session ID available for history test")
            return False
        
        return self.run_test("Get Chat History", "GET", f"chat/history/{self.session_id}", 200)

    def test_delete_session(self):
        """Test deleting a chat session"""
        if not self.session_id:
            print("❌ No session ID available for delete test")
            return False
        
        return self.run_test("Delete Session", "DELETE", f"chat/session/{self.session_id}", 200)

    def test_stock_symbol_extraction(self):
        """Test stock symbol extraction logic"""
        print("\n🔍 Testing Stock Symbol Extraction Logic...")
        
        # Test cases for stock symbol extraction
        test_cases = [
            ("Tell me about KSCL", "KSCL"),
            ("What is RELIANCE doing?", "RELIANCE"),
            ("How is TCS performing?", "TCS"),
            ("I want to know about HDFC", "HDFC"),
            ("What does RSI mean?", None),  # No stock symbol
            ("Tell me about the market", None),  # No stock symbol
        ]
        
        # We can't directly test the extraction function, but we can test via API
        for test_input, expected_symbol in test_cases:
            # Create a new session for each test
            success, session_response = self.run_test(f"Create Session for '{test_input}'", "POST", "chat/new", 200)
            if not success:
                continue
                
            test_session_id = session_response['id']
            message_data = {
                "session_id": test_session_id,
                "content": test_input
            }
            
            success, response = self.run_test(
                f"Extract Symbol from '{test_input}'", 
                "POST", 
                "chat/message", 
                200, 
                data=message_data
            )
            
            if success:
                user_message = response.get('user_message', {})
                extracted_symbol = user_message.get('stock_symbol')
                
                if expected_symbol is None:
                    if extracted_symbol is None:
                        print(f"✅ Correctly identified no symbol in: '{test_input}'")
                    else:
                        print(f"❌ Incorrectly extracted '{extracted_symbol}' from: '{test_input}'")
                else:
                    if extracted_symbol == expected_symbol:
                        print(f"✅ Correctly extracted '{extracted_symbol}' from: '{test_input}'")
                    else:
                        print(f"❌ Expected '{expected_symbol}' but got '{extracted_symbol}' from: '{test_input}'")
            
            # Clean up test session
            self.run_test(f"Delete Test Session", "DELETE", f"chat/session/{test_session_id}", 200)

def main():
    print("🚀 Starting Define Edge Chatbot Backend Tests")
    print("=" * 60)
    
    tester = DefineEdgeChatbotTester()
    
    # Run all tests
    tests = [
        tester.test_root_endpoint,
        tester.test_create_new_session,
        tester.test_get_sessions,
        tester.test_send_message_with_stock,
        tester.test_send_message_without_stock,
        tester.test_get_chat_history,
        tester.test_stock_symbol_extraction,
        tester.test_delete_session,
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
    
    # Print final results
    print("\n" + "=" * 60)
    print(f"📊 Backend Tests Summary:")
    print(f"   Tests Run: {tester.tests_run}")
    print(f"   Tests Passed: {tester.tests_passed}")
    print(f"   Success Rate: {(tester.tests_passed/tester.tests_run*100):.1f}%" if tester.tests_run > 0 else "No tests run")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All backend tests passed!")
        return 0
    else:
        print("⚠️  Some backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())