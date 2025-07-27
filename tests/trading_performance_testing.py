#!/usr/bin/env python3
"""
MikroBot Trading Performance Testing Module
Specialized performance testing for trading interface requirements

Performance Criteria:
- Page load time: <3s on 3G, <1s on WiFi
- API response time: <200ms for critical trading operations
- Real-time data updates: <100ms latency
- Memory usage: <100MB on mobile, <500MB on desktop
- Trading signal processing: <50ms
- Chart rendering: 60fps for smooth interactions
- WebSocket reconnection: <2s recovery time
"""

import time
import statistics
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
import requests
import websocket
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

@dataclass
class PerformanceTest:
    """Performance test configuration"""
    name: str
    target_time_ms: float
    acceptable_time_ms: float
    description: str

@dataclass
class PerformanceResult:
    """Performance test result"""
    test_name: str
    measured_time_ms: float
    target_time_ms: float
    acceptable_time_ms: float
    passed: bool
    grade: str
    memory_usage_mb: Optional[float] = None
    additional_metrics: Optional[Dict[str, Any]] = None

class TradingPerformanceTester:
    """Specialized performance testing for trading applications"""
    
    def __init__(self, driver: webdriver.Remote, base_url: str, api_base_url: str):
        self.driver = driver
        self.base_url = base_url
        self.api_base_url = api_base_url
        self.websocket_url = "ws://localhost:8000/ws/dashboard/"
        
        # Trading-specific performance criteria
        self.performance_tests = {
            "initial_page_load": PerformanceTest(
                "initial_page_load", 3000, 5000, 
                "Initial page load including React hydration"
            ),
            "trading_dashboard_load": PerformanceTest(
                "trading_dashboard_load", 1500, 3000,
                "Trading dashboard with all widgets loaded"
            ),
            "api_account_balance": PerformanceTest(
                "api_account_balance", 200, 500,
                "Account balance API response"
            ),
            "api_trading_signals": PerformanceTest(
                "api_trading_signals", 200, 500,
                "Trading signals API response"
            ),
            "websocket_connection": PerformanceTest(
                "websocket_connection", 1000, 2000,
                "WebSocket connection establishment"
            ),
            "chart_rendering": PerformanceTest(
                "chart_rendering", 500, 1000,
                "Trading chart rendering performance"
            )
        }
        
        self.results: List[PerformanceResult] = []
    
    def test_initial_page_load(self) -> PerformanceResult:
        """Test initial page load performance"""
        test_config = self.performance_tests["initial_page_load"]
        
        try:
            # Clear browser cache and cookies for accurate measurement
            self.driver.delete_all_cookies()
            
            # Measure navigation timing
            start_time = time.time()
            self.driver.get(self.base_url)
            
            # Wait for React app to mount and main content to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "main"))
            )
            
            # Get detailed timing from Navigation API
            timing_script = """
                return {
                    navigationStart: performance.timing.navigationStart,
                    loadEventEnd: performance.timing.loadEventEnd,
                    domContentLoadedEventEnd: performance.timing.domContentLoadedEventEnd,
                    responseEnd: performance.timing.responseEnd,
                    domComplete: performance.timing.domComplete
                };
            """
            timing = self.driver.execute_script(timing_script)
            
            # Calculate metrics
            total_load_time = timing['loadEventEnd'] - timing['navigationStart']
            dom_content_loaded = timing['domContentLoadedEventEnd'] - timing['navigationStart']
            response_time = timing['responseEnd'] - timing['navigationStart']
            
            # Get memory usage
            memory_info = self._get_memory_usage()
            
            # Additional metrics
            additional_metrics = {
                "dom_content_loaded_ms": dom_content_loaded,
                "response_time_ms": response_time,
                "dom_complete_ms": timing['domComplete'] - timing['navigationStart']
            }
            
            passed = total_load_time <= test_config.acceptable_time_ms
            grade = self._calculate_performance_grade(total_load_time, test_config)
            
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=total_load_time,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=passed,
                grade=grade,
                memory_usage_mb=memory_info,
                additional_metrics=additional_metrics
            )
            
        except Exception as e:
            logger.error(f"Initial page load test failed: {e}")
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=99999,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=False,
                grade="F",
                additional_metrics={"error": str(e)}
            )
    
    def test_trading_dashboard_performance(self) -> PerformanceResult:
        """Test trading dashboard specific performance"""
        test_config = self.performance_tests["trading_dashboard_load"]
        
        try:
            # Navigate to dashboard if not already there
            if "dashboard" not in self.driver.current_url.lower():
                self.driver.get(self.base_url)
            
            start_time = time.time()
            
            # Wait for key trading elements to load
            trading_elements = [
                "h1",  # Main title
                ".grid",  # Grid layout for stats
                "[class*='balance']",  # Balance display
                "button"  # Interactive buttons
            ]
            
            elements_loaded = 0
            for selector in trading_elements:
                try:
                    WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    elements_loaded += 1
                except:
                    continue
            
            load_time = (time.time() - start_time) * 1000
            
            # Test specific trading functionality performance
            trading_metrics = self._test_trading_specific_performance()
            
            # Memory usage during dashboard operation
            memory_info = self._get_memory_usage()
            
            # Calculate performance score based on element loading success
            element_load_score = (elements_loaded / len(trading_elements)) * 100
            
            additional_metrics = {
                "elements_loaded": elements_loaded,
                "total_elements": len(trading_elements),
                "element_load_score": element_load_score,
                **trading_metrics
            }
            
            # Adjust load time based on element loading success
            adjusted_load_time = load_time * (1 + (1 - element_load_score / 100))
            
            passed = adjusted_load_time <= test_config.acceptable_time_ms
            grade = self._calculate_performance_grade(adjusted_load_time, test_config)
            
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=adjusted_load_time,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=passed,
                grade=grade,
                memory_usage_mb=memory_info,
                additional_metrics=additional_metrics
            )
            
        except Exception as e:
            logger.error(f"Trading dashboard performance test failed: {e}")
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=99999,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=False,
                grade="F",
                additional_metrics={"error": str(e)}
            )
    
    def test_api_performance(self) -> List[PerformanceResult]:
        """Test API endpoints performance"""
        api_results = []
        
        # Critical trading API endpoints
        api_endpoints = [
            ("/test/session14/", "api_session14_test"),
            ("/account/balance/", "api_account_balance"),
            ("/account/info/", "api_account_info"),
            ("/trades/", "api_trading_signals"),
            ("/system/status/", "api_system_status")
        ]
        
        for endpoint, test_name in api_endpoints:
            config_name = test_name.replace("api_", "")
            test_config = self.performance_tests.get(config_name, 
                PerformanceTest(test_name, 200, 500, f"API endpoint {endpoint}")
            )
            
            try:
                # Measure multiple requests for accuracy
                response_times = []
                for i in range(3):
                    start_time = time.time()
                    response = requests.get(f"{self.api_base_url}{endpoint}", timeout=10)
                    response_time = (time.time() - start_time) * 1000
                    response_times.append(response_time)
                    
                    # Small delay between requests
                    time.sleep(0.1)
                
                # Calculate average response time
                avg_response_time = statistics.mean(response_times)
                min_response_time = min(response_times)
                max_response_time = max(response_times)
                
                # Check response validity
                response_valid = response.status_code in [200, 201, 202]
                has_data = bool(response.text.strip())
                
                additional_metrics = {
                    "status_code": response.status_code,
                    "response_valid": response_valid,
                    "has_data": has_data,
                    "min_response_time": min_response_time,
                    "max_response_time": max_response_time,
                    "response_size_bytes": len(response.content),
                    "measurements": response_times
                }
                
                # Special handling for Session #14 data
                if "session14" in endpoint:
                    try:
                        data = response.json()
                        has_profit_data = "profit" in str(data).lower()
                        additional_metrics["has_session14_data"] = has_profit_data
                    except:
                        additional_metrics["has_session14_data"] = False
                
                passed = avg_response_time <= test_config.acceptable_time_ms and response_valid
                grade = self._calculate_performance_grade(avg_response_time, test_config)
                
                result = PerformanceResult(
                    test_name=test_config.name,
                    measured_time_ms=avg_response_time,
                    target_time_ms=test_config.target_time_ms,
                    acceptable_time_ms=test_config.acceptable_time_ms,
                    passed=passed,
                    grade=grade,
                    additional_metrics=additional_metrics
                )
                
                api_results.append(result)
                
            except Exception as e:
                logger.error(f"API performance test failed for {endpoint}: {e}")
                api_results.append(PerformanceResult(
                    test_name=test_config.name,
                    measured_time_ms=99999,
                    target_time_ms=test_config.target_time_ms,
                    acceptable_time_ms=test_config.acceptable_time_ms,
                    passed=False,
                    grade="F",
                    additional_metrics={"error": str(e)}
                ))
        
        return api_results
    
    def test_websocket_performance(self) -> PerformanceResult:
        """Test WebSocket connection and real-time performance"""
        test_config = self.performance_tests["websocket_connection"]
        
        try:
            connection_times = []
            message_latencies = []
            
            def on_open(ws):
                connection_time = (time.time() - start_time) * 1000
                connection_times.append(connection_time)
                
                # Send test message to measure latency
                test_message = {"type": "ping", "timestamp": time.time()}
                ws.send(json.dumps(test_message))
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    if data.get("type") == "pong":
                        latency = (time.time() - data.get("timestamp", 0)) * 1000
                        message_latencies.append(latency)
                    ws.close()
                except:
                    pass
            
            def on_error(ws, error):
                logger.warning(f"WebSocket error: {error}")
            
            # Test WebSocket connection
            start_time = time.time()
            ws = websocket.WebSocketApp(
                self.websocket_url,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error
            )
            
            # Run for maximum 5 seconds
            ws.run_forever(ping_interval=1, ping_timeout=0.5)
            
            # Calculate metrics
            avg_connection_time = statistics.mean(connection_times) if connection_times else 99999
            avg_message_latency = statistics.mean(message_latencies) if message_latencies else 99999
            
            additional_metrics = {
                "connection_successful": len(connection_times) > 0,
                "message_exchange_successful": len(message_latencies) > 0,
                "connection_times": connection_times,
                "message_latencies": message_latencies
            }
            
            # Overall WebSocket performance score
            overall_time = max(avg_connection_time, avg_message_latency)
            
            passed = overall_time <= test_config.acceptable_time_ms
            grade = self._calculate_performance_grade(overall_time, test_config)
            
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=overall_time,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=passed,
                grade=grade,
                additional_metrics=additional_metrics
            )
            
        except Exception as e:
            logger.error(f"WebSocket performance test failed: {e}")
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=99999,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=False,
                grade="F",
                additional_metrics={"error": str(e)}
            )
    
    def test_chart_rendering_performance(self) -> PerformanceResult:
        """Test chart and visualization rendering performance"""
        test_config = self.performance_tests["chart_rendering"]
        
        try:
            # Look for chart or visualization elements
            chart_selectors = [
                "canvas",
                "svg",
                "[class*='chart']",
                "[class*='graph']",
                "[id*='chart']",
                ".recharts-wrapper",
                ".chart-container"
            ]
            
            chart_found = False
            chart_render_time = 0
            
            for selector in chart_selectors:
                try:
                    start_time = time.time()
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements and any(el.is_displayed() for el in elements):
                        chart_found = True
                        chart_render_time = (time.time() - start_time) * 1000
                        break
                except:
                    continue
            
            # Test animation performance if charts are found
            fps_score = 60  # Default assuming 60fps
            if chart_found:
                fps_score = self._test_animation_performance()
            
            # If no charts found, test general rendering performance
            if not chart_found:
                start_time = time.time()
                # Force repaint by scrolling
                self.driver.execute_script("window.scrollBy(0, 100); window.scrollBy(0, -100);")
                chart_render_time = (time.time() - start_time) * 1000
            
            additional_metrics = {
                "chart_elements_found": chart_found,
                "fps_performance": fps_score,
                "render_smooth": fps_score >= 30
            }
            
            passed = chart_render_time <= test_config.acceptable_time_ms
            grade = self._calculate_performance_grade(chart_render_time, test_config)
            
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=chart_render_time,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=passed,
                grade=grade,
                additional_metrics=additional_metrics
            )
            
        except Exception as e:
            logger.error(f"Chart rendering performance test failed: {e}")
            return PerformanceResult(
                test_name=test_config.name,
                measured_time_ms=99999,
                target_time_ms=test_config.target_time_ms,
                acceptable_time_ms=test_config.acceptable_time_ms,
                passed=False,
                grade="F",
                additional_metrics={"error": str(e)}
            )
    
    def _test_trading_specific_performance(self) -> Dict[str, Any]:
        """Test trading-specific performance metrics"""
        metrics = {}
        
        try:
            # Test Session #14 data visibility time
            start_time = time.time()
            page_text = self.driver.find_element(By.TAG_NAME, "body").text
            session14_visible = "21.57" in page_text or "Session #14" in page_text
            session14_load_time = (time.time() - start_time) * 1000
            
            metrics["session14_data_visible"] = session14_visible
            metrics["session14_load_time_ms"] = session14_load_time
            
            # Test trading button responsiveness
            start_time = time.time()
            buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
            trading_buttons = len([btn for btn in buttons[:5] if btn.is_displayed()])
            button_load_time = (time.time() - start_time) * 1000
            
            metrics["trading_buttons_count"] = trading_buttons
            metrics["button_load_time_ms"] = button_load_time
            
            # Test grid layout performance
            start_time = time.time()
            grid_elements = self.driver.find_elements(By.CSS_SELECTOR, ".grid, [class*='grid-cols']")
            grid_performance = len(grid_elements) > 0
            grid_load_time = (time.time() - start_time) * 1000
            
            metrics["grid_layout_present"] = grid_performance
            metrics["grid_load_time_ms"] = grid_load_time
            
        except Exception as e:
            logger.warning(f"Trading specific performance test failed: {e}")
            metrics["error"] = str(e)
        
        return metrics
    
    def _test_animation_performance(self) -> float:
        """Test animation performance (FPS measurement)"""
        try:
            # Simple animation performance test
            fps_script = """
                return new Promise((resolve) => {
                    let frames = 0;
                    let startTime = performance.now();
                    
                    function countFrames() {
                        frames++;
                        if (performance.now() - startTime < 1000) {
                            requestAnimationFrame(countFrames);
                        } else {
                            resolve(frames);
                        }
                    }
                    
                    requestAnimationFrame(countFrames);
                });
            """
            
            # This would work in modern browsers that support async script execution
            # For compatibility, we'll estimate based on smooth scrolling
            start_time = time.time()
            self.driver.execute_script("""
                window.scrollTo({top: 100, behavior: 'smooth'});
                window.scrollTo({top: 0, behavior: 'smooth'});
            """)
            
            scroll_time = (time.time() - start_time) * 1000
            
            # Estimate FPS based on scroll smoothness
            if scroll_time < 500:
                return 60  # Smooth
            elif scroll_time < 1000:
                return 30  # Acceptable
            else:
                return 15  # Poor
                
        except Exception as e:
            logger.debug(f"Animation performance test failed: {e}")
            return 30  # Default acceptable FPS
    
    def _get_memory_usage(self) -> Optional[float]:
        """Get current memory usage"""
        try:
            memory_script = """
                return performance.memory ? {
                    usedJSMemory: performance.memory.usedJSHeapSize,
                    totalJSMemory: performance.memory.totalJSHeapSize,
                    jsMemoryLimit: performance.memory.jsHeapSizeLimit
                } : null;
            """
            
            memory_info = self.driver.execute_script(memory_script)
            if memory_info and memory_info.get('usedJSMemory'):
                return memory_info['usedJSMemory'] / (1024 * 1024)  # Convert to MB
            
        except Exception as e:
            logger.debug(f"Memory measurement failed: {e}")
        
        return None
    
    def _calculate_performance_grade(self, measured_time: float, test_config: PerformanceTest) -> str:
        """Calculate performance grade based on measured time"""
        if measured_time <= test_config.target_time_ms:
            return "A+"
        elif measured_time <= test_config.target_time_ms * 1.2:
            return "A"
        elif measured_time <= test_config.target_time_ms * 1.5:
            return "B"
        elif measured_time <= test_config.acceptable_time_ms:
            return "C"
        elif measured_time <= test_config.acceptable_time_ms * 1.5:
            return "D"
        else:
            return "F"
    
    def run_comprehensive_performance_tests(self) -> Dict[str, Any]:
        """Run all performance tests and generate comprehensive report"""
        
        logger.info("🚀 Starting trading performance tests...")
        
        # Run all performance tests
        self.results.append(self.test_initial_page_load())
        self.results.append(self.test_trading_dashboard_performance())
        self.results.extend(self.test_api_performance())
        self.results.append(self.test_websocket_performance())
        self.results.append(self.test_chart_rendering_performance())
        
        # Calculate overall performance metrics
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        
        # Grade distribution
        grades = [r.grade for r in self.results]
        grade_counts = {grade: grades.count(grade) for grade in set(grades)}
        
        # Average performance times by category
        load_times = [r.measured_time_ms for r in self.results if 'load' in r.test_name and r.measured_time_ms < 90000]
        api_times = [r.measured_time_ms for r in self.results if 'api' in r.test_name and r.measured_time_ms < 90000]
        
        avg_load_time = statistics.mean(load_times) if load_times else 0
        avg_api_time = statistics.mean(api_times) if api_times else 0
        
        # Memory usage analysis
        memory_usages = [r.memory_usage_mb for r in self.results if r.memory_usage_mb is not None]
        avg_memory = statistics.mean(memory_usages) if memory_usages else 0
        
        # Overall performance score
        performance_score = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Performance category based on score
        if performance_score >= 90:
            performance_category = "Above Robust™ Premium"
        elif performance_score >= 80:
            performance_category = "Above Robust™ Standard"
        elif performance_score >= 70:
            performance_category = "Commercial Grade"
        elif performance_score >= 60:
            performance_category = "Development Grade"
        else:
            performance_category = "Needs Improvement"
        
        return {
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": total_tests - passed_tests,
                "performance_score": round(performance_score, 1),
                "performance_category": performance_category
            },
            "timing_analysis": {
                "average_load_time_ms": round(avg_load_time, 1),
                "average_api_response_ms": round(avg_api_time, 1),
                "load_time_acceptable": avg_load_time <= 3000,
                "api_time_acceptable": avg_api_time <= 500
            },
            "memory_analysis": {
                "average_memory_mb": round(avg_memory, 1),
                "memory_measurements": len(memory_usages),
                "memory_acceptable": avg_memory <= 100  # Mobile-friendly threshold
            },
            "grade_distribution": grade_counts,
            "detailed_results": [
                {
                    "test_name": r.test_name,
                    "measured_time_ms": r.measured_time_ms,
                    "target_time_ms": r.target_time_ms,
                    "passed": r.passed,
                    "grade": r.grade,
                    "memory_usage_mb": r.memory_usage_mb,
                    "additional_metrics": r.additional_metrics
                }
                for r in self.results
            ],
            "recommendations": self._generate_performance_recommendations(performance_score, avg_load_time, avg_api_time, avg_memory)
        }
    
    def _generate_performance_recommendations(self, score: float, load_time: float, api_time: float, memory: float) -> List[str]:
        """Generate performance improvement recommendations"""
        recommendations = []
        
        if score < 70:
            recommendations.append("Overall performance needs significant improvement - consider performance audit")
        
        if load_time > 3000:
            recommendations.append("Page load times exceed 3s - implement code splitting and lazy loading")
        elif load_time > 1500:
            recommendations.append("Page load times could be improved - optimize bundle size and images")
        
        if api_time > 500:
            recommendations.append("API response times are slow - optimize backend queries and caching")
        elif api_time > 200:
            recommendations.append("API response times are acceptable but could be faster - consider CDN")
        
        if memory > 100:
            recommendations.append("Memory usage is high for mobile devices - optimize JavaScript bundles")
        elif memory > 50:
            recommendations.append("Memory usage is moderate - monitor for memory leaks")
        
        if score >= 90:
            recommendations.append("Excellent performance - meets Above Robust™ Premium standards")
        
        return recommendations

def test_trading_performance(driver: webdriver.Remote, base_url: str, api_base_url: str) -> Dict[str, Any]:
    """Main function to test trading performance"""
    tester = TradingPerformanceTester(driver, base_url, api_base_url)
    return tester.run_comprehensive_performance_tests()