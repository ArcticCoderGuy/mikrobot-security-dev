#!/usr/bin/env python3
"""
MikroBot QA Setup Validation Script
Quick validation to ensure all QA testing modules are properly configured

Run this before executing the comprehensive QA suite to validate:
- All dependencies are installed
- WebDriver is available
- Test modules can be imported
- Frontend and API are accessible
- Basic functionality works
"""

import sys
import os
import time
import importlib
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def print_header(title: str):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"🔍 {title}")
    print("="*60)

def print_result(test_name: str, passed: bool, details: str = ""):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} {test_name}")
    if details:
        print(f"    {details}")

def validate_dependencies():
    """Validate required dependencies"""
    print_header("DEPENDENCY VALIDATION")
    
    required_packages = [
        ('selenium', 'WebDriver automation'),
        ('requests', 'HTTP requests'),
        ('websocket', 'WebSocket testing'),
        ('dataclasses', 'Data structures'),
        ('statistics', 'Statistical calculations'),
        ('json', 'JSON processing'),
        ('time', 'Timing functions'),
        ('logging', 'Logging system')
    ]
    
    all_passed = True
    
    for package, description in required_packages:
        try:
            importlib.import_module(package)
            print_result(f"{package}", True, description)
        except ImportError as e:
            print_result(f"{package}", False, f"Import failed: {e}")
            all_passed = False
    
    return all_passed

def validate_webdriver():
    """Validate WebDriver availability"""
    print_header("WEBDRIVER VALIDATION")
    
    webdriver_tests = [
        ('Chrome WebDriver', 'chrome'),
        ('Firefox WebDriver', 'firefox'),
        ('Edge WebDriver', 'edge')
    ]
    
    any_passed = False
    
    for name, browser in webdriver_tests:
        try:
            from selenium import webdriver
            
            if browser == 'chrome':
                from selenium.webdriver.chrome.options import Options
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                driver = webdriver.Chrome(options=options)
                
            elif browser == 'firefox':
                from selenium.webdriver.firefox.options import Options
                options = Options()
                options.add_argument('--headless')
                driver = webdriver.Firefox(options=options)
                
            elif browser == 'edge':
                from selenium.webdriver.edge.options import Options
                options = Options()
                options.add_argument('--headless')
                driver = webdriver.Edge(options=options)
            
            # Test basic functionality
            driver.get('data:text/html,<html><body><h1>Test</h1></body></html>')
            title = driver.title
            driver.quit()
            
            print_result(name, True, f"Available and functional")
            any_passed = True
            
        except Exception as e:
            print_result(name, False, f"Error: {str(e)[:100]}")
    
    return any_passed

def validate_test_modules():
    """Validate our custom test modules"""
    print_header("TEST MODULE VALIDATION")
    
    test_modules = [
        ('comprehensive_qa_testing_suite', 'Main comprehensive QA suite'),
        ('mobile_touch_testing', 'Mobile touch interaction testing'),
        ('trading_performance_testing', 'Trading performance testing'),
        ('error_handling_testing', 'Error handling and edge cases'),
        ('run_comprehensive_qa', 'Main orchestration script')
    ]
    
    all_passed = True
    
    for module_name, description in test_modules:
        try:
            module = importlib.import_module(module_name)
            
            # Check for key classes/functions
            key_items = []
            if hasattr(module, 'MikroBotComprehensiveQA'):
                key_items.append('MikroBotComprehensiveQA')
            if hasattr(module, 'test_mobile_touch_interactions'):
                key_items.append('test_mobile_touch_interactions')
            if hasattr(module, 'test_trading_performance'):
                key_items.append('test_trading_performance')
            if hasattr(module, 'test_error_handling'):
                key_items.append('test_error_handling')
            if hasattr(module, 'QATestOrchestrator'):
                key_items.append('QATestOrchestrator')
            
            details = f"Loaded successfully"
            if key_items:
                details += f" - Contains: {', '.join(key_items)}"
            
            print_result(module_name, True, details)
            
        except ImportError as e:
            print_result(module_name, False, f"Import failed: {e}")
            all_passed = False
        except Exception as e:
            print_result(module_name, False, f"Error: {e}")
            all_passed = False
    
    return all_passed

def validate_frontend_accessibility():
    """Validate frontend accessibility"""
    print_header("FRONTEND ACCESSIBILITY")
    
    frontend_urls = [
        ('http://localhost:3000', 'React frontend (default)'),
        ('http://localhost:3001', 'React frontend (alternative)')
    ]
    
    any_accessible = False
    
    for url, description in frontend_urls:
        try:
            import requests
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                content_length = len(response.content)
                has_react = 'react' in response.text.lower() or 'mikrobot' in response.text.lower()
                
                print_result(description, True, f"Status: {response.status_code}, Size: {content_length} bytes, React: {has_react}")
                any_accessible = True
            else:
                print_result(description, False, f"Status code: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print_result(description, False, "Connection refused - server not running")
        except requests.exceptions.Timeout:
            print_result(description, False, "Connection timeout")
        except Exception as e:
            print_result(description, False, f"Error: {e}")
    
    return any_accessible

def validate_api_accessibility():
    """Validate API accessibility"""
    print_header("API ACCESSIBILITY")
    
    api_endpoints = [
        ('http://localhost:8000/api/v1/system/status/', 'System status'),
        ('http://localhost:8000/api/v1/test/session14/', 'Session 14 test data'),
        ('http://localhost:8000/api/v1/account/balance/', 'Account balance'),
        ('http://localhost:8000/api/v1/trades/', 'Trading data')
    ]
    
    any_accessible = False
    
    for url, description in api_endpoints:
        try:
            import requests
            response = requests.get(url, timeout=5)
            
            if response.status_code in [200, 201, 202]:
                try:
                    data = response.json()
                    has_data = bool(data)
                    print_result(description, True, f"Status: {response.status_code}, Has data: {has_data}")
                    any_accessible = True
                except:
                    print_result(description, True, f"Status: {response.status_code}, Non-JSON response")
                    any_accessible = True
            else:
                print_result(description, False, f"Status code: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print_result(description, False, "Connection refused - API not running")
        except requests.exceptions.Timeout:
            print_result(description, False, "Connection timeout")
        except Exception as e:
            print_result(description, False, f"Error: {e}")
    
    return any_accessible

def validate_websocket_accessibility():
    """Validate WebSocket accessibility"""
    print_header("WEBSOCKET ACCESSIBILITY")
    
    websocket_url = "ws://localhost:8000/ws/dashboard/"
    
    try:
        import websocket as ws
        
        connection_successful = False
        error_message = ""
        
        def on_open(websocket):
            nonlocal connection_successful
            connection_successful = True
            websocket.close()
        
        def on_error(websocket, error):
            nonlocal error_message
            error_message = str(error)
        
        websocket_client = ws.WebSocketApp(
            websocket_url,
            on_open=on_open,
            on_error=on_error
        )
        
        # Try to connect with short timeout
        import threading
        def run_websocket():
            websocket_client.run_forever(ping_interval=1, ping_timeout=0.5)
        
        thread = threading.Thread(target=run_websocket)
        thread.daemon = True
        thread.start()
        thread.join(timeout=3)  # 3 second timeout
        
        if connection_successful:
            print_result("WebSocket connection", True, "Connected successfully")
            return True
        else:
            print_result("WebSocket connection", False, f"Failed to connect: {error_message}")
            return False
            
    except Exception as e:
        print_result("WebSocket connection", False, f"Error: {e}")
        return False

def run_basic_functionality_test():
    """Run a basic functionality test"""
    print_header("BASIC FUNCTIONALITY TEST")
    
    try:
        # Test Chrome WebDriver with a simple page
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.by import By
        
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=options)
        
        try:
            # Navigate to a test page
            test_html = """
            <html>
                <body>
                    <h1 id="title">MikroBot Test Page</h1>
                    <button id="test-btn">Test Button</button>
                    <input id="test-input" type="text" placeholder="Test input">
                </body>
            </html>
            """
            
            driver.get(f"data:text/html,{test_html}")
            
            # Test element finding
            title = driver.find_element(By.ID, "title")
            button = driver.find_element(By.ID, "test-btn")
            input_field = driver.find_element(By.ID, "test-input")
            
            # Test interactions
            button.click()
            input_field.send_keys("test text")
            
            # Test JavaScript execution
            result = driver.execute_script("return document.title")
            
            print_result("Basic WebDriver functionality", True, "All basic operations successful")
            return True
            
        finally:
            driver.quit()
            
    except Exception as e:
        print_result("Basic WebDriver functionality", False, f"Error: {e}")
        return False

def main():
    """Main validation function"""
    print("🚀 MikroBot QA Setup Validation")
    print("="*60)
    
    validation_results = []
    
    # Run all validations
    validation_results.append(("Dependencies", validate_dependencies()))
    validation_results.append(("WebDriver", validate_webdriver()))
    validation_results.append(("Test Modules", validate_test_modules()))
    validation_results.append(("Frontend", validate_frontend_accessibility()))
    validation_results.append(("API", validate_api_accessibility()))
    validation_results.append(("WebSocket", validate_websocket_accessibility()))
    validation_results.append(("Basic Functionality", run_basic_functionality_test()))
    
    # Summary
    print_header("VALIDATION SUMMARY")
    
    passed_count = 0
    total_count = len(validation_results)
    
    for test_name, passed in validation_results:
        print_result(test_name, passed)
        if passed:
            passed_count += 1
    
    success_rate = (passed_count / total_count) * 100
    
    print(f"\nOverall Success Rate: {success_rate:.1f}% ({passed_count}/{total_count})")
    
    # Recommendations
    print("\n📋 RECOMMENDATIONS:")
    
    if success_rate >= 85:
        print("✅ System is ready for comprehensive QA testing!")
        print("   Run: python run_comprehensive_qa.py")
    elif success_rate >= 70:
        print("⚠️  Most components are ready, but some issues need attention:")
        
        for test_name, passed in validation_results:
            if not passed:
                if "WebDriver" in test_name:
                    print("   - Install browser WebDrivers (chromedriver, geckodriver, edgedriver)")
                elif "Frontend" in test_name:
                    print("   - Start the React frontend: cd frontend && npm run dev")
                elif "API" in test_name:
                    print("   - Start the Django API: python manage.py runserver 8000")
                elif "WebSocket" in test_name:
                    print("   - Start WebSocket services or check Django Channels configuration")
                elif "Dependencies" in test_name:
                    print("   - Install missing Python packages: pip install selenium requests websocket-client")
    else:
        print("❌ Significant issues detected. Please address the following:")
        print("   1. Install missing dependencies: pip install selenium requests websocket-client")
        print("   2. Install WebDriver for your browser (Chrome recommended)")
        print("   3. Start the frontend: cd frontend && npm run dev")
        print("   4. Start the API: python manage.py runserver 8000")
        print("   5. Verify all test modules are in the correct directory")
    
    print("\n" + "="*60)
    
    # Return exit code
    if success_rate >= 70:
        return 0  # Success
    else:
        return 1  # Issues detected

if __name__ == "__main__":
    exit(main())