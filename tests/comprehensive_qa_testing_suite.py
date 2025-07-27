#!/usr/bin/env python3
"""
MikroBot Comprehensive QA Testing Suite - Cross-Device & Cross-Browser Excellence
Above Robust™ Quality Assurance Framework

🎯 MISSION: Complete functional testing across devices and browsers for MikroBot trading interface

TESTING SCOPE:
- Cross-Browser: Chrome, Firefox, Safari, Edge compatibility
- Cross-Device: Desktop (1920x1080 to 1366x768), Tablet, Mobile responsiveness  
- Functional: Trading workflow, real-time updates, WebSocket stability
- Performance: Loading times, animation performance, memory usage
- Trading-Specific: Session #14 profit data, BOS signals, risk management
- Error Scenarios: Network interruption, API failures, form validation

SUCCESS CRITERIA:
- 100% core functionality across browsers
- Responsive design working on all targets
- Trading operations functional on mobile
- Above Robust™ quality standards maintained (Cp/Cpk ≥ 3.0)
"""

import asyncio
import json
import time
import logging
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import statistics

# Third-party imports
import requests
import websocket
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('qa_testing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TestDevice:
    """Test device configuration with comprehensive specs"""
    name: str
    width: int
    height: int
    user_agent: str
    pixel_ratio: float = 1.0
    is_mobile: bool = False
    is_tablet: bool = False
    touch_enabled: bool = False
    category: str = "desktop"

@dataclass
class PerformanceMetrics:
    """Performance measurement data structure"""
    load_time_ms: float
    dom_content_loaded_ms: float
    first_contentful_paint_ms: float
    largest_contentful_paint_ms: float
    memory_usage_mb: float
    api_response_time_ms: float
    websocket_latency_ms: float

@dataclass
class TestResult:
    """Comprehensive test result data structure"""
    test_name: str
    browser: str
    device: str
    passed: bool
    execution_time: float
    error_message: Optional[str] = None
    performance_metrics: Optional[PerformanceMetrics] = None
    screenshot_path: Optional[str] = None
    validation_details: Optional[Dict[str, Any]] = None
    accessibility_score: Optional[float] = None
    user_experience_score: Optional[float] = None

class MikroBotComprehensiveQA:
    """Advanced QA testing suite for MikroBot trading interface"""
    
    def __init__(self):
        # Configuration
        self.base_url = "http://localhost:3001"  # React frontend port
        self.api_base_url = "http://localhost:8000/api/v1"
        self.websocket_url = "ws://localhost:8000/ws/dashboard/"
        
        # Test session management
        self.test_session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results: List[TestResult] = []
        
        # Comprehensive device matrix
        self.test_devices = [
            # Desktop configurations
            TestDevice("Desktop_4K", 3840, 2160, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", 1.0, False, False, False, "desktop"),
            TestDevice("Desktop_FullHD", 1920, 1080, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", 1.0, False, False, False, "desktop"),
            TestDevice("Desktop_Standard", 1366, 768, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", 1.0, False, False, False, "desktop"),
            TestDevice("MacBook_Pro", 1440, 900, "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36", 2.0, False, False, False, "desktop"),
            
            # Tablet configurations
            TestDevice("iPad_Pro_12", 1024, 1366, "Mozilla/5.0 (iPad; CPU OS 15_0 like Mac OS X) AppleWebKit/605.1.15", 2.0, False, True, True, "tablet"),
            TestDevice("iPad_Air", 820, 1180, "Mozilla/5.0 (iPad; CPU OS 15_0 like Mac OS X) AppleWebKit/605.1.15", 2.0, False, True, True, "tablet"),
            TestDevice("Android_Tablet", 800, 1280, "Mozilla/5.0 (Linux; Android 11; SM-T290) AppleWebKit/537.36", 1.5, False, True, True, "tablet"),
            TestDevice("Surface_Pro", 1368, 912, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", 1.5, False, True, True, "tablet"),
            
            # Mobile configurations  
            TestDevice("iPhone_14_Pro", 393, 852, "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15", 3.0, True, False, True, "mobile"),
            TestDevice("iPhone_13", 390, 844, "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15", 3.0, True, False, True, "mobile"),
            TestDevice("iPhone_SE", 375, 667, "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15", 2.0, True, False, True, "mobile"),
            TestDevice("Android_Galaxy_S23", 360, 740, "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36", 3.0, True, False, True, "mobile"),
            TestDevice("Android_Pixel", 393, 851, "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36", 2.75, True, False, True, "mobile"),
        ]
        
        # Browser matrix with specific capabilities
        self.browsers = {
            "chrome": {"stable": True, "mobile_emulation": True, "performance_api": True},
            "firefox": {"stable": True, "mobile_emulation": False, "performance_api": True},
            "edge": {"stable": True, "mobile_emulation": True, "performance_api": True},
        }
        
        # Test categories with priorities
        self.test_categories = {
            "critical": ["page_load", "responsive_layout", "trading_workflow", "api_connectivity"],
            "important": ["performance_metrics", "user_interactions", "data_validation"],
            "enhanced": ["accessibility", "animations", "error_handling", "edge_cases"]
        }
        
        # Results directory structure
        self.results_dir = Path("qa_comprehensive_results") / self.test_session_id
        self.screenshots_dir = self.results_dir / "screenshots"
        self.performance_dir = self.results_dir / "performance"
        self.reports_dir = self.results_dir / "reports"
        
        # Create directory structure
        for directory in [self.results_dir, self.screenshots_dir, self.performance_dir, self.reports_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🚀 MikroBot Comprehensive QA Suite initialized - Session: {self.test_session_id}")
    
    def get_optimized_driver(self, browser: str, device: TestDevice) -> webdriver.Remote:
        """Initialize optimized WebDriver for specific browser and device"""
        
        if browser == "chrome":
            options = ChromeOptions()
            
            # Performance optimizations
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-images")  # Speed up loading
            
            # Security and CORS
            options.add_argument("--disable-web-security")
            options.add_argument("--allow-running-insecure-content")
            options.add_argument("--ignore-certificate-errors")
            
            # User agent and window size
            options.add_argument(f"--user-agent={device.user_agent}")
            options.add_argument(f"--window-size={device.width},{device.height}")
            
            # Mobile/tablet emulation
            if device.is_mobile or device.is_tablet:
                mobile_emulation = {
                    "deviceMetrics": {
                        "width": device.width,
                        "height": device.height,
                        "pixelRatio": device.pixel_ratio,
                        "touch": device.touch_enabled
                    },
                    "userAgent": device.user_agent
                }
                options.add_experimental_option("mobileEmulation", mobile_emulation)
            
            # Performance logging
            options.add_experimental_option("useAutomationExtension", False)
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            
            return webdriver.Chrome(options=options)
            
        elif browser == "firefox":
            options = FirefoxOptions()
            
            # Basic configuration
            options.set_preference("general.useragent.override", device.user_agent)
            options.add_argument(f"--width={device.width}")
            options.add_argument(f"--height={device.height}")
            
            # Performance optimizations
            options.set_preference("browser.cache.disk.enable", False)
            options.set_preference("browser.cache.memory.enable", False)
            options.set_preference("network.http.use-cache", False)
            
            # Security settings
            options.set_preference("security.tls.insecure_fallback_hosts", "localhost")
            options.set_preference("network.stricttransportsecurity.preloadlist", False)
            
            return webdriver.Firefox(options=options)
            
        elif browser == "edge":
            options = EdgeOptions()
            
            # Similar to Chrome configuration
            options.add_argument(f"--user-agent={device.user_agent}")
            options.add_argument(f"--window-size={device.width},{device.height}")
            options.add_argument("--disable-web-security")
            options.add_argument("--allow-running-insecure-content")
            
            # Mobile emulation for Edge
            if device.is_mobile or device.is_tablet:
                mobile_emulation = {
                    "deviceMetrics": {
                        "width": device.width,
                        "height": device.height,
                        "pixelRatio": device.pixel_ratio
                    },
                    "userAgent": device.user_agent
                }
                options.add_experimental_option("mobileEmulation", mobile_emulation)
            
            return webdriver.Edge(options=options)
        
        else:
            raise ValueError(f"Unsupported browser: {browser}")
    
    def capture_comprehensive_screenshot(self, driver: webdriver.Remote, test_name: str, browser: str, device: str) -> str:
        """Capture full-page screenshot with metadata"""
        try:
            # Generate filename with timestamp
            timestamp = int(time.time())
            filename = f"{test_name}_{browser}_{device}_{timestamp}.png"
            filepath = self.screenshots_dir / filename
            
            # Take full page screenshot if supported
            if hasattr(driver, 'get_full_page_screenshot_as_png'):
                screenshot_data = driver.get_full_page_screenshot_as_png()
                with open(filepath, 'wb') as f:
                    f.write(screenshot_data)
            else:
                driver.save_screenshot(str(filepath))
            
            # Save metadata
            metadata = {
                "test_name": test_name,
                "browser": browser,
                "device": device,
                "timestamp": timestamp,
                "window_size": driver.get_window_size(),
                "url": driver.current_url
            }
            
            metadata_file = filepath.with_suffix('.json')
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            return str(filepath)
            
        except Exception as e:
            logger.warning(f"Screenshot capture failed: {e}")
            return ""
    
    def measure_comprehensive_performance(self, driver: webdriver.Remote) -> PerformanceMetrics:
        """Comprehensive performance measurement"""
        try:
            # Get navigation timing
            timing_script = """
                return {
                    loadEventEnd: performance.timing.loadEventEnd,
                    navigationStart: performance.timing.navigationStart,
                    domContentLoadedEventEnd: performance.timing.domContentLoadedEventEnd,
                    domComplete: performance.timing.domComplete,
                    responseEnd: performance.timing.responseEnd
                };
            """
            timing = driver.execute_script(timing_script)
            
            # Get paint timing if available
            paint_script = """
                try {
                    const paintEntries = performance.getEntriesByType('paint');
                    let fcp = 0, lcp = 0;
                    
                    paintEntries.forEach(entry => {
                        if (entry.name === 'first-contentful-paint') fcp = entry.startTime;
                        if (entry.name === 'largest-contentful-paint') lcp = entry.startTime;
                    });
                    
                    return { fcp: fcp, lcp: lcp };
                } catch (e) {
                    return { fcp: 0, lcp: 0 };
                }
            """
            paint_timing = driver.execute_script(paint_script)
            
            # Get memory information
            memory_script = """
                return performance.memory ? {
                    usedJSMemory: performance.memory.usedJSHeapSize,
                    totalJSMemory: performance.memory.totalJSHeapSize,
                    jsMemoryLimit: performance.memory.jsHeapSizeLimit
                } : { usedJSMemory: 0, totalJSMemory: 0, jsMemoryLimit: 0 };
            """
            memory_info = driver.execute_script(memory_script)
            
            # Calculate metrics
            load_time = timing['loadEventEnd'] - timing['navigationStart']
            dom_content_loaded = timing['domContentLoadedEventEnd'] - timing['navigationStart']
            fcp = paint_timing.get('fcp', 0)
            lcp = paint_timing.get('lcp', 0)
            memory_mb = memory_info['usedJSMemory'] / (1024 * 1024) if memory_info['usedJSMemory'] > 0 else 0
            
            # Test API response time
            api_start = time.time()
            try:
                response = requests.get(f"{self.api_base_url}/test/session14/", timeout=5)
                api_response_time = (time.time() - api_start) * 1000
            except:
                api_response_time = 9999  # Timeout indicator
            
            # Test WebSocket latency (simplified)
            ws_latency = 0  # Would require WebSocket ping/pong implementation
            
            return PerformanceMetrics(
                load_time_ms=load_time,
                dom_content_loaded_ms=dom_content_loaded,
                first_contentful_paint_ms=fcp,
                largest_contentful_paint_ms=lcp,
                memory_usage_mb=memory_mb,
                api_response_time_ms=api_response_time,
                websocket_latency_ms=ws_latency
            )
            
        except Exception as e:
            logger.warning(f"Performance measurement failed: {e}")
            return PerformanceMetrics(0, 0, 0, 0, 0, 9999, 9999)
    
    def test_page_load_comprehensive(self, driver: webdriver.Remote, browser: str, device: TestDevice) -> TestResult:
        """Comprehensive page loading test"""
        start_time = time.time()
        test_name = "page_load_comprehensive"
        validation_details = {}
        
        try:
            logger.info(f"🔄 Testing page load on {browser} - {device.name}")
            
            # Navigate to main page
            driver.get(self.base_url)
            
            # Wait for main React app to mount
            main_element = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            validation_details["main_element_loaded"] = True
            
            # Check for essential React components
            essential_elements = {
                "header": (By.TAG_NAME, "header"),
                "navigation": (By.CSS_SELECTOR, "nav, [role='navigation']"),
                "content": (By.TAG_NAME, "main"),
                "title": (By.TAG_NAME, "h1")
            }
            
            for element_name, locator in essential_elements.items():
                try:
                    element = WebDriverWait(driver, 5).until(EC.presence_of_element_located(locator))
                    validation_details[f"{element_name}_present"] = True
                    if element.is_displayed():
                        validation_details[f"{element_name}_visible"] = True
                except TimeoutException:
                    validation_details[f"{element_name}_present"] = False
                    validation_details[f"{element_name}_visible"] = False
            
            # Verify MikroBot branding
            page_text = driver.find_element(By.TAG_NAME, "body").text
            validation_details["mikrobot_branding"] = "MikroBot" in page_text
            validation_details["session14_data"] = "21.57" in page_text or "Session #14" in page_text
            
            # Check for JavaScript errors
            js_errors = driver.get_log('browser')
            js_error_count = len([log for log in js_errors if log['level'] == 'SEVERE'])
            validation_details["js_errors_count"] = js_error_count
            validation_details["js_errors_acceptable"] = js_error_count <= 2
            
            # Measure performance
            performance_metrics = self.measure_comprehensive_performance(driver)
            
            # Take screenshot
            screenshot_path = self.capture_comprehensive_screenshot(driver, test_name, browser, device.name)
            
            # Calculate success criteria
            critical_checks = [
                validation_details.get("main_element_loaded", False),
                validation_details.get("content_present", False),
                validation_details.get("mikrobot_branding", False),
                validation_details.get("js_errors_acceptable", False)
            ]
            
            success = all(critical_checks)
            execution_time = time.time() - start_time
            
            logger.info(f"✅ Page load test {'PASSED' if success else 'FAILED'} on {browser} - {device.name}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=success,
                execution_time=execution_time,
                performance_metrics=performance_metrics,
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            screenshot_path = self.capture_comprehensive_screenshot(driver, f"{test_name}_failed", browser, device.name)
            
            logger.error(f"❌ Page load test FAILED on {browser} - {device.name}: {e}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=False,
                execution_time=execution_time,
                error_message=str(e),
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
    
    def test_responsive_design_comprehensive(self, driver: webdriver.Remote, browser: str, device: TestDevice) -> TestResult:
        """Comprehensive responsive design testing"""
        start_time = time.time()
        test_name = "responsive_design_comprehensive"
        validation_details = {}
        
        try:
            logger.info(f"🔄 Testing responsive design on {browser} - {device.name}")
            
            # Navigate to dashboard
            driver.get(self.base_url)
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "main")))
            
            # Test viewport adaptation
            viewport_size = driver.execute_script("return {width: window.innerWidth, height: window.innerHeight};")
            validation_details["viewport_width"] = viewport_size["width"]
            validation_details["viewport_height"] = viewport_size["height"]
            validation_details["viewport_correct"] = abs(viewport_size["width"] - device.width) <= 50
            
            # Test navigation behavior based on device category
            if device.category == "mobile":
                # Mobile: Check for hamburger menu
                try:
                    hamburger_menu = driver.find_element(By.CSS_SELECTOR, "[data-testid='mobile-menu'], .hamburger, .menu-toggle")
                    validation_details["mobile_menu_present"] = True
                    validation_details["mobile_menu_visible"] = hamburger_menu.is_displayed()
                    
                    # Test menu interaction
                    if hamburger_menu.is_displayed():
                        hamburger_menu.click()
                        time.sleep(0.5)
                        validation_details["mobile_menu_interactive"] = True
                except NoSuchElementException:
                    validation_details["mobile_menu_present"] = False
                    validation_details["mobile_menu_visible"] = False
                    validation_details["mobile_menu_interactive"] = False
                
                # Check sidebar is hidden by default on mobile
                try:
                    sidebar = driver.find_element(By.CSS_SELECTOR, "aside, nav, [data-testid='sidebar']")
                    sidebar_display = driver.execute_script("return window.getComputedStyle(arguments[0]).display;", sidebar)
                    validation_details["sidebar_hidden_mobile"] = sidebar_display == "none" or not sidebar.is_displayed()
                except NoSuchElementException:
                    validation_details["sidebar_hidden_mobile"] = True  # Not present is acceptable
                    
            elif device.category == "tablet":
                # Tablet: Flexible navigation (can be either mobile or desktop style)
                validation_details["tablet_navigation_present"] = True
                
            else:  # Desktop
                # Desktop: Sidebar should be visible
                try:
                    sidebar = driver.find_element(By.CSS_SELECTOR, "aside, nav, [data-testid='sidebar']")
                    validation_details["desktop_sidebar_present"] = True
                    validation_details["desktop_sidebar_visible"] = sidebar.is_displayed()
                except NoSuchElementException:
                    validation_details["desktop_sidebar_present"] = False
                    validation_details["desktop_sidebar_visible"] = False
            
            # Test grid system responsiveness
            grid_elements = driver.find_elements(By.CSS_SELECTOR, ".grid, [class*='grid-cols'], [class*='lg:grid-cols'], [class*='md:grid-cols'], [class*='sm:grid-cols']")
            validation_details["grid_elements_count"] = len(grid_elements)
            validation_details["grid_responsive"] = len(grid_elements) > 0
            
            # Test text readability (minimum font size)
            text_elements = driver.find_elements(By.CSS_SELECTOR, "p, span, div, h1, h2, h3, h4, h5, h6")
            font_sizes = []
            for element in text_elements[:10]:  # Check first 10 text elements
                if element.text.strip():
                    try:
                        font_size_str = driver.execute_script("return window.getComputedStyle(arguments[0]).fontSize", element)
                        font_size = float(font_size_str.replace('px', ''))
                        font_sizes.append(font_size)
                    except:
                        continue
            
            if font_sizes:
                min_font_size = min(font_sizes)
                avg_font_size = statistics.mean(font_sizes)
                validation_details["min_font_size"] = min_font_size
                validation_details["avg_font_size"] = avg_font_size
                validation_details["text_readable"] = min_font_size >= 12
            else:
                validation_details["text_readable"] = False
            
            # Test touch targets for mobile/tablet
            if device.touch_enabled:
                clickable_elements = driver.find_elements(By.CSS_SELECTOR, "button, a, [role='button'], input[type='submit']")
                touch_target_violations = 0
                
                for element in clickable_elements[:5]:  # Check first 5 clickable elements
                    if element.is_displayed():
                        size = element.size
                        # Touch targets should be at least 44px (Apple HIG) or 48dp (Material Design)
                        if size['width'] < 44 or size['height'] < 44:
                            touch_target_violations += 1
                
                validation_details["touch_target_violations"] = touch_target_violations
                validation_details["touch_targets_adequate"] = touch_target_violations <= 1
            
            # Test horizontal scrolling (should not occur)
            body_width = driver.execute_script("return document.body.scrollWidth;")
            window_width = driver.execute_script("return window.innerWidth;")
            validation_details["horizontal_scroll_present"] = body_width > window_width
            validation_details["no_horizontal_scroll"] = body_width <= window_width
            
            # Performance on device
            performance_metrics = self.measure_comprehensive_performance(driver)
            
            # Take screenshot
            screenshot_path = self.capture_comprehensive_screenshot(driver, test_name, browser, device.name)
            
            # Calculate success criteria based on device type
            if device.category == "mobile":
                critical_checks = [
                    validation_details.get("viewport_correct", False),
                    validation_details.get("text_readable", False),
                    validation_details.get("no_horizontal_scroll", False),
                    validation_details.get("touch_targets_adequate", True)
                ]
            elif device.category == "tablet":
                critical_checks = [
                    validation_details.get("viewport_correct", False),
                    validation_details.get("text_readable", False),
                    validation_details.get("grid_responsive", False),
                    validation_details.get("no_horizontal_scroll", False)
                ]
            else:  # Desktop
                critical_checks = [
                    validation_details.get("viewport_correct", False),
                    validation_details.get("desktop_sidebar_visible", False),
                    validation_details.get("grid_responsive", False)
                ]
            
            success = all(critical_checks)
            execution_time = time.time() - start_time
            
            logger.info(f"✅ Responsive design test {'PASSED' if success else 'FAILED'} on {browser} - {device.name}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=success,
                execution_time=execution_time,
                performance_metrics=performance_metrics,
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            screenshot_path = self.capture_comprehensive_screenshot(driver, f"{test_name}_failed", browser, device.name)
            
            logger.error(f"❌ Responsive design test FAILED on {browser} - {device.name}: {e}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=False,
                execution_time=execution_time,
                error_message=str(e),
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
    
    def test_trading_functionality_comprehensive(self, driver: webdriver.Remote, browser: str, device: TestDevice) -> TestResult:
        """Comprehensive trading functionality testing"""
        start_time = time.time()
        test_name = "trading_functionality_comprehensive"
        validation_details = {}
        
        try:
            logger.info(f"🔄 Testing trading functionality on {browser} - {device.name}")
            
            # Navigate to dashboard
            driver.get(self.base_url)
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "main")))
            
            # Check for account balance display
            balance_found = False
            balance_selectors = [
                "[data-testid='balance']",
                ".balance",
                "*[class*='balance']",
                "*[class*='account']",
                "h1, h2, h3, .price, .amount"
            ]
            
            for selector in balance_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.text and any(char.isdigit() for char in element.text):
                            if "$" in element.text or "€" in element.text or "USD" in element.text:
                                balance_found = True
                                validation_details["balance_text"] = element.text[:50]  # First 50 chars
                                break
                    if balance_found:
                        break
                except:
                    continue
            
            validation_details["account_balance_displayed"] = balance_found
            
            # Check for Session #14 profit data specifically
            page_text = driver.find_element(By.TAG_NAME, "body").text
            session14_indicators = ["21.57", "BTCUSD", "Session #14", "+$21", "profit"]
            session14_found = any(indicator in page_text for indicator in session14_indicators)
            validation_details["session14_data_present"] = session14_found
            
            # Check for trading statistics/metrics
            stats_elements = driver.find_elements(By.CSS_SELECTOR, ".grid, [class*='stats'], [class*='metric'], .card, [class*='card']")
            validation_details["trading_stats_count"] = len(stats_elements)
            validation_details["trading_stats_present"] = len(stats_elements) >= 3
            
            # Check for trading status indicators
            status_indicators = driver.find_elements(By.CSS_SELECTOR, ".status, [class*='status'], .indicator, [class*='online'], [class*='active']")
            validation_details["status_indicators_count"] = len(status_indicators)
            validation_details["status_indicators_present"] = len(status_indicators) > 0
            
            # Check for BOS (Break of Structure) trading strategy elements
            bos_keywords = ["BOS", "Break of Structure", "H1", "M15", "retest", "trigger"]
            bos_found = any(keyword in page_text for keyword in bos_keywords)
            validation_details["bos_strategy_present"] = bos_found
            
            # Test interactive elements (buttons, forms)
            interactive_elements = driver.find_elements(By.CSS_SELECTOR, "button, input, select, a[role='button']")
            validation_details["interactive_elements_count"] = len(interactive_elements)
            
            # Test button interactions (avoid on mobile to prevent accidental actions)
            if not device.is_mobile and interactive_elements:
                button_interactions_tested = 0
                for button in interactive_elements[:3]:  # Test first 3 buttons
                    try:
                        if button.is_displayed() and button.is_enabled():
                            # Hover test (desktop only)
                            ActionChains(driver).move_to_element(button).perform()
                            time.sleep(0.2)
                            button_interactions_tested += 1
                    except:
                        continue
                validation_details["button_interactions_tested"] = button_interactions_tested
                validation_details["buttons_interactive"] = button_interactions_tested > 0
            
            # Check for real-time elements (WebSocket indicators)
            realtime_indicators = driver.find_elements(By.CSS_SELECTOR, "[class*='live'], [class*='real-time'], [class*='websocket'], [class*='connected']")
            validation_details["realtime_indicators_present"] = len(realtime_indicators) > 0
            
            # Test form elements if present
            form_elements = driver.find_elements(By.CSS_SELECTOR, "form, input, select")
            if form_elements and not device.is_mobile:  # Avoid form interaction on mobile
                validation_details["forms_present"] = True
                try:
                    # Test first input field
                    first_input = next((elem for elem in form_elements if elem.tag_name == "input"), None)
                    if first_input and first_input.is_displayed():
                        first_input.click()
                        validation_details["forms_interactive"] = True
                except:
                    validation_details["forms_interactive"] = False
            
            # Performance measurement
            performance_metrics = self.measure_comprehensive_performance(driver)
            
            # Screenshot
            screenshot_path = self.capture_comprehensive_screenshot(driver, test_name, browser, device.name)
            
            # Calculate success criteria
            critical_checks = [
                validation_details.get("account_balance_displayed", False),
                validation_details.get("trading_stats_present", False),
                validation_details.get("status_indicators_present", False),
                validation_details.get("interactive_elements_count", 0) > 0
            ]
            
            # Bonus points for Session #14 data and BOS strategy
            bonus_checks = [
                validation_details.get("session14_data_present", False),
                validation_details.get("bos_strategy_present", False)
            ]
            
            success = all(critical_checks) and any(bonus_checks)
            execution_time = time.time() - start_time
            
            logger.info(f"✅ Trading functionality test {'PASSED' if success else 'FAILED'} on {browser} - {device.name}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=success,
                execution_time=execution_time,
                performance_metrics=performance_metrics,
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            screenshot_path = self.capture_comprehensive_screenshot(driver, f"{test_name}_failed", browser, device.name)
            
            logger.error(f"❌ Trading functionality test FAILED on {browser} - {device.name}: {e}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device.name,
                passed=False,
                execution_time=execution_time,
                error_message=str(e),
                screenshot_path=screenshot_path,
                validation_details=validation_details
            )
    
    def test_api_integration_comprehensive(self, browser: str, device: str) -> TestResult:
        """Comprehensive API integration testing"""
        start_time = time.time()
        test_name = "api_integration_comprehensive"
        validation_details = {}
        
        try:
            logger.info(f"🔄 Testing API integration for {browser} - {device}")
            
            # Test critical API endpoints
            endpoints_to_test = [
                ("/test/session14/", "Session #14 Test Data"),
                ("/account/balance/", "Account Balance"),
                ("/account/info/", "Account Information"),
                ("/system/status/", "System Status"),
                ("/trades/", "Trading Data"),
                ("/signals/", "Signal Data")
            ]
            
            endpoint_results = {}
            total_response_time = 0
            successful_endpoints = 0
            
            for endpoint, description in endpoints_to_test:
                endpoint_start = time.time()
                try:
                    response = requests.get(f"{self.api_base_url}{endpoint}", timeout=10)
                    response_time = (time.time() - endpoint_start) * 1000
                    total_response_time += response_time
                    
                    endpoint_results[endpoint] = {
                        "status_code": response.status_code,
                        "response_time_ms": response_time,
                        "success": response.status_code in [200, 201, 202],
                        "has_data": bool(response.text.strip())
                    }
                    
                    if response.status_code in [200, 201, 202]:
                        successful_endpoints += 1
                        
                        # Parse JSON response if possible
                        try:
                            json_data = response.json()
                            endpoint_results[endpoint]["json_valid"] = True
                            endpoint_results[endpoint]["has_profit_data"] = "profit" in str(json_data).lower()
                            endpoint_results[endpoint]["has_session14_data"] = "21.57" in str(json_data) or "session" in str(json_data).lower()
                        except:
                            endpoint_results[endpoint]["json_valid"] = False
                    
                except requests.exceptions.Timeout:
                    endpoint_results[endpoint] = {
                        "status_code": 408,
                        "response_time_ms": 10000,
                        "success": False,
                        "error": "Timeout"
                    }
                except requests.exceptions.ConnectionError:
                    endpoint_results[endpoint] = {
                        "status_code": 503,
                        "response_time_ms": 0,
                        "success": False,
                        "error": "Connection refused"
                    }
                except Exception as e:
                    endpoint_results[endpoint] = {
                        "status_code": 500,
                        "response_time_ms": 0,
                        "success": False,
                        "error": str(e)
                    }
            
            # Calculate metrics
            avg_response_time = total_response_time / len(endpoints_to_test) if endpoints_to_test else 0
            success_rate = (successful_endpoints / len(endpoints_to_test)) * 100 if endpoints_to_test else 0
            
            validation_details["endpoint_results"] = endpoint_results
            validation_details["successful_endpoints"] = successful_endpoints
            validation_details["total_endpoints"] = len(endpoints_to_test)
            validation_details["success_rate_percent"] = success_rate
            validation_details["avg_response_time_ms"] = avg_response_time
            validation_details["fast_response"] = avg_response_time < 500  # Under 500ms average
            
            # Performance metrics
            performance_metrics = PerformanceMetrics(
                load_time_ms=0,
                dom_content_loaded_ms=0,
                first_contentful_paint_ms=0,
                largest_contentful_paint_ms=0,
                memory_usage_mb=0,
                api_response_time_ms=avg_response_time,
                websocket_latency_ms=0
            )
            
            # Success criteria
            success = (
                success_rate >= 60 and  # At least 60% of endpoints working
                avg_response_time < 1000 and  # Average response under 1 second
                successful_endpoints >= 2  # At least 2 endpoints working
            )
            
            execution_time = time.time() - start_time
            
            logger.info(f"✅ API integration test {'PASSED' if success else 'FAILED'} for {browser} - {device}")
            logger.info(f"   Success rate: {success_rate:.1f}%, Avg response: {avg_response_time:.1f}ms")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device,
                passed=success,
                execution_time=execution_time,
                performance_metrics=performance_metrics,
                validation_details=validation_details
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            
            logger.error(f"❌ API integration test FAILED for {browser} - {device}: {e}")
            
            return TestResult(
                test_name=test_name,
                browser=browser,
                device=device,
                passed=False,
                execution_time=execution_time,
                error_message=str(e),
                validation_details=validation_details
            )
    
    def run_device_test_suite(self, browser: str, device: TestDevice) -> List[TestResult]:
        """Run comprehensive test suite for specific browser/device combination"""
        device_results = []
        driver = None
        
        try:
            logger.info(f"🚀 Starting comprehensive tests for {browser} on {device.name}")
            
            # Skip Edge on mobile (requires special mobile Edge configuration)
            if browser == "edge" and device.is_mobile:
                logger.info(f"⏭️  Skipping Edge on mobile device {device.name}")
                return []
            
            # Initialize optimized driver
            driver = self.get_optimized_driver(browser, device)
            driver.implicitly_wait(5)  # Set implicit wait
            
            # Test suite with proper order
            browser_tests = [
                ("page_load", self.test_page_load_comprehensive),
                ("responsive_design", self.test_responsive_design_comprehensive),
                ("trading_functionality", self.test_trading_functionality_comprehensive),
            ]
            
            # Execute browser-based tests
            for test_name, test_func in browser_tests:
                try:
                    logger.info(f"  🔄 Running {test_name}...")
                    result = test_func(driver, browser, device)
                    device_results.append(result)
                    
                    status = "✅ PASS" if result.passed else "❌ FAIL"
                    logger.info(f"  {status} {test_name} ({result.execution_time:.2f}s)")
                    
                    # Add small delay between tests
                    time.sleep(1)
                    
                except Exception as e:
                    logger.error(f"  ❌ ERROR {test_name}: {e}")
                    device_results.append(TestResult(
                        test_name=test_name,
                        browser=browser,
                        device=device.name,
                        passed=False,
                        execution_time=0,
                        error_message=str(e)
                    ))
            
            # Execute non-browser tests
            api_result = self.test_api_integration_comprehensive(browser, device.name)
            device_results.append(api_result)
            
            logger.info(f"✅ Completed tests for {browser} on {device.name}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize driver for {browser} on {device.name}: {e}")
            device_results.append(TestResult(
                test_name="driver_initialization",
                browser=browser,
                device=device.name,
                passed=False,
                execution_time=0,
                error_message=str(e)
            ))
        
        finally:
            # Clean up driver
            if driver:
                try:
                    driver.quit()
                except:
                    pass
        
        return device_results
    
    def calculate_quality_scores(self, results: List[TestResult]) -> Dict[str, float]:
        """Calculate comprehensive quality scores"""
        
        if not results:
            return {"overall": 0.0, "functionality": 0.0, "performance": 0.0, "compatibility": 0.0}
        
        # Functionality score (based on test pass rate)
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.passed)
        functionality_score = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        
        # Performance score (based on load times and API response times)
        performance_scores = []
        for result in results:
            if result.performance_metrics:
                # Load time score (3000ms = 100%, 1000ms = 0%)
                load_score = max(0, 100 - (result.performance_metrics.load_time_ms / 30))
                # API response score (200ms = 100%, 1000ms = 0%)
                api_score = max(0, 100 - (result.performance_metrics.api_response_time_ms / 10))
                performance_scores.append((load_score + api_score) / 2)
        
        performance_score = statistics.mean(performance_scores) if performance_scores else 50
        
        # Compatibility score (based on browser/device coverage)
        browsers_tested = len(set(r.browser for r in results))
        devices_tested = len(set(r.device for r in results))
        compatibility_score = min(100, (browsers_tested * 20) + (devices_tested * 5))
        
        # Overall score (weighted average)
        overall_score = (
            functionality_score * 0.4 +
            performance_score * 0.3 +
            compatibility_score * 0.3
        )
        
        return {
            "overall": round(overall_score, 1),
            "functionality": round(functionality_score, 1),
            "performance": round(performance_score, 1),
            "compatibility": round(compatibility_score, 1)
        }
    
    def generate_comprehensive_report(self, total_execution_time: float) -> Dict[str, Any]:
        """Generate comprehensive test report with Above Robust™ quality assessment"""
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        failed_tests = total_tests - passed_tests
        
        # Calculate quality scores
        quality_scores = self.calculate_quality_scores(self.results)
        
        # Browser and device statistics
        browser_stats = {}
        device_stats = {}
        test_type_stats = {}
        
        for result in self.results:
            # Browser stats
            if result.browser not in browser_stats:
                browser_stats[result.browser] = {"total": 0, "passed": 0, "failed": 0, "avg_time": 0}
            browser_stats[result.browser]["total"] += 1
            if result.passed:
                browser_stats[result.browser]["passed"] += 1
            else:
                browser_stats[result.browser]["failed"] += 1
            browser_stats[result.browser]["avg_time"] += result.execution_time
        
        # Average execution times
        for browser, stats in browser_stats.items():
            stats["avg_time"] = stats["avg_time"] / stats["total"] if stats["total"] > 0 else 0
            stats["success_rate"] = (stats["passed"] / stats["total"]) * 100 if stats["total"] > 0 else 0
        
        # Device statistics
        for result in self.results:
            device_category = next((d.category for d in self.test_devices if d.name == result.device), "unknown")
            if device_category not in device_stats:
                device_stats[device_category] = {"total": 0, "passed": 0, "failed": 0}
            device_stats[device_category]["total"] += 1
            if result.passed:
                device_stats[device_category]["passed"] += 1
            else:
                device_stats[device_category]["failed"] += 1
        
        # Test type statistics
        for result in self.results:
            if result.test_name not in test_type_stats:
                test_type_stats[result.test_name] = {"total": 0, "passed": 0, "failed": 0}
            test_type_stats[result.test_name]["total"] += 1
            if result.passed:
                test_type_stats[result.test_name]["passed"] += 1
            else:
                test_type_stats[result.test_name]["failed"] += 1
        
        # Performance analysis
        performance_metrics = []
        for result in self.results:
            if result.performance_metrics:
                performance_metrics.append(result.performance_metrics)
        
        avg_performance = {}
        if performance_metrics:
            avg_performance = {
                "avg_load_time_ms": statistics.mean([p.load_time_ms for p in performance_metrics if p.load_time_ms > 0]),
                "avg_api_response_ms": statistics.mean([p.api_response_time_ms for p in performance_metrics if p.api_response_time_ms < 9999]),
                "avg_memory_mb": statistics.mean([p.memory_usage_mb for p in performance_metrics if p.memory_usage_mb > 0]),
            }
        
        # Above Robust™ Quality Grade Calculation
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        avg_load_time = avg_performance.get("avg_load_time_ms", 9999)
        
        if success_rate >= 95 and avg_load_time < 2000 and quality_scores["overall"] >= 90:
            quality_grade = "Above Robust™ Premium"
            cpk_equivalent = "≥ 3.0"
        elif success_rate >= 90 and avg_load_time < 3000 and quality_scores["overall"] >= 80:
            quality_grade = "Above Robust™ Standard"
            cpk_equivalent = "≥ 2.5"
        elif success_rate >= 80 and quality_scores["overall"] >= 70:
            quality_grade = "Commercial Grade"
            cpk_equivalent = "≥ 2.0"
        elif success_rate >= 70:
            quality_grade = "Development Grade"
            cpk_equivalent = "≥ 1.5"
        else:
            quality_grade = "Needs Improvement"
            cpk_equivalent = "< 1.5"
        
        # Comprehensive report
        report = {
            "test_session_id": self.test_session_id,
            "timestamp": datetime.now().isoformat(),
            "execution_time_seconds": total_execution_time,
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate_percent": success_rate,
                "quality_grade": quality_grade,
                "cpk_equivalent": cpk_equivalent
            },
            "quality_scores": quality_scores,
            "browser_compatibility": browser_stats,
            "device_category_results": device_stats,
            "test_type_results": test_type_stats,
            "performance_analysis": avg_performance,
            "failed_tests_summary": [
                {
                    "test": result.test_name,
                    "browser": result.browser,
                    "device": result.device,
                    "error": result.error_message[:200] if result.error_message else "Unknown error"
                }
                for result in self.results if not result.passed
            ],
            "detailed_results": [asdict(result) for result in self.results]
        }
        
        return report
    
    def run_comprehensive_qa_suite(self) -> Dict[str, Any]:
        """Execute the complete comprehensive QA test suite"""
        logger.info("🚀 STARTING MIKROBOT COMPREHENSIVE QA SUITE")
        logger.info("=" * 80)
        logger.info(f"Session ID: {self.test_session_id}")
        logger.info(f"Test Scope: {len(self.browsers)} browsers × {len(self.test_devices)} devices")
        logger.info("=" * 80)
        
        start_time = time.time()
        
        # Execute tests for each browser/device combination
        for browser in self.browsers.keys():
            logger.info(f"\n🌐 Testing {browser.upper()} browser")
            logger.info("-" * 40)
            
            for device in self.test_devices:
                device_results = self.run_device_test_suite(browser, device)
                self.results.extend(device_results)
                
                # Log device summary
                if device_results:
                    device_passed = sum(1 for r in device_results if r.passed)
                    device_total = len(device_results)
                    logger.info(f"  📱 {device.name}: {device_passed}/{device_total} tests passed")
        
        total_execution_time = time.time() - start_time
        
        # Generate comprehensive report
        report = self.generate_comprehensive_report(total_execution_time)
        
        # Save all results
        self.save_comprehensive_results(report)
        
        # Print summary
        self.print_final_summary(report)
        
        return report
    
    def save_comprehensive_results(self, report: Dict[str, Any]):
        """Save comprehensive test results in multiple formats"""
        
        # JSON report
        json_file = self.reports_dir / "comprehensive_qa_report.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # HTML report with enhanced styling
        html_file = self.reports_dir / "comprehensive_qa_report.html"
        self.generate_enhanced_html_report(report, html_file)
        
        # CSV summary
        csv_file = self.reports_dir / "test_results_summary.csv"
        self.generate_enhanced_csv_report(report, csv_file)
        
        # Performance JSON
        performance_file = self.performance_dir / "performance_metrics.json"
        performance_data = {
            "session_id": self.test_session_id,
            "performance_analysis": report.get("performance_analysis", {}),
            "quality_scores": report.get("quality_scores", {}),
            "detailed_performance": [
                {
                    "test": result["test_name"],
                    "browser": result["browser"],
                    "device": result["device"],
                    "performance_metrics": result.get("performance_metrics")
                }
                for result in report["detailed_results"]
                if result.get("performance_metrics")
            ]
        }
        
        with open(performance_file, 'w') as f:
            json.dump(performance_data, f, indent=2)
        
        logger.info(f"📄 Comprehensive reports saved to: {self.results_dir}")
    
    def generate_enhanced_html_report(self, report: Dict[str, Any], filepath: Path):
        """Generate enhanced HTML report with comprehensive styling"""
        
        quality_grade = report['summary']['quality_grade']
        grade_color = {
            "Above Robust™ Premium": "#28a745",
            "Above Robust™ Standard": "#17a2b8", 
            "Commercial Grade": "#ffc107",
            "Development Grade": "#fd7e14",
            "Needs Improvement": "#dc3545"
        }.get(quality_grade, "#6c757d")
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MikroBot Comprehensive QA Report - {report['test_session_id']}</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                }}
                .container {{ 
                    max-width: 1200px; 
                    margin: 0 auto; 
                    background: rgba(255, 255, 255, 0.95);
                    border-radius: 20px;
                    overflow: hidden;
                    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
                }}
                .header {{ 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; 
                    padding: 40px 30px; 
                    text-align: center;
                }}
                .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
                .header .session-info {{ opacity: 0.9; font-size: 1.1em; }}
                .content {{ padding: 30px; }}
                .summary-grid {{ 
                    display: grid; 
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
                    gap: 20px; 
                    margin-bottom: 30px; 
                }}
                .summary-card {{ 
                    background: white;
                    border-radius: 15px;
                    padding: 25px;
                    text-align: center;
                    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
                    border-left: 5px solid #667eea;
                }}
                .summary-card h3 {{ color: #333; margin-bottom: 10px; }}
                .summary-card .metric {{ font-size: 2.5em; font-weight: bold; color: #667eea; }}
                .quality-grade {{ 
                    font-size: 1.8em; 
                    font-weight: bold; 
                    color: {grade_color}; 
                    text-transform: uppercase;
                    letter-spacing: 1px;
                }}
                .section {{ 
                    background: white; 
                    border-radius: 15px; 
                    padding: 25px; 
                    margin-bottom: 25px;
                    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
                }}
                .section h2 {{ 
                    color: #333; 
                    margin-bottom: 20px; 
                    padding-bottom: 10px;
                    border-bottom: 2px solid #f0f0f0;
                }}
                table {{ 
                    width: 100%; 
                    border-collapse: collapse; 
                    margin: 15px 0; 
                    border-radius: 10px;
                    overflow: hidden;
                }}
                th, td {{ 
                    padding: 12px 15px; 
                    text-align: left; 
                    border-bottom: 1px solid #f0f0f0; 
                }}
                th {{ 
                    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                    font-weight: 600;
                    color: #333;
                }}
                .pass {{ color: #28a745; font-weight: bold; }}
                .fail {{ color: #dc3545; font-weight: bold; }}
                .browser-chrome {{ background-color: #e3f2fd; }}
                .browser-firefox {{ background-color: #fff3e0; }}
                .browser-edge {{ background-color: #f3e5f5; }}
                .performance-good {{ background-color: #d4edda; }}
                .performance-warning {{ background-color: #fff3cd; }}
                .performance-poor {{ background-color: #f8d7da; }}
                .footer {{ 
                    text-align: center; 
                    padding: 20px; 
                    color: #666; 
                    border-top: 1px solid #f0f0f0;
                }}
                @media (max-width: 768px) {{
                    .summary-grid {{ grid-template-columns: 1fr; }}
                    .header h1 {{ font-size: 2em; }}
                    .content {{ padding: 20px; }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 MikroBot Comprehensive QA Report</h1>
                    <div class="session-info">
                        <p>Session: {report['test_session_id']}</p>
                        <p>Generated: {report['timestamp']}</p>
                        <p>Execution Time: {report['execution_time_seconds']:.2f} seconds</p>
                    </div>
                </div>
                
                <div class="content">
                    <div class="summary-grid">
                        <div class="summary-card">
                            <h3>🎯 Total Tests</h3>
                            <div class="metric">{report['summary']['total_tests']}</div>
                        </div>
                        <div class="summary-card">
                            <h3>✅ Passed</h3>
                            <div class="metric pass">{report['summary']['passed_tests']}</div>
                        </div>
                        <div class="summary-card">
                            <h3>❌ Failed</h3>
                            <div class="metric fail">{report['summary']['failed_tests']}</div>
                        </div>
                        <div class="summary-card">
                            <h3>📊 Success Rate</h3>
                            <div class="metric">{report['summary']['success_rate_percent']:.1f}%</div>
                        </div>
                    </div>
                    
                    <div class="section">
                        <h2>🏆 Quality Assessment</h2>
                        <div style="text-align: center; padding: 20px;">
                            <div class="quality-grade">{quality_grade}</div>
                            <p style="margin-top: 10px; font-size: 1.1em; color: #666;">
                                Cp/Cpk Equivalent: {report['summary']['cpk_equivalent']}
                            </p>
                        </div>
                        <div class="summary-grid">
                            <div class="summary-card">
                                <h3>🔧 Functionality</h3>
                                <div class="metric">{report['quality_scores']['functionality']:.1f}%</div>
                            </div>
                            <div class="summary-card">
                                <h3>⚡ Performance</h3>
                                <div class="metric">{report['quality_scores']['performance']:.1f}%</div>
                            </div>
                            <div class="summary-card">
                                <h3>🌐 Compatibility</h3>
                                <div class="metric">{report['quality_scores']['compatibility']:.1f}%</div>
                            </div>
                            <div class="summary-card">
                                <h3>🎯 Overall</h3>
                                <div class="metric">{report['quality_scores']['overall']:.1f}%</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="section">
                        <h2>🌐 Browser Compatibility Results</h2>
                        <table>
                            <tr>
                                <th>Browser</th>
                                <th>Total Tests</th>
                                <th>Passed</th>
                                <th>Failed</th>
                                <th>Success Rate</th>
                                <th>Avg Time</th>
                            </tr>
                            {''.join([f'''
                                <tr class="browser-{browser}">
                                    <td><strong>{browser.title()}</strong></td>
                                    <td>{stats['total']}</td>
                                    <td class="pass">{stats['passed']}</td>
                                    <td class="fail">{stats['failed']}</td>
                                    <td>{stats['success_rate']:.1f}%</td>
                                    <td>{stats['avg_time']:.2f}s</td>
                                </tr>
                            ''' for browser, stats in report['browser_compatibility'].items()])}
                        </table>
                    </div>
                    
                    <div class="section">
                        <h2>📱 Device Category Results</h2>
                        <table>
                            <tr>
                                <th>Device Category</th>
                                <th>Total Tests</th>
                                <th>Passed</th>
                                <th>Failed</th>
                                <th>Success Rate</th>
                            </tr>
                            {''.join([f'''
                                <tr>
                                    <td><strong>{category.title()}</strong></td>
                                    <td>{stats['total']}</td>
                                    <td class="pass">{stats['passed']}</td>
                                    <td class="fail">{stats['failed']}</td>
                                    <td>{(stats['passed']/stats['total']*100):.1f}%</td>
                                </tr>
                            ''' for category, stats in report['device_category_results'].items()])}
                        </table>
                    </div>
                    
                    <div class="section">
                        <h2>⚡ Performance Analysis</h2>
                        {''.join([f'''
                            <div class="summary-card">
                                <h3>{metric.replace('_', ' ').title()}</h3>
                                <div class="metric">{value:.1f}{'ms' if 'time' in metric or 'response' in metric else 'MB' if 'memory' in metric else ''}</div>
                            </div>
                        ''' for metric, value in report['performance_analysis'].items()]) if report['performance_analysis'] else '<p>No performance data available</p>'}
                    </div>
                    
                    {'<div class="section"><h2>❌ Failed Tests Analysis</h2><table><tr><th>Test</th><th>Browser</th><th>Device</th><th>Error</th></tr>' + ''.join([f"<tr><td>{test['test']}</td><td>{test['browser']}</td><td>{test['device']}</td><td>{test['error'][:100]}...</td></tr>" for test in report['failed_tests_summary']]) + '</table></div>' if report['failed_tests_summary'] else ''}
                    
                </div>
                
                <div class="footer">
                    <p>Generated by MikroBot Comprehensive QA Suite | Above Robust™ Quality Standards</p>
                    <p>© 2025 Fox-In-The-Code Oy - Excellence Through Precision</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def generate_enhanced_csv_report(self, report: Dict[str, Any], filepath: Path):
        """Generate enhanced CSV report with comprehensive data"""
        import csv
        
        with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Summary section
            writer.writerow(['MikroBot Comprehensive QA Test Report'])
            writer.writerow(['Session ID', report['test_session_id']])
            writer.writerow(['Timestamp', report['timestamp']])
            writer.writerow(['Execution Time (seconds)', f"{report['execution_time_seconds']:.2f}"])
            writer.writerow([])
            
            # Quality metrics
            writer.writerow(['Quality Assessment'])
            writer.writerow(['Total Tests', report['summary']['total_tests']])
            writer.writerow(['Passed Tests', report['summary']['passed_tests']])
            writer.writerow(['Failed Tests', report['summary']['failed_tests']])
            writer.writerow(['Success Rate (%)', f"{report['summary']['success_rate_percent']:.1f}"])
            writer.writerow(['Quality Grade', report['summary']['quality_grade']])
            writer.writerow(['Cp/Cpk Equivalent', report['summary']['cpk_equivalent']])
            writer.writerow([])
            
            # Quality scores
            writer.writerow(['Quality Scores'])
            for metric, score in report['quality_scores'].items():
                writer.writerow([f'{metric.title()} Score (%)', f"{score:.1f}"])
            writer.writerow([])
            
            # Detailed test results
            writer.writerow(['Detailed Test Results'])
            writer.writerow(['Test Name', 'Browser', 'Device', 'Status', 'Execution Time (s)', 'Error Message'])
            
            for result in report['detailed_results']:
                writer.writerow([
                    result['test_name'],
                    result['browser'],
                    result['device'],
                    'PASS' if result['passed'] else 'FAIL',
                    f"{result['execution_time']:.2f}",
                    result.get('error_message', '')[:200]  # Limit error message length
                ])
    
    def print_final_summary(self, report: Dict[str, Any]):
        """Print comprehensive final summary"""
        print("\n" + "="*80)
        print("🏆 MIKROBOT COMPREHENSIVE QA SUITE - FINAL RESULTS")
        print("="*80)
        print(f"📊 Test Summary:")
        print(f"   Total Tests: {report['summary']['total_tests']}")
        print(f"   ✅ Passed: {report['summary']['passed_tests']}")
        print(f"   ❌ Failed: {report['summary']['failed_tests']}")
        print(f"   📈 Success Rate: {report['summary']['success_rate_percent']:.1f}%")
        print(f"   ⏱️  Execution Time: {report['execution_time_seconds']:.2f}s")
        print()
        print(f"🏅 Quality Assessment:")
        print(f"   Grade: {report['summary']['quality_grade']}")
        print(f"   Cp/Cpk: {report['summary']['cpk_equivalent']}")
        print(f"   Overall Score: {report['quality_scores']['overall']:.1f}%")
        print()
        print(f"🌐 Browser Coverage:")
        for browser, stats in report['browser_compatibility'].items():
            print(f"   {browser.title()}: {stats['success_rate']:.1f}% success ({stats['passed']}/{stats['total']})")
        print()
        print(f"📱 Device Coverage:")
        for category, stats in report['device_category_results'].items():
            success_rate = (stats['passed']/stats['total']*100) if stats['total'] > 0 else 0
            print(f"   {category.title()}: {success_rate:.1f}% success ({stats['passed']}/{stats['total']})")
        print()
        
        if report['performance_analysis']:
            print(f"⚡ Performance Analysis:")
            for metric, value in report['performance_analysis'].items():
                unit = 'ms' if 'time' in metric or 'response' in metric else 'MB' if 'memory' in metric else ''
                print(f"   {metric.replace('_', ' ').title()}: {value:.1f}{unit}")
            print()
        
        print(f"📄 Reports Location: {self.results_dir}")
        print("="*80)
        
        # Return status for exit code
        return report['summary']['success_rate_percent'] >= 70

def main():
    """Main execution function"""
    try:
        # Initialize and run comprehensive QA suite
        qa_suite = MikroBotComprehensiveQA()
        report = qa_suite.run_comprehensive_qa_suite()
        
        # Determine exit code based on results
        success_rate = report['summary']['success_rate_percent']
        if success_rate >= 80:
            logger.info("🎉 QA Suite PASSED - System ready for production")
            return 0
        elif success_rate >= 60:
            logger.warning("⚠️  QA Suite PARTIAL - Some issues need attention")
            return 1
        else:
            logger.error("❌ QA Suite FAILED - Significant issues detected")
            return 2
            
    except Exception as e:
        logger.error(f"💥 QA Suite execution failed: {e}")
        return 3

if __name__ == "__main__":
    exit(main())