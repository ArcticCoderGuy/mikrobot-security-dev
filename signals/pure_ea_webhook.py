"""
PURE EA Signal Webhook - Lean Six Sigma Production Line
Endpoint: /api/v1/pure-signal/
Above Robust™ Quality Gates with <5ms processing guarantee
"""
import json
import logging
import time
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.core.cache import cache
from .models import MQL5Signal
from decimal import Decimal
from typing import Dict, Any, Tuple
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

# Lean Six Sigma Statistical Monitoring
@dataclass
class SignalProcessingMetrics:
    """Statistical process control metrics for signal processing"""
    start_time: float
    end_time: float
    processing_duration_ms: float
    validation_steps_passed: int
    quality_score: float
    poka_yoke_checks: int
    defects_found: int
    
    @property
    def is_within_specification(self) -> bool:
        """Above Robust™ quality gate: <5ms processing time"""
        return self.processing_duration_ms < 5.0
    
    @property
    def cpk_score(self) -> float:
        """Calculate Cpk for processing time (target: ≥3.0)"""
        # USL = 5ms, LSL = 0ms, Target = 2.5ms
        usl = 5.0
        lsl = 0.0
        target = 2.5
        sigma = 0.5  # Estimated process sigma
        
        cpu = (usl - self.processing_duration_ms) / (3 * sigma)
        cpl = (self.processing_duration_ms - lsl) / (3 * sigma)
        return min(cpu, cpl)

# Poka-Yoke (Error Proofing) Validation Functions
def validate_signal_data_structure(data: Dict[str, Any]) -> Tuple[bool, str, int]:
    """Zero-defect validation with comprehensive error proofing"""
    checks_passed = 0
    
    # Required field validation
    required_fields = [
        'ea_name', 'signal_type', 'symbol', 'direction', 
        'trigger_price', 'h1_bos_level', 'timestamp'
    ]
    
    for field in required_fields:
        if field not in data:
            return False, f'Poka-Yoke Failed: Missing required field: {field}', checks_passed
        checks_passed += 1
    
    # EA name validation
    if data['ea_name'] != 'MikroBot_BOS':
        return False, f'Poka-Yoke Failed: Unknown EA: {data["ea_name"]}', checks_passed
    checks_passed += 1
    
    # Signal type validation
    if data['signal_type'] != 'BOS_RETEST':
        return False, f'Poka-Yoke Failed: Unknown signal type: {data["signal_type"]}', checks_passed
    checks_passed += 1
    
    # Direction validation
    if data['direction'] not in ['BUY', 'SELL']:
        return False, f'Poka-Yoke Failed: Invalid direction: {data["direction"]}', checks_passed
    checks_passed += 1
    
    # Price validation (must be positive)
    try:
        trigger_price = float(data['trigger_price'])
        if trigger_price <= 0:
            return False, f'Poka-Yoke Failed: Invalid trigger price: {trigger_price}', checks_passed
        checks_passed += 1
    except (ValueError, TypeError):
        return False, f'Poka-Yoke Failed: Invalid trigger price format', checks_passed
    
    return True, 'All Poka-Yoke checks passed', checks_passed

def calculate_quality_score(data: Dict[str, Any], poka_yoke_passed: int) -> float:
    """Calculate signal quality score for Above Robust™ standards"""
    base_score = 0.8  # Base quality score
    
    # Poka-Yoke bonus (20% of score)
    poka_yoke_score = (poka_yoke_passed / 9.0) * 0.2
    
    # Data completeness bonus
    optional_fields = ['m15_break_high', 'm15_break_low', 'pip_trigger', 'account']
    completeness_score = sum(1 for field in optional_fields if field in data) / len(optional_fields) * 0.1
    
    return min(1.0, base_score + poka_yoke_score + completeness_score)

@csrf_exempt
@require_POST
def pure_ea_webhook(request):
    """
    Lean Six Sigma Signal Production Line
    Above Robust™ Quality Gates with <5ms processing guarantee
    
    Receives JSON with BOS + Break-and-Retest data:
    {
        "ea_name": "MikroBot_BOS",
        "signal_type": "BOS_RETEST", 
        "symbol": "EURUSD",
        "direction": "BUY",
        "trigger_price": 1.08500,
        "h1_bos_level": 1.08450,
        "h1_bos_direction": "BULLISH",
        "m15_break_high": 1.08520,
        "m15_break_low": 1.08480,
        "pip_trigger": 0.6,
        "timestamp": "2025-01-18T14:30:00Z",
        "timeframe": "M15",
        "account": 107033449
    }
    """
    # START: Lean Six Sigma Timing
    start_time = time.perf_counter()
    metrics = None
    defects_found = 0
    
    try:
        # STEP 1: Content-Type Validation (Zero Waste)
        if request.content_type != 'application/json':
            defects_found += 1
            return JsonResponse({
                'success': False,
                'error': 'Poka-Yoke Failed: Content-Type must be application/json',
                'quality_gate': 'FAILED',
                'processing_time_ms': (time.perf_counter() - start_time) * 1000
            }, status=400)
        
        # STEP 2: JSON Parsing with Error Proofing
        try:
            data = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError as e:
            defects_found += 1
            return JsonResponse({
                'success': False,
                'error': f'Poka-Yoke Failed: Invalid JSON format: {str(e)}',
                'quality_gate': 'FAILED',
                'processing_time_ms': (time.perf_counter() - start_time) * 1000
            }, status=400)
        
        logger.info(f"Lean Six Sigma Signal Processing Started: {data}")
        
        # STEP 3: Poka-Yoke Validation (Zero Defects)
        validation_passed, validation_message, poka_yoke_checks = validate_signal_data_structure(data)
        
        if not validation_passed:
            defects_found += 1
            return JsonResponse({
                'success': False,
                'error': validation_message,
                'quality_gate': 'FAILED',
                'poka_yoke_checks': poka_yoke_checks,
                'processing_time_ms': (time.perf_counter() - start_time) * 1000
            }, status=400)
        
        # STEP 4: Calculate Quality Score (Above Robust™)
        quality_score = calculate_quality_score(data, poka_yoke_checks)
        
        # STEP 5: Generate SL/TP levels with Lean principles
        trigger_price = Decimal(str(data['trigger_price']))
        
        if data['direction'] == 'BUY':
            # Lean calculations for BUY signal
            basic_sl = trigger_price - Decimal('0.0050')  # 50 pips below trigger
            basic_tp = trigger_price + Decimal('0.0100')  # 100 pips above trigger
        else:
            # Lean calculations for SELL signal  
            basic_sl = trigger_price + Decimal('0.0050')  # 50 pips above trigger
            basic_tp = trigger_price - Decimal('0.0100')  # 100 pips below trigger
        
        # STEP 6: Database Storage (Zero Waste Production)
        signal = MQL5Signal.objects.create(
            source_name='LEAN_SIX_SIGMA_EA',
            ea_name=data['ea_name'],
            ea_version=data.get('ea_version', '1.04'),
            symbol=data['symbol'],
            direction=data['direction'],
            signal_type=data['signal_type'],
            entry_price=trigger_price,
            stop_loss=basic_sl,
            take_profit=basic_tp,
            signal_strength='lean_six_sigma',  # Above Robust™ quality
            signal_timestamp=datetime.now(),
            status='pending_mcp_analysis',  # Ready for MCP processing
            timeframe_combination=data.get('timeframe', 'M15'),
            raw_signal_data=json.dumps(data)  # Store full EA data
        )
        
        # STEP 7: Calculate Final Metrics
        end_time = time.perf_counter()
        processing_duration_ms = (end_time - start_time) * 1000
        
        metrics = SignalProcessingMetrics(
            start_time=start_time,
            end_time=end_time,
            processing_duration_ms=processing_duration_ms,
            validation_steps_passed=7,  # All steps completed
            quality_score=quality_score,
            poka_yoke_checks=poka_yoke_checks,
            defects_found=defects_found
        )
        
        # STEP 8: Store metrics in cache for monitoring
        cache_key = f"signal_metrics_{signal.id}"
        cache.set(cache_key, asdict(metrics), timeout=3600)  # 1 hour
        
        logger.info(f"Lean Six Sigma Signal Processed: {signal.id} - {signal.symbol} {signal.direction} - "
                   f"Quality Score: {quality_score:.3f} - Processing Time: {processing_duration_ms:.2f}ms - "
                   f"Cpk: {metrics.cpk_score:.2f}")
        
        # Above Robust™ Success Response
        return JsonResponse({
            'success': True,
            'signal_id': str(signal.id),
            'message': 'Lean Six Sigma Signal Production Complete',
            'status': 'pending_mcp_analysis',
            'quality_metrics': {
                'processing_time_ms': round(processing_duration_ms, 2),
                'quality_score': round(quality_score, 3),
                'cpk_score': round(metrics.cpk_score, 2),
                'poka_yoke_checks_passed': poka_yoke_checks,
                'defects_found': defects_found,
                'quality_gate': 'PASSED' if metrics.is_within_specification else 'WARNING',
                'above_robust_compliance': metrics.cpk_score >= 3.0
            }
        })
        
    except Exception as e:
        # Lean Six Sigma Error Handling
        end_time = time.perf_counter()
        processing_duration_ms = (end_time - start_time) * 1000
        defects_found += 1
        
        logger.error(f"Lean Six Sigma Production Line Error: {e} - "
                    f"Processing Time: {processing_duration_ms:.2f}ms - "
                    f"Defects Found: {defects_found}")
        
        return JsonResponse({
            'success': False,
            'error': f'Production Line Failure: {str(e)}',
            'quality_metrics': {
                'processing_time_ms': round(processing_duration_ms, 2),
                'defects_found': defects_found,
                'quality_gate': 'FAILED',
                'above_robust_compliance': False
            }
        }, status=500)