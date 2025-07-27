#!/usr/bin/env python3
"""
MikroBot Comprehensive QA Test Suite - Main Execution Script
Cross-Device & Cross-Browser Functional Testing Suite

Execute with: python run_comprehensive_qa.py

Features:
- Cross-browser testing (Chrome, Firefox, Edge)
- Cross-device testing (Desktop, Tablet, Mobile)
- Trading functionality validation
- Performance benchmarking
- Mobile touch interaction testing
- Error handling and edge cases
- Above Robust™ quality certification

Results:
- HTML reports with screenshots
- Performance metrics and charts
- JSON data for further analysis
- CSV summaries for spreadsheet analysis
- Above Robust™ quality grade assessment
"""

import sys
import os
import time
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add the tests directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import our testing modules
from comprehensive_qa_testing_suite import MikroBotComprehensiveQA
from mobile_touch_testing import test_mobile_touch_interactions
from trading_performance_testing import test_trading_performance
from error_handling_testing import test_error_handling

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('qa_execution.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class QATestOrchestrator:
    """Main orchestrator for comprehensive QA testing"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.results_dir = Path("qa_orchestrator_results") / self.session_id
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        # Test configuration
        self.base_url = config.get('base_url', 'http://localhost:3001')
        self.api_base_url = config.get('api_base_url', 'http://localhost:8000/api/v1')
        self.browsers = config.get('browsers', ['chrome'])
        self.test_categories = config.get('test_categories', ['critical', 'important'])
        self.mobile_testing = config.get('mobile_testing', True)
        self.performance_testing = config.get('performance_testing', True)
        self.error_testing = config.get('error_testing', True)
        
        # Results storage
        self.comprehensive_results = {}
        self.mobile_results = {}
        self.performance_results = {}
        self.error_results = {}
        
        logger.info(f"🚀 QA Test Orchestrator initialized - Session: {self.session_id}")
    
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met for testing"""
        logger.info("🔍 Checking prerequisites...")
        
        # Check if frontend is running
        try:
            import requests
            response = requests.get(self.base_url, timeout=10)
            if response.status_code != 200:
                logger.error(f"❌ Frontend not accessible at {self.base_url}")
                return False
            logger.info(f"✅ Frontend accessible at {self.base_url}")
        except Exception as e:
            logger.error(f"❌ Frontend check failed: {e}")
            return False
        
        # Check if API is running
        try:
            response = requests.get(f"{self.api_base_url}/system/status/", timeout=10)
            logger.info(f"✅ API accessible at {self.api_base_url}")
        except Exception as e:
            logger.warning(f"⚠️  API check failed (will continue): {e}")
        
        # Check WebDriver availability
        webdriver_available = True
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            
            driver = webdriver.Chrome(options=options)
            driver.quit()
            logger.info("✅ Chrome WebDriver available")
        except Exception as e:
            logger.error(f"❌ Chrome WebDriver not available: {e}")
            webdriver_available = False
        
        return webdriver_available
    
    def run_comprehensive_qa_tests(self) -> Dict[str, Any]:
        """Run the main comprehensive QA test suite"""
        logger.info("🌐 Starting comprehensive QA test suite...")
        
        try:
            qa_suite = MikroBotComprehensiveQA()
            qa_suite.base_url = self.base_url
            qa_suite.api_base_url = self.api_base_url
            
            # Filter browsers based on configuration
            if self.browsers != ['all']:
                qa_suite.browsers = {k: v for k, v in qa_suite.browsers.items() if k in self.browsers}
            
            # Run the comprehensive test suite
            results = qa_suite.run_comprehensive_qa_suite()
            self.comprehensive_results = results
            
            logger.info(f"✅ Comprehensive QA tests completed - {results['summary']['success_rate_percent']:.1f}% success rate")
            return results
            
        except Exception as e:
            logger.error(f"❌ Comprehensive QA tests failed: {e}")
            return {"error": str(e), "summary": {"success_rate_percent": 0}}
    
    def run_mobile_touch_tests(self) -> Dict[str, Any]:
        """Run mobile touch interaction tests"""
        if not self.mobile_testing:
            logger.info("⏭️  Skipping mobile touch tests (disabled in config)")
            return {}
        
        logger.info("📱 Starting mobile touch interaction tests...")
        
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            
            # Setup mobile Chrome emulation
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            
            mobile_emulation = {
                "deviceMetrics": {"width": 375, "height": 667, "pixelRatio": 2.0, "touch": True},
                "userAgent": "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15"
            }
            options.add_experimental_option("mobileEmulation", mobile_emulation)
            
            driver = webdriver.Chrome(options=options)
            
            try:
                results = test_mobile_touch_interactions(driver)
                self.mobile_results = results
                
                logger.info(f"✅ Mobile touch tests completed - {results['summary_metrics']['overall_mobile_usability_score']:.1f}% usability score")
                return results
                
            finally:
                driver.quit()
                
        except Exception as e:
            logger.error(f"❌ Mobile touch tests failed: {e}")
            return {"error": str(e)}
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run trading performance tests"""
        if not self.performance_testing:
            logger.info("⏭️  Skipping performance tests (disabled in config)")
            return {}
        
        logger.info("⚡ Starting trading performance tests...")
        
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            
            # Setup performance-optimized Chrome
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-extensions')
            options.add_argument('--enable-logging')
            options.add_argument('--log-level=0')
            
            driver = webdriver.Chrome(options=options)
            
            try:
                results = test_trading_performance(driver, self.base_url, self.api_base_url)
                self.performance_results = results
                
                logger.info(f"✅ Performance tests completed - {results['summary']['performance_score']:.1f}% performance score")
                return results
                
            finally:
                driver.quit()
                
        except Exception as e:
            logger.error(f"❌ Performance tests failed: {e}")
            return {"error": str(e)}
    
    def run_error_handling_tests(self) -> Dict[str, Any]:
        """Run error handling and edge case tests"""
        if not self.error_testing:
            logger.info("⏭️  Skipping error handling tests (disabled in config)")
            return {}
        
        logger.info("🔥 Starting error handling tests...")
        
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            
            # Setup Chrome with debugging capabilities
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--enable-logging')
            options.add_argument('--log-level=0')
            options.add_experimental_option('useAutomationExtension', False)
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            
            driver = webdriver.Chrome(options=options)
            
            try:
                results = test_error_handling(driver, self.base_url, self.api_base_url)
                self.error_results = results
                
                logger.info(f"✅ Error handling tests completed - {results['summary']['overall_resilience_score']:.1f}% resilience score")
                return results
                
            finally:
                driver.quit()
                
        except Exception as e:
            logger.error(f"❌ Error handling tests failed: {e}")
            return {"error": str(e)}
    
    def calculate_overall_quality_grade(self) -> Dict[str, Any]:
        """Calculate overall quality grade based on all test results"""
        
        # Extract scores from each test category
        comprehensive_score = self.comprehensive_results.get('quality_scores', {}).get('overall', 0)
        mobile_score = self.mobile_results.get('summary_metrics', {}).get('overall_mobile_usability_score', 0)
        performance_score = self.performance_results.get('summary', {}).get('performance_score', 0)
        resilience_score = self.error_results.get('summary', {}).get('overall_resilience_score', 0)
        
        # Weights for different categories
        weights = {
            'comprehensive': 0.4,  # 40% - Core functionality and compatibility
            'mobile': 0.2,         # 20% - Mobile experience
            'performance': 0.25,   # 25% - Performance and speed
            'resilience': 0.15     # 15% - Error handling and reliability
        }
        
        # Calculate weighted overall score
        overall_score = (
            comprehensive_score * weights['comprehensive'] +
            mobile_score * weights['mobile'] +
            performance_score * weights['performance'] +
            resilience_score * weights['resilience']
        )
        
        # Determine quality grade
        if overall_score >= 95:
            quality_grade = "Above Robust™ Platinum"
            cpk_equivalent = "≥ 3.5"
        elif overall_score >= 90:
            quality_grade = "Above Robust™ Premium"
            cpk_equivalent = "≥ 3.0"
        elif overall_score >= 85:
            quality_grade = "Above Robust™ Standard"
            cpk_equivalent = "≥ 2.5"
        elif overall_score >= 75:
            quality_grade = "Commercial Grade"
            cpk_equivalent = "≥ 2.0"
        elif overall_score >= 65:
            quality_grade = "Development Grade"
            cpk_equivalent = "≥ 1.5"
        else:
            quality_grade = "Needs Improvement"
            cpk_equivalent = "< 1.5"
        
        # Determine production readiness
        if overall_score >= 85:
            production_ready = True
            recommendation = "System ready for production deployment"
        elif overall_score >= 75:
            production_ready = False
            recommendation = "Minor improvements needed before production"
        else:
            production_ready = False
            recommendation = "Significant improvements required before production"
        
        return {
            "overall_score": round(overall_score, 1),
            "quality_grade": quality_grade,
            "cpk_equivalent": cpk_equivalent,
            "production_ready": production_ready,
            "recommendation": recommendation,
            "category_scores": {
                "comprehensive": round(comprehensive_score, 1),
                "mobile": round(mobile_score, 1),
                "performance": round(performance_score, 1),
                "resilience": round(resilience_score, 1)
            },
            "weights_used": weights
        }
    
    def generate_consolidated_report(self) -> Dict[str, Any]:
        """Generate consolidated report from all test results"""
        
        overall_quality = self.calculate_overall_quality_grade()
        
        # Collect key metrics
        total_tests = 0
        total_passed = 0
        
        if self.comprehensive_results:
            total_tests += self.comprehensive_results.get('summary', {}).get('total_tests', 0)
            total_passed += self.comprehensive_results.get('summary', {}).get('passed_tests', 0)
        
        if self.mobile_results:
            mobile_targets = self.mobile_results.get('summary_metrics', {}).get('total_touch_targets', 0)
            mobile_passed = self.mobile_results.get('summary_metrics', {}).get('targets_meeting_minimum', 0)
            total_tests += mobile_targets
            total_passed += mobile_passed
        
        if self.performance_results:
            perf_tests = self.performance_results.get('summary', {}).get('total_tests', 0)
            perf_passed = self.performance_results.get('summary', {}).get('passed_tests', 0)
            total_tests += perf_tests
            total_passed += perf_passed
        
        if self.error_results:
            error_tests = self.error_results.get('summary', {}).get('total_tests', 0)
            error_passed = self.error_results.get('summary', {}).get('gracefully_handled', 0)
            total_tests += error_tests
            total_passed += error_passed
        
        success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        # Browser and device coverage
        browsers_tested = len(self.comprehensive_results.get('browser_compatibility', {}))
        devices_tested = len(self.comprehensive_results.get('device_category_results', {}))
        
        consolidated_report = {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "test_configuration": {
                "base_url": self.base_url,
                "api_base_url": self.api_base_url,
                "browsers": self.browsers,
                "mobile_testing": self.mobile_testing,
                "performance_testing": self.performance_testing,
                "error_testing": self.error_testing
            },
            "executive_summary": {
                "overall_quality_grade": overall_quality["quality_grade"],
                "overall_score": overall_quality["overall_score"],
                "cpk_equivalent": overall_quality["cpk_equivalent"],
                "production_ready": overall_quality["production_ready"],
                "recommendation": overall_quality["recommendation"],
                "total_tests_executed": total_tests,
                "total_tests_passed": total_passed,
                "overall_success_rate": round(success_rate, 1),
                "browsers_tested": browsers_tested,
                "device_categories_tested": devices_tested
            },
            "quality_assessment": overall_quality,
            "test_results": {
                "comprehensive_qa": self.comprehensive_results,
                "mobile_touch": self.mobile_results,
                "performance": self.performance_results,
                "error_handling": self.error_results
            },
            "key_findings": self._extract_key_findings(),
            "recommendations": self._extract_all_recommendations()
        }
        
        return consolidated_report
    
    def _extract_key_findings(self) -> List[str]:
        """Extract key findings from all test results"""
        findings = []
        
        # Comprehensive QA findings
        if self.comprehensive_results:
            success_rate = self.comprehensive_results.get('summary', {}).get('success_rate_percent', 0)
            if success_rate >= 90:
                findings.append(f"Excellent cross-browser compatibility ({success_rate:.1f}% success rate)")
            elif success_rate >= 70:
                findings.append(f"Good cross-browser compatibility ({success_rate:.1f}% success rate)")
            else:
                findings.append(f"Cross-browser compatibility needs improvement ({success_rate:.1f}% success rate)")
        
        # Mobile findings
        if self.mobile_results:
            mobile_score = self.mobile_results.get('summary_metrics', {}).get('overall_mobile_usability_score', 0)
            if mobile_score >= 85:
                findings.append(f"Excellent mobile usability ({mobile_score:.1f}% score)")
            elif mobile_score >= 70:
                findings.append(f"Good mobile usability ({mobile_score:.1f}% score)")
            else:
                findings.append(f"Mobile usability needs improvement ({mobile_score:.1f}% score)")
        
        # Performance findings
        if self.performance_results:
            perf_score = self.performance_results.get('summary', {}).get('performance_score', 0)
            avg_load_time = self.performance_results.get('timing_analysis', {}).get('average_load_time_ms', 0)
            if perf_score >= 85 and avg_load_time <= 3000:
                findings.append(f"Excellent performance ({perf_score:.1f}% score, {avg_load_time:.0f}ms avg load)")
            elif perf_score >= 70:
                findings.append(f"Good performance ({perf_score:.1f}% score)")
            else:
                findings.append(f"Performance needs improvement ({perf_score:.1f}% score)")
        
        # Error handling findings
        if self.error_results:
            resilience_score = self.error_results.get('summary', {}).get('overall_resilience_score', 0)
            if resilience_score >= 85:
                findings.append(f"Excellent error handling ({resilience_score:.1f}% resilience)")
            elif resilience_score >= 70:
                findings.append(f"Good error handling ({resilience_score:.1f}% resilience)")
            else:
                findings.append(f"Error handling needs improvement ({resilience_score:.1f}% resilience)")
        
        return findings
    
    def _extract_all_recommendations(self) -> List[str]:
        """Extract recommendations from all test results"""
        all_recommendations = []
        
        # Extract from each test category
        if self.comprehensive_results and 'failed_tests_summary' in self.comprehensive_results:
            failed_tests = self.comprehensive_results['failed_tests_summary']
            if failed_tests:
                all_recommendations.append(f"Address {len(failed_tests)} failed comprehensive tests")
        
        if self.mobile_results and 'recommendations' in self.mobile_results:
            all_recommendations.extend(self.mobile_results['recommendations'])
        
        if self.performance_results and 'recommendations' in self.performance_results:
            all_recommendations.extend(self.performance_results['recommendations'])
        
        if self.error_results and 'recommendations' in self.error_results:
            all_recommendations.extend(self.error_results['recommendations'])
        
        # Remove duplicates while preserving order
        unique_recommendations = []
        for rec in all_recommendations:
            if rec not in unique_recommendations:
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def save_consolidated_results(self, report: Dict[str, Any]):
        """Save consolidated results in multiple formats"""
        
        # JSON report
        import json
        json_file = self.results_dir / "consolidated_qa_report.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # HTML report
        html_file = self.results_dir / "consolidated_qa_report.html"
        self._generate_html_report(report, html_file)
        
        # Executive summary
        summary_file = self.results_dir / "executive_summary.txt"
        self._generate_executive_summary(report, summary_file)
        
        logger.info(f"📄 Consolidated reports saved to: {self.results_dir}")
    
    def _generate_html_report(self, report: Dict[str, Any], filepath: Path):
        """Generate consolidated HTML report"""
        
        exec_summary = report['executive_summary']
        quality = report['quality_assessment']
        
        grade_color = {
            "Above Robust™ Platinum": "#8b5cf6",
            "Above Robust™ Premium": "#10b981",
            "Above Robust™ Standard": "#06b6d4",
            "Commercial Grade": "#f59e0b",
            "Development Grade": "#ef4444",
            "Needs Improvement": "#dc2626"
        }.get(quality['quality_grade'], "#6b7280")
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>MikroBot Comprehensive QA Report - {report['session_id']}</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                }}
                .container {{ 
                    max-width: 1400px; 
                    margin: 0 auto; 
                    background: rgba(255, 255, 255, 0.98);
                    border-radius: 20px;
                    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
                    overflow: hidden;
                }}
                .header {{ 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; 
                    padding: 40px;
                    text-align: center;
                }}
                .header h1 {{ font-size: 2.8em; margin-bottom: 10px; }}
                .grade-banner {{ 
                    background: {grade_color};
                    color: white;
                    padding: 20px;
                    text-align: center;
                    font-size: 1.5em;
                    font-weight: bold;
                    text-transform: uppercase;
                    letter-spacing: 2px;
                }}
                .content {{ padding: 40px; }}
                .metrics-grid {{ 
                    display: grid; 
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
                    gap: 25px; 
                    margin-bottom: 40px; 
                }}
                .metric-card {{ 
                    background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
                    border-radius: 15px;
                    padding: 30px;
                    text-align: center;
                    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
                    border-left: 5px solid #667eea;
                }}
                .metric-card h3 {{ color: #334155; margin-bottom: 15px; font-size: 1.1em; }}
                .metric-value {{ font-size: 2.8em; font-weight: bold; color: #667eea; margin-bottom: 10px; }}
                .metric-label {{ color: #64748b; font-size: 0.9em; }}
                .section {{ 
                    background: white; 
                    border-radius: 15px; 
                    padding: 30px; 
                    margin-bottom: 30px;
                    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.08);
                }}
                .section h2 {{ 
                    color: #1e293b; 
                    margin-bottom: 25px; 
                    padding-bottom: 15px;
                    border-bottom: 2px solid #e2e8f0;
                    font-size: 1.5em;
                }}
                .findings-list {{ 
                    list-style: none;
                    padding: 0;
                }}
                .findings-list li {{ 
                    background: #f1f5f9;
                    margin: 15px 0;
                    padding: 20px;
                    border-radius: 10px;
                    border-left: 4px solid #10b981;
                }}
                .recommendations-list {{ 
                    list-style: none;
                    padding: 0;
                }}
                .recommendations-list li {{ 
                    background: #fef3c7;
                    margin: 15px 0;
                    padding: 20px;
                    border-radius: 10px;
                    border-left: 4px solid #f59e0b;
                }}
                .production-status {{ 
                    text-align: center;
                    padding: 30px;
                    background: {"linear-gradient(135deg, #10b981 0%, #059669 100%)" if exec_summary['production_ready'] else "linear-gradient(135deg, #ef4444 0%, #dc2626 100%)"};
                    color: white;
                    border-radius: 15px;
                    margin: 30px 0;
                }}
                .footer {{ 
                    text-align: center; 
                    padding: 30px; 
                    color: #64748b; 
                    border-top: 1px solid #e2e8f0;
                    font-size: 0.9em;
                }}
                @media (max-width: 768px) {{
                    .metrics-grid {{ grid-template-columns: 1fr; }}
                    .header h1 {{ font-size: 2.2em; }}
                    .content {{ padding: 25px; }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 MikroBot Comprehensive QA Report</h1>
                    <p>Session: {report['session_id']}</p>
                    <p>Generated: {report['timestamp']}</p>
                </div>
                
                <div class="grade-banner">
                    {quality['quality_grade']} | Cp/Cpk {quality['cpk_equivalent']}
                </div>
                
                <div class="content">
                    <div class="metrics-grid">
                        <div class="metric-card">
                            <h3>🎯 Overall Quality Score</h3>
                            <div class="metric-value">{quality['overall_score']:.1f}%</div>
                            <div class="metric-label">Quality Grade Assessment</div>
                        </div>
                        <div class="metric-card">
                            <h3>🧪 Total Tests</h3>
                            <div class="metric-value">{exec_summary['total_tests_executed']}</div>
                            <div class="metric-label">Comprehensive Testing</div>
                        </div>
                        <div class="metric-card">
                            <h3>✅ Success Rate</h3>
                            <div class="metric-value">{exec_summary['overall_success_rate']:.1f}%</div>
                            <div class="metric-label">Tests Passed</div>
                        </div>
                        <div class="metric-card">
                            <h3>🌐 Coverage</h3>
                            <div class="metric-value">{exec_summary['browsers_tested']}</div>
                            <div class="metric-label">Browsers Tested</div>
                        </div>
                    </div>
                    
                    <div class="production-status">
                        <h2>{'🎉 Production Ready!' if exec_summary['production_ready'] else '⚠️ Not Production Ready'}</h2>
                        <p>{quality['recommendation']}</p>
                    </div>
                    
                    <div class="section">
                        <h2>📊 Category Performance</h2>
                        <div class="metrics-grid">
                            {''.join([f'''
                                <div class="metric-card">
                                    <h3>{category.title()}</h3>
                                    <div class="metric-value">{score:.1f}%</div>
                                </div>
                            ''' for category, score in quality['category_scores'].items()])}
                        </div>
                    </div>
                    
                    <div class="section">
                        <h2>🔍 Key Findings</h2>
                        <ul class="findings-list">
                            {''.join([f'<li>{finding}</li>' for finding in report['key_findings']])}
                        </ul>
                    </div>
                    
                    <div class="section">
                        <h2>💡 Recommendations</h2>
                        <ul class="recommendations-list">
                            {''.join([f'<li>{rec}</li>' for rec in report['recommendations'][:10]])}
                        </ul>
                    </div>
                </div>
                
                <div class="footer">
                    <p>Generated by MikroBot Comprehensive QA Suite | Above Robust™ Quality Standards</p>
                    <p>© 2025 Fox-In-The-Code Oy - Excellence Through Precision Testing</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _generate_executive_summary(self, report: Dict[str, Any], filepath: Path):
        """Generate executive summary text file"""
        
        exec_summary = report['executive_summary']
        quality = report['quality_assessment']
        
        summary_text = f"""
MikroBot Comprehensive QA Test Report - Executive Summary
========================================================

Session ID: {report['session_id']}
Test Date: {report['timestamp']}

OVERALL ASSESSMENT
==================
Quality Grade: {quality['quality_grade']}
Overall Score: {quality['overall_score']:.1f}%
Cp/Cpk Equivalent: {quality['cpk_equivalent']}
Production Ready: {'YES' if exec_summary['production_ready'] else 'NO'}

RECOMMENDATION
==============
{quality['recommendation']}

TEST EXECUTION SUMMARY
======================
Total Tests Executed: {exec_summary['total_tests_executed']}
Tests Passed: {exec_summary['total_tests_passed']}
Overall Success Rate: {exec_summary['overall_success_rate']:.1f}%
Browsers Tested: {exec_summary['browsers_tested']}
Device Categories: {exec_summary['device_categories_tested']}

CATEGORY PERFORMANCE
====================
Comprehensive QA: {quality['category_scores']['comprehensive']:.1f}%
Mobile Usability: {quality['category_scores']['mobile']:.1f}%
Performance: {quality['category_scores']['performance']:.1f}%
Error Resilience: {quality['category_scores']['resilience']:.1f}%

KEY FINDINGS
============
{chr(10).join([f'• {finding}' for finding in report['key_findings']])}

TOP RECOMMENDATIONS
===================
{chr(10).join([f'• {rec}' for rec in report['recommendations'][:5]])}

CONCLUSION
==========
The MikroBot trading interface has been comprehensively tested across multiple
dimensions including cross-browser compatibility, mobile usability, performance,
and error resilience. The overall quality grade of {quality['quality_grade']}
indicates {'excellent' if quality['overall_score'] >= 90 else 'good' if quality['overall_score'] >= 80 else 'acceptable' if quality['overall_score'] >= 70 else 'poor'} 
system quality {'meeting' if exec_summary['production_ready'] else 'not meeting'} 
production readiness standards.

For detailed results and technical analysis, please refer to the complete
HTML and JSON reports.

Generated by MikroBot Comprehensive QA Suite
Above Robust™ Quality Standards
© 2025 Fox-In-The-Code Oy
        """
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(summary_text.strip())
    
    def run_full_qa_orchestration(self) -> Dict[str, Any]:
        """Run the complete QA orchestration process"""
        
        start_time = time.time()
        
        logger.info("🏁 Starting comprehensive QA orchestration...")
        
        # Check prerequisites
        if not self.check_prerequisites():
            logger.error("❌ Prerequisites not met - aborting test execution")
            return {"error": "Prerequisites not met"}
        
        # Run all test categories
        try:
            # Main comprehensive tests
            self.run_comprehensive_qa_tests()
            
            # Specialized tests
            self.run_mobile_touch_tests()
            self.run_performance_tests()
            self.run_error_handling_tests()
            
            # Generate consolidated report
            consolidated_report = self.generate_consolidated_report()
            
            # Save results
            self.save_consolidated_results(consolidated_report)
            
            total_time = time.time() - start_time
            
            logger.info(f"🏆 QA orchestration completed in {total_time:.1f}s")
            logger.info(f"📊 Overall Grade: {consolidated_report['quality_assessment']['quality_grade']}")
            logger.info(f"📄 Results saved to: {self.results_dir}")
            
            return consolidated_report
            
        except Exception as e:
            logger.error(f"❌ QA orchestration failed: {e}")
            return {"error": str(e)}

def main():
    """Main execution function with command line argument support"""
    
    parser = argparse.ArgumentParser(description='MikroBot Comprehensive QA Test Suite')
    parser.add_argument('--base-url', default='http://localhost:3001', 
                        help='Base URL for frontend testing')
    parser.add_argument('--api-url', default='http://localhost:8000/api/v1',
                        help='Base URL for API testing')
    parser.add_argument('--browsers', nargs='+', default=['chrome'],
                        choices=['chrome', 'firefox', 'edge', 'all'],
                        help='Browsers to test')
    parser.add_argument('--skip-mobile', action='store_true',
                        help='Skip mobile touch testing')
    parser.add_argument('--skip-performance', action='store_true',
                        help='Skip performance testing')
    parser.add_argument('--skip-error', action='store_true',
                        help='Skip error handling testing')
    parser.add_argument('--categories', nargs='+', default=['critical', 'important'],
                        choices=['critical', 'important', 'enhanced'],
                        help='Test categories to run')
    
    args = parser.parse_args()
    
    # Configuration from command line arguments
    config = {
        'base_url': args.base_url,
        'api_base_url': args.api_url,
        'browsers': ['chrome', 'firefox', 'edge'] if 'all' in args.browsers else args.browsers,
        'test_categories': args.categories,
        'mobile_testing': not args.skip_mobile,
        'performance_testing': not args.skip_performance,
        'error_testing': not args.skip_error
    }
    
    # Initialize and run orchestrator
    orchestrator = QATestOrchestrator(config)
    results = orchestrator.run_full_qa_orchestration()
    
    # Determine exit code
    if 'error' in results:
        logger.error("🚫 QA testing failed")
        return 2
    
    overall_score = results.get('quality_assessment', {}).get('overall_score', 0)
    production_ready = results.get('executive_summary', {}).get('production_ready', False)
    
    if production_ready and overall_score >= 85:
        logger.info("🎉 QA testing PASSED - System ready for production")
        return 0
    elif overall_score >= 70:
        logger.warning("⚠️  QA testing PARTIAL - Some improvements needed")
        return 1
    else:
        logger.error("❌ QA testing FAILED - Significant issues detected")
        return 2

if __name__ == "__main__":
    exit(main())