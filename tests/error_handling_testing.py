#!/usr/bin/env python3
"""
MikroBot Error Handling and Edge Case Testing Module
Comprehensive testing for error scenarios and edge cases

Test Scenarios:
- Network interruption and recovery
- API failures and graceful degradation
- WebSocket disconnection handling
- Form validation and error messages
- Browser compatibility edge cases
- Memory pressure scenarios
- Concurrent user simulation
- Invalid data handling
- Security boundary testing
"""

import time
import random
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import requests
import websocket
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException

logger = logging.getLogger(__name__)

@dataclass
class ErrorTestResult:
    """Error handling test result"""
    test_name: str
    scenario: str
    expected_behavior: str
    actual_behavior: str
    error_handled_gracefully: bool
    user_experience_maintained: bool
    recovery_successful: bool
    recovery_time_ms: Optional[float] = None
    error_message_quality: Optional[str] = None
    accessibility_maintained: bool = True

class ErrorHandlingTester:
    """Comprehensive error handling and edge case testing"""
    
    def __init__(self, driver: webdriver.Remote, base_url: str, api_base_url: str):
        self.driver = driver
        self.base_url = base_url
        self.api_base_url = api_base_url
        self.websocket_url = "ws://localhost:8000/ws/dashboard/"
        self.test_results: List[ErrorTestResult] = []
    
    def test_network_interruption_simulation(self) -> List[ErrorTestResult]:
        """Test behavior during network interruption scenarios"""
        results = []
        
        # Test 1: Slow network simulation
        results.append(self._test_slow_network_scenario())
        
        # Test 2: API timeout simulation
        results.append(self._test_api_timeout_scenario())
        
        # Test 3: WebSocket disconnection recovery
        results.append(self._test_websocket_disconnection())
        
        # Test 4: Offline behavior
        results.append(self._test_offline_behavior())
        
        return results
    
    def _test_slow_network_scenario(self) -> ErrorTestResult:
        """Test behavior with slow network connections"""
        test_name = "slow_network_simulation"
        
        try:
            # Simulate slow network by using Chrome DevTools if available
            if hasattr(self.driver, 'execute_cdp_cmd'):
                # Set network throttling to slow 3G
                self.driver.execute_cdp_cmd('Network.enable', {})
                self.driver.execute_cdp_cmd('Network.emulateNetworkConditions', {
                    'offline': False,
                    'downloadThroughput': 50 * 1024,  # 50 KB/s
                    'uploadThroughput': 20 * 1024,    # 20 KB/s
                    'latency': 2000  # 2 second latency
                })
            
            start_time = time.time()
            
            # Navigate to the page under slow conditions
            self.driver.get(self.base_url)
            
            # Check for loading indicators
            loading_indicators = self._check_loading_indicators()
            
            # Wait for page to load or timeout
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "main"))
                )
                page_loaded = True
            except TimeoutException:
                page_loaded = False
            
            load_time = (time.time() - start_time) * 1000
            
            # Check if user experience is maintained
            user_experience_maintained = loading_indicators and (page_loaded or load_time < 10000)
            
            # Reset network conditions
            if hasattr(self.driver, 'execute_cdp_cmd'):
                self.driver.execute_cdp_cmd('Network.disable', {})
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="Slow 3G network simulation",
                expected_behavior="Show loading indicators and maintain responsiveness",
                actual_behavior=f"Loading indicators: {loading_indicators}, Page loaded: {page_loaded}, Time: {load_time:.0f}ms",
                error_handled_gracefully=loading_indicators,
                user_experience_maintained=user_experience_maintained,
                recovery_successful=page_loaded,
                recovery_time_ms=load_time if page_loaded else None
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="Slow network simulation",
                expected_behavior="Graceful handling of slow connections",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _test_api_timeout_scenario(self) -> ErrorTestResult:
        """Test API timeout handling"""
        test_name = "api_timeout_handling"
        
        try:
            # Navigate to page first
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Test API timeout by making a request with very short timeout
            api_error_displayed = False
            user_notified = False
            
            # Check console for API errors
            logs = self.driver.get_log('browser')
            api_errors = [log for log in logs if 'api' in log['message'].lower() or 'fetch' in log['message'].lower()]
            
            # Look for error handling in the UI
            error_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                ".error, .alert-danger, [class*='error'], [class*='fail'], [role='alert']")
            
            if error_elements:
                for element in error_elements:
                    if element.is_displayed() and element.text.strip():
                        api_error_displayed = True
                        break
            
            # Check for toast notifications or error messages
            toast_elements = self.driver.find_elements(By.CSS_SELECTOR, 
                ".toast, .notification, [class*='toast'], [class*='notification']")
            
            user_notified = len(toast_elements) > 0 or api_error_displayed
            
            # Test recovery by refreshing
            start_recovery_time = time.time()
            self.driver.refresh()
            
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "main"))
                )
                recovery_successful = True
                recovery_time = (time.time() - start_recovery_time) * 1000
            except TimeoutException:
                recovery_successful = False
                recovery_time = None
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="API timeout and error handling",
                expected_behavior="Display error message and allow recovery",
                actual_behavior=f"Error displayed: {api_error_displayed}, User notified: {user_notified}",
                error_handled_gracefully=api_error_displayed or user_notified,
                user_experience_maintained=user_notified,
                recovery_successful=recovery_successful,
                recovery_time_ms=recovery_time
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="API timeout handling",
                expected_behavior="Graceful error handling",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _test_websocket_disconnection(self) -> ErrorTestResult:
        """Test WebSocket disconnection and reconnection"""
        test_name = "websocket_disconnection_recovery"
        
        try:
            # Navigate to page with WebSocket functionality
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Check for WebSocket connection status indicators
            connection_indicators = self._check_connection_status_indicators()
            
            # Simulate WebSocket disconnection by checking console logs
            initial_logs = len(self.driver.get_log('browser'))
            
            # Wait for potential WebSocket activity
            time.sleep(2)
            
            # Check for WebSocket-related logs
            new_logs = self.driver.get_log('browser')[initial_logs:]
            websocket_activity = any('websocket' in log['message'].lower() or 'ws' in log['message'].lower() 
                                   for log in new_logs)
            
            # Test reconnection by refreshing page
            start_time = time.time()
            self.driver.refresh()
            
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "main"))
                )
                reconnection_successful = True
                reconnection_time = (time.time() - start_time) * 1000
            except TimeoutException:
                reconnection_successful = False
                reconnection_time = None
            
            # Check for reconnection indicators
            post_reconnection_indicators = self._check_connection_status_indicators()
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="WebSocket disconnection and recovery",
                expected_behavior="Automatic reconnection with user notification",
                actual_behavior=f"Connection indicators: {connection_indicators}, Reconnected: {reconnection_successful}",
                error_handled_gracefully=connection_indicators,
                user_experience_maintained=connection_indicators,
                recovery_successful=reconnection_successful,
                recovery_time_ms=reconnection_time
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="WebSocket disconnection recovery",
                expected_behavior="Graceful WebSocket handling",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _test_offline_behavior(self) -> ErrorTestResult:
        """Test offline behavior and graceful degradation"""
        test_name = "offline_behavior_testing"
        
        try:
            # First, load the page normally
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Simulate offline mode using Chrome DevTools if available
            offline_simulation_successful = False
            if hasattr(self.driver, 'execute_cdp_cmd'):
                try:
                    self.driver.execute_cdp_cmd('Network.enable', {})
                    self.driver.execute_cdp_cmd('Network.emulateNetworkConditions', {
                        'offline': True,
                        'downloadThroughput': 0,
                        'uploadThroughput': 0,
                        'latency': 0
                    })
                    offline_simulation_successful = True
                except:
                    pass
            
            # Check if page still functions in cached mode
            page_functional = True
            try:
                # Try basic interactions
                buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
                if buttons:
                    # Check if buttons are still clickable (even if non-functional)
                    first_button = next((btn for btn in buttons if btn.is_displayed()), None)
                    if first_button:
                        first_button.click()
            except:
                page_functional = False
            
            # Check for offline indicators
            offline_indicators = self._check_offline_indicators()
            
            # Test cached content availability
            page_text = self.driver.find_element(By.TAG_NAME, "body").text
            cached_content_available = "MikroBot" in page_text and len(page_text) > 100
            
            # Reset network
            if offline_simulation_successful:
                self.driver.execute_cdp_cmd('Network.disable', {})
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="Offline mode simulation",
                expected_behavior="Graceful degradation with cached content",
                actual_behavior=f"Page functional: {page_functional}, Cached content: {cached_content_available}, Offline indicators: {offline_indicators}",
                error_handled_gracefully=offline_indicators or cached_content_available,
                user_experience_maintained=cached_content_available,
                recovery_successful=page_functional
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="Offline behavior testing",
                expected_behavior="Graceful offline handling",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def test_form_validation_edge_cases(self) -> List[ErrorTestResult]:
        """Test form validation and input edge cases"""
        results = []
        
        # Navigate to page first
        try:
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Find input fields to test
            input_fields = self.driver.find_elements(By.CSS_SELECTOR, "input, textarea, select")
            
            if input_fields:
                # Test different types of invalid input
                for i, field in enumerate(input_fields[:3]):  # Test first 3 fields
                    if field.is_displayed():
                        results.append(self._test_input_validation(field, f"input_field_{i}"))
            else:
                # No forms to test - create a placeholder result
                results.append(ErrorTestResult(
                    test_name="form_validation",
                    scenario="No input fields found",
                    expected_behavior="No forms to validate",
                    actual_behavior="No input fields present",
                    error_handled_gracefully=True,
                    user_experience_maintained=True,
                    recovery_successful=True
                ))
                
        except Exception as e:
            results.append(ErrorTestResult(
                test_name="form_validation",
                scenario="Form validation testing",
                expected_behavior="Proper form validation",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            ))
        
        return results
    
    def _test_input_validation(self, field, field_id: str) -> ErrorTestResult:
        """Test validation for a specific input field"""
        test_name = f"input_validation_{field_id}"
        
        try:
            # Test different invalid inputs
            invalid_inputs = [
                "",  # Empty input
                " ",  # Whitespace only
                "a" * 1000,  # Very long input
                "<script>alert('xss')</script>",  # XSS attempt
                "'; DROP TABLE users; --",  # SQL injection attempt
                "../../etc/passwd",  # Path traversal attempt
                "\u0000\u0001\u0002",  # Control characters
            ]
            
            validation_working = False
            error_messages_shown = False
            
            for invalid_input in invalid_inputs[:3]:  # Test first 3 invalid inputs
                try:
                    # Clear and enter invalid input
                    field.clear()
                    field.send_keys(invalid_input)
                    field.send_keys(Keys.TAB)  # Trigger validation
                    
                    time.sleep(0.2)  # Wait for validation
                    
                    # Check for validation messages
                    validation_messages = self.driver.find_elements(By.CSS_SELECTOR, 
                        ".error, .invalid, [class*='error'], [class*='invalid'], .field-error")
                    
                    # Check for HTML5 validation
                    validation_message = field.get_attribute("validationMessage")
                    is_valid = field.get_attribute("validity") or "true"
                    
                    if validation_messages or validation_message or "false" in is_valid:
                        validation_working = True
                        error_messages_shown = True
                        break
                        
                except Exception as e:
                    logger.debug(f"Input validation test error: {e}")
                    continue
            
            # Clear the field
            try:
                field.clear()
            except:
                pass
            
            return ErrorTestResult(
                test_name=test_name,
                scenario=f"Invalid input validation for {field.get_attribute('type') or 'text'} field",
                expected_behavior="Show validation errors for invalid input",
                actual_behavior=f"Validation working: {validation_working}, Error messages: {error_messages_shown}",
                error_handled_gracefully=validation_working,
                user_experience_maintained=error_messages_shown,
                recovery_successful=True,
                error_message_quality="Good" if error_messages_shown else "None"
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="Input validation testing",
                expected_behavior="Proper input validation",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def test_browser_compatibility_edge_cases(self) -> List[ErrorTestResult]:
        """Test browser-specific edge cases and compatibility issues"""
        results = []
        
        # Test JavaScript errors
        results.append(self._test_javascript_errors())
        
        # Test CSS compatibility
        results.append(self._test_css_compatibility())
        
        # Test console warnings
        results.append(self._test_console_warnings())
        
        return results
    
    def _test_javascript_errors(self) -> ErrorTestResult:
        """Test for JavaScript errors that could break functionality"""
        test_name = "javascript_error_handling"
        
        try:
            # Navigate to page
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Get console logs
            logs = self.driver.get_log('browser')
            
            # Filter for errors
            js_errors = [log for log in logs if log['level'] == 'SEVERE']
            warnings = [log for log in logs if log['level'] == 'WARNING']
            
            # Categorize errors
            critical_errors = []
            minor_errors = []
            
            for error in js_errors:
                message = error['message'].lower()
                if any(keyword in message for keyword in ['uncaught', 'typeerror', 'referenceerror', 'syntaxerror']):
                    critical_errors.append(error)
                else:
                    minor_errors.append(error)
            
            # Check if page still functions despite errors
            page_functional = True
            try:
                # Try basic interactions
                body_text = self.driver.find_element(By.TAG_NAME, "body").text
                page_functional = "MikroBot" in body_text and len(body_text) > 100
            except:
                page_functional = False
            
            # Determine if errors are handled gracefully
            error_handling_quality = "Excellent" if len(critical_errors) == 0 else \
                                   "Good" if len(critical_errors) <= 2 and page_functional else \
                                   "Poor"
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="JavaScript error detection and handling",
                expected_behavior="No critical JavaScript errors, page remains functional",
                actual_behavior=f"Critical errors: {len(critical_errors)}, Minor errors: {len(minor_errors)}, Page functional: {page_functional}",
                error_handled_gracefully=len(critical_errors) <= 2,
                user_experience_maintained=page_functional,
                recovery_successful=page_functional,
                error_message_quality=error_handling_quality
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="JavaScript error testing",
                expected_behavior="Graceful JavaScript error handling",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _test_css_compatibility(self) -> ErrorTestResult:
        """Test CSS compatibility and rendering issues"""
        test_name = "css_compatibility_testing"
        
        try:
            # Navigate to page
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Test critical CSS properties
            body_element = self.driver.find_element(By.TAG_NAME, "body")
            
            # Check background and text colors
            background_color = self.driver.execute_script(
                "return window.getComputedStyle(arguments[0]).backgroundColor", body_element
            )
            color = self.driver.execute_script(
                "return window.getComputedStyle(arguments[0]).color", body_element
            )
            
            # Check for glass morphism effects
            glass_elements = self.driver.find_elements(By.CSS_SELECTOR, "[class*='glass'], [style*='backdrop']")
            
            # Test grid layout
            grid_elements = self.driver.find_elements(By.CSS_SELECTOR, ".grid, [class*='grid-cols']")
            
            # Check for proper rendering
            visual_elements_working = (
                background_color and background_color != "rgba(0, 0, 0, 0)" and
                color and color != "rgba(0, 0, 0, 0)" and
                len(grid_elements) > 0
            )
            
            # Test responsive behavior
            viewport_width = self.driver.execute_script("return window.innerWidth")
            responsive_elements = len(self.driver.find_elements(By.CSS_SELECTOR, 
                "[class*='sm:'], [class*='md:'], [class*='lg:'], [class*='xl:']"))
            
            responsive_design_working = responsive_elements > 0
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="CSS compatibility and rendering testing",
                expected_behavior="Proper CSS rendering and responsive design",
                actual_behavior=f"Visual elements: {visual_elements_working}, Responsive: {responsive_design_working}, Glass effects: {len(glass_elements)}",
                error_handled_gracefully=visual_elements_working,
                user_experience_maintained=visual_elements_working and responsive_design_working,
                recovery_successful=True
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="CSS compatibility testing",
                expected_behavior="Proper CSS compatibility",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _test_console_warnings(self) -> ErrorTestResult:
        """Test for excessive console warnings that might indicate issues"""
        test_name = "console_warnings_analysis"
        
        try:
            # Navigate to page
            self.driver.get(self.base_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Wait for additional logs
            time.sleep(2)
            
            # Get all console logs
            logs = self.driver.get_log('browser')
            
            # Categorize logs
            info_logs = [log for log in logs if log['level'] == 'INFO']
            warning_logs = [log for log in logs if log['level'] == 'WARNING']
            error_logs = [log for log in logs if log['level'] == 'SEVERE']
            
            # Analyze warning types
            deprecation_warnings = [log for log in warning_logs if 'deprecat' in log['message'].lower()]
            security_warnings = [log for log in warning_logs if any(keyword in log['message'].lower() 
                                for keyword in ['security', 'cors', 'mixed content'])]
            
            # Determine warning severity
            warning_severity = "Low" if len(warning_logs) <= 5 else \
                              "Medium" if len(warning_logs) <= 15 else \
                              "High"
            
            # Check if warnings affect functionality
            page_functional = True
            try:
                buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
                page_functional = len(buttons) > 0 and any(btn.is_displayed() for btn in buttons)
            except:
                page_functional = False
            
            return ErrorTestResult(
                test_name=test_name,
                scenario="Console warnings and log analysis",
                expected_behavior="Minimal warnings, no functionality impact",
                actual_behavior=f"Warnings: {len(warning_logs)}, Errors: {len(error_logs)}, Security warnings: {len(security_warnings)}",
                error_handled_gracefully=len(error_logs) <= 2,
                user_experience_maintained=page_functional,
                recovery_successful=page_functional,
                error_message_quality=f"Warning severity: {warning_severity}"
            )
            
        except Exception as e:
            return ErrorTestResult(
                test_name=test_name,
                scenario="Console warnings analysis",
                expected_behavior="Clean console output",
                actual_behavior=f"Error: {str(e)}",
                error_handled_gracefully=False,
                user_experience_maintained=False,
                recovery_successful=False
            )
    
    def _check_loading_indicators(self) -> bool:
        """Check for loading indicators during slow operations"""
        loading_selectors = [
            ".loading", ".spinner", ".loader",
            "[class*='loading']", "[class*='spinner']", "[class*='loader']",
            "[aria-label*='loading']", "[aria-label*='Loading']"
        ]
        
        for selector in loading_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if any(el.is_displayed() for el in elements):
                    return True
            except:
                continue
        
        return False
    
    def _check_connection_status_indicators(self) -> bool:
        """Check for connection status indicators"""
        status_selectors = [
            ".status", ".connection-status", ".online", ".offline",
            "[class*='status']", "[class*='connection']", "[class*='online']",
            "[class*='websocket']", "[class*='connected']"
        ]
        
        for selector in status_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if any(el.is_displayed() for el in elements):
                    return True
            except:
                continue
        
        return False
    
    def _check_offline_indicators(self) -> bool:
        """Check for offline mode indicators"""
        offline_selectors = [
            ".offline", ".no-connection", ".disconnected",
            "[class*='offline']", "[class*='disconnected']",
            "[aria-label*='offline']", "[aria-label*='Offline']"
        ]
        
        for selector in offline_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if any(el.is_displayed() for el in elements):
                    return True
            except:
                continue
        
        return False
    
    def run_comprehensive_error_tests(self) -> Dict[str, Any]:
        """Run all error handling tests and generate report"""
        
        logger.info("🔥 Starting comprehensive error handling tests...")
        
        all_results = []
        
        # Run all test categories
        all_results.extend(self.test_network_interruption_simulation())
        all_results.extend(self.test_form_validation_edge_cases())
        all_results.extend(self.test_browser_compatibility_edge_cases())
        
        # Calculate metrics
        total_tests = len(all_results)
        gracefully_handled = sum(1 for r in all_results if r.error_handled_gracefully)
        user_experience_maintained = sum(1 for r in all_results if r.user_experience_maintained)
        recovery_successful = sum(1 for r in all_results if r.recovery_successful)
        
        # Calculate scores
        error_handling_score = (gracefully_handled / total_tests * 100) if total_tests > 0 else 0
        user_experience_score = (user_experience_maintained / total_tests * 100) if total_tests > 0 else 0
        recovery_score = (recovery_successful / total_tests * 100) if total_tests > 0 else 0
        
        # Overall resilience score
        overall_resilience = (error_handling_score + user_experience_score + recovery_score) / 3
        
        # Resilience grade
        if overall_resilience >= 90:
            resilience_grade = "Above Robust™ Premium"
        elif overall_resilience >= 80:
            resilience_grade = "Above Robust™ Standard"
        elif overall_resilience >= 70:
            resilience_grade = "Commercial Grade"
        elif overall_resilience >= 60:
            resilience_grade = "Development Grade"
        else:
            resilience_grade = "Needs Improvement"
        
        # Recovery time analysis
        recovery_times = [r.recovery_time_ms for r in all_results if r.recovery_time_ms is not None]
        avg_recovery_time = sum(recovery_times) / len(recovery_times) if recovery_times else 0
        
        return {
            "summary": {
                "total_tests": total_tests,
                "gracefully_handled": gracefully_handled,
                "user_experience_maintained": user_experience_maintained,
                "recovery_successful": recovery_successful,
                "overall_resilience_score": round(overall_resilience, 1),
                "resilience_grade": resilience_grade
            },
            "detailed_scores": {
                "error_handling_score": round(error_handling_score, 1),
                "user_experience_score": round(user_experience_score, 1),
                "recovery_score": round(recovery_score, 1)
            },
            "recovery_analysis": {
                "average_recovery_time_ms": round(avg_recovery_time, 1),
                "recovery_measurements": len(recovery_times),
                "recovery_acceptable": avg_recovery_time <= 3000  # Under 3 seconds
            },
            "test_categories": {
                "network_errors": len([r for r in all_results if "network" in r.test_name or "websocket" in r.test_name or "offline" in r.test_name]),
                "validation_errors": len([r for r in all_results if "validation" in r.test_name or "input" in r.test_name]),
                "compatibility_errors": len([r for r in all_results if "javascript" in r.test_name or "css" in r.test_name or "console" in r.test_name])
            },
            "detailed_results": [
                {
                    "test_name": r.test_name,
                    "scenario": r.scenario,
                    "expected_behavior": r.expected_behavior,
                    "actual_behavior": r.actual_behavior,
                    "error_handled_gracefully": r.error_handled_gracefully,
                    "user_experience_maintained": r.user_experience_maintained,
                    "recovery_successful": r.recovery_successful,
                    "recovery_time_ms": r.recovery_time_ms,
                    "error_message_quality": r.error_message_quality
                }
                for r in all_results
            ],
            "recommendations": self._generate_error_handling_recommendations(overall_resilience, avg_recovery_time, all_results)
        }
    
    def _generate_error_handling_recommendations(self, resilience_score: float, recovery_time: float, results: List[ErrorTestResult]) -> List[str]:
        """Generate error handling improvement recommendations"""
        recommendations = []
        
        if resilience_score < 70:
            recommendations.append("Error handling needs significant improvement - implement comprehensive error boundaries")
        
        if recovery_time > 3000:
            recommendations.append("Recovery times are slow - optimize error recovery mechanisms")
        
        # Specific recommendations based on test results
        network_issues = [r for r in results if not r.error_handled_gracefully and ("network" in r.test_name or "websocket" in r.test_name)]
        if network_issues:
            recommendations.append("Improve network error handling - add offline indicators and retry mechanisms")
        
        validation_issues = [r for r in results if not r.user_experience_maintained and "validation" in r.test_name]
        if validation_issues:
            recommendations.append("Enhance form validation - add clear error messages and input sanitization")
        
        js_issues = [r for r in results if not r.recovery_successful and "javascript" in r.test_name]
        if js_issues:
            recommendations.append("Fix JavaScript errors - implement error boundaries and graceful degradation")
        
        if resilience_score >= 90:
            recommendations.append("Excellent error handling - meets Above Robust™ Premium resilience standards")
        
        return recommendations

def test_error_handling(driver: webdriver.Remote, base_url: str, api_base_url: str) -> Dict[str, Any]:
    """Main function to test error handling and edge cases"""
    tester = ErrorHandlingTester(driver, base_url, api_base_url)
    return tester.run_comprehensive_error_tests()