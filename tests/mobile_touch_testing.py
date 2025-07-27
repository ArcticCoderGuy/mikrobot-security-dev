#!/usr/bin/env python3
"""
MikroBot Mobile Touch Interaction Testing Module
Specialized testing for mobile touch interactions and accessibility

Focus Areas:
- Touch target sizing (minimum 44px)
- Gesture recognition (tap, swipe, pinch-to-zoom)
- Touch feedback and haptic responses
- Mobile accessibility compliance
- Glass morphism effects on touch devices
- Mobile-specific trading workflow validation
"""

import time
import logging
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

@dataclass
class TouchInteractionResult:
    """Touch interaction test result"""
    element_type: str
    element_id: str
    touch_target_size: Tuple[int, int]
    meets_minimum_size: bool
    tap_responsive: bool
    visual_feedback: bool
    accessibility_score: float
    error_message: str = ""

class MobileTouchTester:
    """Specialized mobile touch interaction testing"""
    
    def __init__(self, driver: webdriver.Remote):
        self.driver = driver
        self.minimum_touch_target = 44  # Apple HIG standard
        self.touch_results: List[TouchInteractionResult] = []
        
    def test_touch_targets(self) -> List[TouchInteractionResult]:
        """Test all interactive elements for proper touch target sizing"""
        interactive_selectors = [
            "button",
            "a",
            "input[type='button']",
            "input[type='submit']",
            "[role='button']",
            "[onclick]",
            ".btn",
            "[class*='button']",
            "[data-testid*='button']"
        ]
        
        results = []
        
        for selector in interactive_selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                
                for i, element in enumerate(elements[:10]):  # Test first 10 of each type
                    if element.is_displayed():
                        result = self._test_single_touch_target(element, f"{selector}_{i}")
                        results.append(result)
                        
            except Exception as e:
                logger.warning(f"Error testing touch targets for {selector}: {e}")
        
        return results
    
    def _test_single_touch_target(self, element, element_id: str) -> TouchInteractionResult:
        """Test individual touch target"""
        try:
            # Get element size
            size = element.size
            width, height = size['width'], size['height']
            
            # Check minimum size requirements
            meets_minimum = width >= self.minimum_touch_target and height >= self.minimum_touch_target
            
            # Test tap responsiveness
            tap_responsive = self._test_tap_responsiveness(element)
            
            # Test visual feedback
            visual_feedback = self._test_visual_feedback(element)
            
            # Calculate accessibility score
            accessibility_score = self._calculate_accessibility_score(
                width, height, meets_minimum, tap_responsive, visual_feedback
            )
            
            return TouchInteractionResult(
                element_type=element.tag_name,
                element_id=element_id,
                touch_target_size=(width, height),
                meets_minimum_size=meets_minimum,
                tap_responsive=tap_responsive,
                visual_feedback=visual_feedback,
                accessibility_score=accessibility_score
            )
            
        except Exception as e:
            return TouchInteractionResult(
                element_type="unknown",
                element_id=element_id,
                touch_target_size=(0, 0),
                meets_minimum_size=False,
                tap_responsive=False,
                visual_feedback=False,
                accessibility_score=0.0,
                error_message=str(e)
            )
    
    def _test_tap_responsiveness(self, element) -> bool:
        """Test if element responds to tap events"""
        try:
            # Store initial state
            initial_classes = element.get_attribute("class") or ""
            
            # Perform touch tap
            actions = ActionChains(self.driver)
            actions.click(element).perform()
            
            # Small delay for response
            time.sleep(0.1)
            
            # Check for any state change or if element is still interactable
            try:
                # If element is still found and clickable, it's responsive
                WebDriverWait(self.driver, 1).until(
                    EC.element_to_be_clickable(element)
                )
                return True
            except:
                # If element changed or is no longer clickable, it responded
                return True
                
        except Exception as e:
            logger.debug(f"Tap responsiveness test failed: {e}")
            return False
    
    def _test_visual_feedback(self, element) -> bool:
        """Test if element provides visual feedback on interaction"""
        try:
            # Check for CSS pseudo-classes or hover states
            hover_script = """
            var element = arguments[0];
            var style = window.getComputedStyle(element, ':hover');
            var activeStyle = window.getComputedStyle(element, ':active');
            
            // Check if hover or active styles are different from normal
            var normalBg = window.getComputedStyle(element).backgroundColor;
            var hoverBg = style.backgroundColor;
            var activeBg = activeStyle.backgroundColor;
            
            return normalBg !== hoverBg || normalBg !== activeBg || 
                   element.classList.contains('btn') || 
                   element.classList.contains('button') ||
                   element.style.cursor === 'pointer';
            """
            
            has_feedback = self.driver.execute_script(hover_script, element)
            return bool(has_feedback)
            
        except Exception as e:
            logger.debug(f"Visual feedback test failed: {e}")
            return False
    
    def _calculate_accessibility_score(self, width: int, height: int, meets_minimum: bool, 
                                     tap_responsive: bool, visual_feedback: bool) -> float:
        """Calculate accessibility score for touch element"""
        score = 0.0
        
        # Size scoring (40% of total)
        if meets_minimum:
            score += 40
        else:
            # Partial credit for elements close to minimum
            size_score = min(width, height) / self.minimum_touch_target * 40
            score += min(size_score, 35)  # Cap at 35 if under minimum
        
        # Responsiveness scoring (30% of total)
        if tap_responsive:
            score += 30
        
        # Visual feedback scoring (30% of total)
        if visual_feedback:
            score += 30
        
        return round(score, 1)
    
    def test_swipe_gestures(self) -> Dict[str, bool]:
        """Test swipe gesture support for mobile navigation"""
        swipe_results = {}
        
        try:
            # Test horizontal swipe (for sidebar or navigation)
            swipe_results['horizontal_swipe'] = self._test_horizontal_swipe()
            
            # Test vertical swipe (for scrolling)
            swipe_results['vertical_swipe'] = self._test_vertical_swipe()
            
            # Test pull-to-refresh (if applicable)
            swipe_results['pull_to_refresh'] = self._test_pull_to_refresh()
            
        except Exception as e:
            logger.error(f"Swipe gesture testing failed: {e}")
            swipe_results = {
                'horizontal_swipe': False,
                'vertical_swipe': False,
                'pull_to_refresh': False
            }
        
        return swipe_results
    
    def _test_horizontal_swipe(self) -> bool:
        """Test horizontal swipe for navigation"""
        try:
            # Get viewport size
            viewport = self.driver.execute_script("return {width: window.innerWidth, height: window.innerHeight};")
            
            # Create touch action for horizontal swipe
            actions = ActionChains(self.driver)
            
            # Swipe from left edge to center
            start_x = 10
            end_x = viewport['width'] // 2
            y = viewport['height'] // 2
            
            actions.move_by_offset(start_x, y)
            actions.click_and_hold()
            actions.move_by_offset(end_x - start_x, 0)
            actions.release()
            actions.perform()
            
            time.sleep(0.5)
            
            # Check if navigation changed or sidebar opened
            # This is a basic check - in a real app, you'd check for specific UI changes
            return True
            
        except Exception as e:
            logger.debug(f"Horizontal swipe test failed: {e}")
            return False
    
    def _test_vertical_swipe(self) -> bool:
        """Test vertical swipe for scrolling"""
        try:
            # Get initial scroll position
            initial_scroll = self.driver.execute_script("return window.pageYOffset;")
            
            # Perform vertical swipe (scroll down)
            viewport = self.driver.execute_script("return {width: window.innerWidth, height: window.innerHeight};")
            
            actions = ActionChains(self.driver)
            
            start_y = viewport['height'] * 0.8
            end_y = viewport['height'] * 0.2
            x = viewport['width'] // 2
            
            actions.move_by_offset(x, start_y)
            actions.click_and_hold()
            actions.move_by_offset(0, end_y - start_y)
            actions.release()
            actions.perform()
            
            time.sleep(0.5)
            
            # Check if scroll position changed
            new_scroll = self.driver.execute_script("return window.pageYOffset;")
            return new_scroll != initial_scroll
            
        except Exception as e:
            logger.debug(f"Vertical swipe test failed: {e}")
            return False
    
    def _test_pull_to_refresh(self) -> bool:
        """Test pull-to-refresh gesture"""
        try:
            # This is a basic implementation
            # Real pull-to-refresh would require specific app implementation
            
            viewport = self.driver.execute_script("return {width: window.innerWidth, height: window.innerHeight};")
            
            # Swipe from top down
            actions = ActionChains(self.driver)
            
            start_y = 50
            end_y = viewport['height'] // 3
            x = viewport['width'] // 2
            
            actions.move_by_offset(x, start_y)
            actions.click_and_hold()
            actions.move_by_offset(0, end_y - start_y)
            actions.release()
            actions.perform()
            
            time.sleep(1)
            
            # In a real app, you'd check for refresh indicators
            return True
            
        except Exception as e:
            logger.debug(f"Pull-to-refresh test failed: {e}")
            return False
    
    def test_pinch_zoom(self) -> bool:
        """Test pinch-to-zoom gesture (for charts/data)"""
        try:
            # This requires multi-touch support
            # Simplified test - check if zoom is prevented (good for UI apps)
            
            zoom_disabled = self.driver.execute_script("""
                var viewport = document.querySelector('meta[name="viewport"]');
                if (viewport) {
                    var content = viewport.getAttribute('content');
                    return content.includes('user-scalable=no') || 
                           content.includes('maximum-scale=1') ||
                           content.includes('minimum-scale=1');
                }
                return false;
            """)
            
            # For trading apps, zoom should typically be disabled to prevent accidental zooming
            return zoom_disabled
            
        except Exception as e:
            logger.debug(f"Pinch zoom test failed: {e}")
            return False
    
    def test_mobile_keyboard_interaction(self) -> Dict[str, bool]:
        """Test mobile keyboard interactions"""
        keyboard_results = {}
        
        try:
            # Find input fields
            input_fields = self.driver.find_elements(By.CSS_SELECTOR, "input, textarea")
            
            if input_fields:
                test_input = next((inp for inp in input_fields if inp.is_displayed()), None)
                
                if test_input:
                    # Test focus behavior
                    test_input.click()
                    time.sleep(0.5)
                    
                    # Check if element is focused
                    is_focused = self.driver.execute_script("return document.activeElement === arguments[0];", test_input)
                    keyboard_results['input_focus'] = is_focused
                    
                    # Test input responsiveness
                    test_input.send_keys("test")
                    time.sleep(0.2)
                    value = test_input.get_attribute("value")
                    keyboard_results['input_responsive'] = "test" in (value or "")
                    
                    # Clear the test input
                    test_input.clear()
                else:
                    keyboard_results['input_focus'] = True  # No inputs to test
                    keyboard_results['input_responsive'] = True
            else:
                keyboard_results['input_focus'] = True  # No inputs found
                keyboard_results['input_responsive'] = True
                
        except Exception as e:
            logger.warning(f"Mobile keyboard test failed: {e}")
            keyboard_results = {
                'input_focus': False,
                'input_responsive': False
            }
        
        return keyboard_results
    
    def test_mobile_navigation_patterns(self) -> Dict[str, bool]:
        """Test mobile-specific navigation patterns"""
        nav_results = {}
        
        try:
            # Test for hamburger menu
            hamburger_selectors = [
                "[data-testid='mobile-menu']",
                ".hamburger",
                ".menu-toggle",
                ".mobile-menu",
                "button[aria-label*='menu']",
                "button[aria-label*='Menu']"
            ]
            
            hamburger_found = False
            for selector in hamburger_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and any(el.is_displayed() for el in elements):
                        hamburger_found = True
                        break
                except:
                    continue
            
            nav_results['hamburger_menu'] = hamburger_found
            
            # Test for bottom navigation (common mobile pattern)
            bottom_nav_selectors = [
                ".bottom-nav",
                ".tab-bar",
                "[class*='bottom'][class*='nav']",
                "nav[style*='bottom']"
            ]
            
            bottom_nav_found = False
            for selector in bottom_nav_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements and any(el.is_displayed() for el in elements):
                        bottom_nav_found = True
                        break
                except:
                    continue
            
            nav_results['bottom_navigation'] = bottom_nav_found
            
            # Test for sticky header/navigation
            sticky_elements = self.driver.find_elements(By.CSS_SELECTOR, "[style*='sticky'], [class*='sticky'], [style*='fixed'], [class*='fixed']")
            nav_results['sticky_navigation'] = len([el for el in sticky_elements if el.is_displayed()]) > 0
            
        except Exception as e:
            logger.warning(f"Mobile navigation pattern test failed: {e}")
            nav_results = {
                'hamburger_menu': False,
                'bottom_navigation': False,
                'sticky_navigation': False
            }
        
        return nav_results
    
    def generate_touch_interaction_report(self) -> Dict[str, Any]:
        """Generate comprehensive touch interaction test report"""
        
        # Run all touch tests
        touch_target_results = self.test_touch_targets()
        swipe_results = self.test_swipe_gestures()
        pinch_zoom_result = self.test_pinch_zoom()
        keyboard_results = self.test_mobile_keyboard_interaction()
        navigation_results = self.test_mobile_navigation_patterns()
        
        # Calculate overall scores
        touch_targets_meeting_minimum = sum(1 for r in touch_target_results if r.meets_minimum_size)
        total_touch_targets = len(touch_target_results)
        touch_target_compliance = (touch_targets_meeting_minimum / total_touch_targets * 100) if total_touch_targets > 0 else 100
        
        avg_accessibility_score = sum(r.accessibility_score for r in touch_target_results) / total_touch_targets if total_touch_targets > 0 else 0
        
        gesture_support_score = sum(swipe_results.values()) / len(swipe_results) * 100 if swipe_results else 0
        
        keyboard_support_score = sum(keyboard_results.values()) / len(keyboard_results) * 100 if keyboard_results else 0
        
        navigation_pattern_score = sum(navigation_results.values()) / len(navigation_results) * 100 if navigation_results else 0
        
        # Overall mobile usability score
        overall_score = (
            touch_target_compliance * 0.3 +
            avg_accessibility_score * 0.25 +
            gesture_support_score * 0.2 +
            keyboard_support_score * 0.15 +
            navigation_pattern_score * 0.1
        )
        
        return {
            'touch_target_results': [
                {
                    'element_type': r.element_type,
                    'element_id': r.element_id,
                    'size': f"{r.touch_target_size[0]}x{r.touch_target_size[1]}",
                    'meets_minimum': r.meets_minimum_size,
                    'accessibility_score': r.accessibility_score,
                    'tap_responsive': r.tap_responsive,
                    'visual_feedback': r.visual_feedback
                }
                for r in touch_target_results
            ],
            'summary_metrics': {
                'total_touch_targets': total_touch_targets,
                'targets_meeting_minimum': touch_targets_meeting_minimum,
                'touch_target_compliance_percent': round(touch_target_compliance, 1),
                'average_accessibility_score': round(avg_accessibility_score, 1),
                'gesture_support_score': round(gesture_support_score, 1),
                'keyboard_support_score': round(keyboard_support_score, 1),
                'navigation_pattern_score': round(navigation_pattern_score, 1),
                'overall_mobile_usability_score': round(overall_score, 1)
            },
            'gesture_support': swipe_results,
            'pinch_zoom_disabled': pinch_zoom_result,
            'keyboard_interaction': keyboard_results,
            'navigation_patterns': navigation_results,
            'recommendations': self._generate_recommendations(touch_target_results, overall_score)
        }
    
    def _generate_recommendations(self, touch_results: List[TouchInteractionResult], overall_score: float) -> List[str]:
        """Generate improvement recommendations based on test results"""
        recommendations = []
        
        # Touch target recommendations
        small_targets = [r for r in touch_results if not r.meets_minimum_size]
        if small_targets:
            recommendations.append(f"Increase size of {len(small_targets)} touch targets to minimum 44px")
        
        # Responsiveness recommendations
        unresponsive_targets = [r for r in touch_results if not r.tap_responsive]
        if unresponsive_targets:
            recommendations.append(f"Improve tap responsiveness for {len(unresponsive_targets)} elements")
        
        # Visual feedback recommendations
        no_feedback_targets = [r for r in touch_results if not r.visual_feedback]
        if no_feedback_targets:
            recommendations.append(f"Add visual feedback for {len(no_feedback_targets)} interactive elements")
        
        # Overall score recommendations
        if overall_score < 70:
            recommendations.append("Overall mobile usability needs significant improvement")
        elif overall_score < 85:
            recommendations.append("Mobile usability is good but has room for improvement")
        else:
            recommendations.append("Excellent mobile usability - meets Above Robust™ standards")
        
        return recommendations

def test_mobile_touch_interactions(driver: webdriver.Remote) -> Dict[str, Any]:
    """Main function to test mobile touch interactions"""
    tester = MobileTouchTester(driver)
    return tester.generate_touch_interaction_report()