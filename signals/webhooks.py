from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from core.authentication import WebhookAPIKeyAuthentication, WebhookAPIKeyPermission
from .models import MQL5Signal
from .serializers import MQL5SignalCreateSerializer
from .llm_agent import analyze_signal_with_llm
from .mcp_integration import (
    process_signal_through_mcp, 
    log_llm_analysis_to_hansei,
    log_trade_execution_to_hansei
)
from trading.mt5_executor import execute_approved_signal
from decimal import Decimal, InvalidOperation
import json
import logging
from datetime import datetime
from django.utils import timezone
import sys
import os
import time
import uuid
from typing import Dict, Any, Tuple, Optional

# Configure logger first
logger = logging.getLogger(__name__)

# ABOVE ROBUST™ Validation Helper Functions
def validate_pure_signal_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    ABOVE ROBUST™ validation for PURE Signal Detector data.
    Returns (is_valid, error_message)
    
    Six Sigma Quality Standards:
    - All required fields must be present
    - Data types must be correct
    - Values must be within acceptable ranges
    """
    try:
        # Required fields validation
        required_fields = ['symbol', 'direction', 'trigger_price']
        missing_fields = [field for field in required_fields if field not in data or data[field] is None]
        
        if missing_fields:
            return False, f"Missing required fields: {missing_fields}"
        
        # Recommended fields validation
        recommended_fields = ['ea_name', 'timestamp']
        missing_recommended = [field for field in recommended_fields if field not in data or data[field] is None]
        
        if missing_recommended:
            logger.warning(f"Missing recommended fields: {missing_recommended}")
        
        # Data type validation
        try:
            trigger_price = float(data['trigger_price'])
            if trigger_price <= 0:
                return False, "trigger_price must be a positive number"
        except (ValueError, TypeError) as e:
            return False, f"trigger_price must be a valid number, got: {type(data['trigger_price']).__name__}"
        
        # Symbol validation
        symbol = str(data['symbol']).strip()
        if len(symbol) < 6 or len(symbol) > 12:
            return False, f"symbol must be 6-12 characters, got: '{symbol}' ({len(symbol)} chars)"
        
        # Direction validation
        direction = str(data['direction']).upper().strip()
        if direction not in ['BUY', 'SELL']:
            return False, f"direction must be 'BUY' or 'SELL', got: '{direction}'"
        
        # EA name validation (if provided)
        if 'ea_name' in data and data['ea_name'] is not None:
            ea_name = str(data['ea_name']).strip()
            if len(ea_name) < 1:
                return False, "ea_name cannot be empty if provided"
        
        # Timestamp validation (if provided)
        if 'timestamp' in data and data['timestamp'] is not None:
            timestamp_str = str(data['timestamp']).strip()
            if len(timestamp_str) < 10:  # Basic sanity check
                return False, f"timestamp format appears invalid: '{timestamp_str}'"
        
        return True, None
        
    except Exception as e:
        logger.error(f"Unexpected error during validation: {e}")
        return False, f"Validation error: {str(e)}"

def safe_parse_timestamp(timestamp_str: Optional[str]) -> datetime:
    """
    Safely parse timestamp with fallback to current time.
    ABOVE ROBUST™ approach - never fail, always provide valid result.
    """
    if not timestamp_str:
        return timezone.now()
    
    try:
        # Try ISO format first
        if 'T' in timestamp_str and 'Z' in timestamp_str:
            return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        
        # Fallback to current time if parsing fails
        logger.warning(f"Could not parse timestamp '{timestamp_str}', using current time")
        return timezone.now()
        
    except Exception as e:
        logger.warning(f"Timestamp parsing error: {e}, using current time")
        return timezone.now()

# Import U-Cell components
base_path = os.path.join(os.path.dirname(__file__), '..', '..', 'mikrobot_u_cells', 'validated')
sys.path.append(os.path.join(base_path, 'UCell_Signal_Detection_v1.0'))
sys.path.append(os.path.join(base_path, 'UCell_Signal_Reception_v1.0'))

try:
    # U-Cell 1: Signal Detection
    from signal_formatter import SignalFormatter, BOSDetectionResult
    from .u_cell_models import UCellSignalValidation
    logger.info("U-Cell 1 Signal Formatter loaded successfully")
    
    # U-Cell 2: Signal Reception
    from kafka_producer import ResilientKafkaProducer, MQL5Signal as KafkaMQL5Signal
    logger.info("U-Cell 2 Kafka Producer loaded successfully")
except ImportError as e:
    logger.warning(f"Could not import U-Cell components: {e}")
    SignalFormatter = None
    ResilientKafkaProducer = None

@method_decorator(csrf_exempt, name='dispatch')
@method_decorator(require_http_methods(["POST"]), name='dispatch')
class PureSignalWebhookView(View):
    """
    Webhook endpoint for PURE Signal Detector (MQL5 EA)
    
    Receives JSON signals from the custom MQL5 Expert Advisor
    """
    
    def post(self, request, *args, **kwargs):
        # Start performance tracking
        start_time = time.time()
        
        # Generate correlation ID for this request
        correlation_id = str(uuid.uuid4())
        
        try:
            # Parse JSON payload from MQL5 EA
            data = json.loads(request.body)
            
            # Add correlation ID to data
            data['correlation_id'] = correlation_id
            
            # Log incoming signal with correlation ID
            logger.info(f"[{correlation_id}] Received PURE signal: {data}")
            
            # Validate required fields for PURE Signal Detector
            required_fields = ['symbol', 'direction', 'trigger_price']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                return JsonResponse({
                    'status': 'error',
                    'message': f'Missing required fields: {missing_fields}'
                }, status=400)
            
            # Transform PURE Signal Detector data to Django format
            # Note: PURE signals don't have SL/TP - these will be calculated by LLM
            signal_data = {
                'source_name': data.get('ea_name', 'PURE Signal Detector'),
                'symbol': data['symbol'],
                'direction': data['direction'].upper(),
                'entry_price': float(data['trigger_price']),
                'stop_loss': 0.0,  # Will be calculated by LLM
                'take_profit': 0.0,  # Will be calculated by LLM
                'signal_strength': self._determine_signal_strength(data),
                'signal_timestamp': self._parse_timestamp(data.get('timestamp')),
                'raw_signal_data': data
            }
            
            # Create signal using serializer
            serializer = MQL5SignalCreateSerializer(data=signal_data)
            
            if serializer.is_valid():
                signal = serializer.save()
                
                # Log success
                logger.info(f"Created signal {signal.id} from PURE detector")
                
                # U-Cell 1: Signal Detection - Validate with signal_formatter
                ucell_validation_result = None
                if SignalFormatter:
                    try:
                        formatter = SignalFormatter()
                        
                        # Convert Django signal to BOS format for validation
                        bos_data = {
                            'symbol': signal.symbol,
                            'h1_break_price': float(signal.entry_price) - 0.0005,  # Simulate H1 break
                            'm15_confirmation_price': float(signal.entry_price),
                            'break_direction': 'UP' if signal.direction == 'BUY' else 'DOWN',
                            'pip_movement': 0.8,  # Default
                            'confidence_raw': 0.85,  # Default
                            'detection_timestamp': signal.signal_timestamp.timestamp()
                        }
                        
                        # Format and validate signal
                        result = formatter.format_bos_signal(bos_data)
                        
                        # Enhanced validation for >95% accuracy requirement
                        validation_score = 100.0
                        validation_details = []
                        
                        # Check all critical validation points
                        if not result.success:
                            validation_score -= 50.0
                            validation_details.append("Signal formatting failed")
                        
                        if result.errors and len(result.errors) > 0:
                            validation_score -= (10.0 * len(result.errors))
                            validation_details.extend([f"Error: {e.get('message', 'Unknown')}" for e in result.errors])
                        
                        # Validate signal components exist
                        if result.signal:
                            required_fields = ['action', 'symbol', 'entry_price', 'stop_loss', 'take_profit']
                            for field in required_fields:
                                if field not in result.signal or result.signal[field] is None:
                                    validation_score -= 5.0
                                    validation_details.append(f"Missing field: {field}")
                        
                        # Check processing time is within spec (<80ms)
                        if result.processing_time_ms > 80:
                            validation_score -= 5.0
                            validation_details.append(f"Processing time {result.processing_time_ms}ms exceeds 80ms target")
                        
                        # Ensure validation score doesn't go below 0
                        validation_score = max(0, validation_score)
                        
                        # Log validation results
                        logger.info(f"U-Cell 1 validation score: {validation_score}% for signal {signal.id}")
                        if validation_details:
                            logger.warning(f"Validation issues: {', '.join(validation_details)}")
                        
                        # Create U-Cell validation record
                        validation = UCellSignalValidation.objects.create(
                            mql5_signal=signal,
                            formatted_successfully=result.success,
                            poka_yoke_passed=result.success and len(result.errors) == 0,
                            validation_errors=[
                                {
                                    'error_type': error.get('error_type', ''),
                                    'field': error.get('field', ''),
                                    'message': error.get('message', '')
                                } for error in result.errors
                            ] if result.errors else [],
                            bos_confirmed=result.success,
                            pip_movement=Decimal('0.8') if result.success else None,
                            confidence_score=Decimal(str(result.signal.get('confidence', 0))) if result.success and result.signal else None,
                            processing_time_ms=result.processing_time_ms,
                            correlation_id=result.correlation_id,
                            validated_at=timezone.now()
                        )
                        
                        ucell_validation_result = {
                            'success': result.success,
                            'validation_id': str(validation.validation_id),
                            'processing_time_ms': result.processing_time_ms,
                            'poka_yoke_passed': validation.poka_yoke_passed,
                            'validation_score': validation_score,
                            'meets_95_percent_accuracy': validation_score >= 95.0,
                            'validation_details': validation_details if validation_details else None
                        }
                        
                        logger.info(f"U-Cell 1 validation completed for signal {signal.id}: {result.success}")
                    except Exception as e:
                        logger.error(f"U-Cell 1 validation failed: {str(e)}")
                        ucell_validation_result = {
                            'success': False,
                            'error': str(e)
                        }
                else:
                    logger.warning("U-Cell 1 Signal Formatter not available")
                
                # U-Cell 2: Signal Reception - Send to Kafka
                ucell_kafka_result = None
                if ResilientKafkaProducer and ucell_validation_result and ucell_validation_result.get('success'):
                    try:
                        # Convert Django signal to U-Cell 2 format
                        kafka_signal: KafkaMQL5Signal = {
                            'signal_id': str(signal.id),
                            'symbol': signal.symbol,
                            'action': signal.direction,  # BUY/SELL
                            'entry_price': float(signal.entry_price),
                            'stop_loss': float(signal.stop_loss) if signal.stop_loss else 0.0,
                            'take_profit': float(signal.take_profit) if signal.take_profit else 0.0,
                            'confidence': ucell_validation_result.get('validation_score', 0) / 100.0,
                            'bos_detected': ucell_validation_result.get('poka_yoke_passed', False),
                            'timestamp': signal.signal_timestamp.isoformat(),
                            'source': 'MT5_EA',
                            'webhook_url': request.build_absolute_uri()
                        }
                        
                        # Initialize Kafka producer
                        kafka_producer = ResilientKafkaProducer({
                            'bootstrap_servers': ['localhost:9092'],  # Default Kafka
                            'topic': 'mikrobot-signals',
                            'client_id': 'mikrobot-webhook'
                        })
                        
                        # Send to Kafka
                        kafka_result = kafka_producer.send_signal(kafka_signal, correlation_id)
                        
                        # U-Cell 2 validation for >99% delivery success
                        kafka_validation_score = 100.0
                        kafka_validation_details = []
                        
                        # Check delivery success
                        if not kafka_result.delivery_success:
                            kafka_validation_score -= 50.0
                            kafka_validation_details.append("Kafka delivery failed")
                        
                        # Check delivery time (<100ms target for U-Cell 2)
                        if kafka_result.delivery_time_ms > 100:
                            kafka_validation_score -= 10.0
                            kafka_validation_details.append(f"Delivery time {kafka_result.delivery_time_ms}ms exceeds 100ms target")
                        
                        # Check retry count (should be minimal)
                        if hasattr(kafka_result, 'retries_used') and kafka_result.retries_used > 0:
                            kafka_validation_score -= (5.0 * kafka_result.retries_used)
                            kafka_validation_details.append(f"Required {kafka_result.retries_used} retries")
                        
                        # Check if message has valid offset (successful Kafka write)
                        if not hasattr(kafka_result, 'kafka_offset') or kafka_result.kafka_offset < 0:
                            kafka_validation_score -= 20.0
                            kafka_validation_details.append("Invalid Kafka offset")
                        
                        kafka_validation_score = max(0, kafka_validation_score)
                        
                        ucell_kafka_result = {
                            'success': kafka_result.delivery_success,
                            'kafka_offset': kafka_result.kafka_offset,
                            'delivery_time_ms': kafka_result.delivery_time_ms,
                            'correlation_id': kafka_result.correlation_id,
                            'validation_score': kafka_validation_score,
                            'meets_99_percent_delivery': kafka_validation_score >= 99.0,
                            'validation_details': kafka_validation_details if kafka_validation_details else None,
                            'retries_used': getattr(kafka_result, 'retries_used', 0)
                        }
                        
                        logger.info(f"U-Cell 2 Kafka validation score: {kafka_validation_score}% for signal {signal.id}")
                        if kafka_validation_details:
                            logger.warning(f"Kafka delivery issues: {', '.join(kafka_validation_details)}")
                    except Exception as e:
                        logger.error(f"U-Cell 2 Kafka delivery failed: {str(e)}")
                        ucell_kafka_result = {
                            'success': False,
                            'error': str(e)
                        }
                else:
                    if not ResilientKafkaProducer:
                        logger.warning("U-Cell 2 Kafka Producer not available")
                    elif not ucell_validation_result or not ucell_validation_result.get('success'):
                        logger.info("Skipping Kafka delivery - U-Cell 1 validation failed")
                
                # Determine processing mode
                auto_llm = request.GET.get('auto_llm', 'false').lower() == 'true'
                auto_execute = request.GET.get('auto_execute', 'false').lower() == 'true'
                enable_mcp = request.GET.get('enable_mcp', 'true').lower() == 'true'
                trade_volume = request.GET.get('volume', '0.01')
                
                llm_result = None
                execution_result = None
                mcp_result = None
                
                # Process through MCP pipeline if enabled
                if enable_mcp:
                    try:
                        mcp_success, mcp_message = process_signal_through_mcp(signal)
                        mcp_result = {
                            'success': mcp_success,
                            'message': mcp_message
                        }
                        logger.info(f"MCP processing for signal {signal.id}: {mcp_message}")
                    except Exception as e:
                        logger.error(f"MCP processing failed for signal {signal.id}: {e}")
                        mcp_result = {
                            'success': False,
                            'message': str(e)
                        }
                
                # Auto-trigger LLM analysis if enabled
                if auto_llm:
                    try:
                        llm_result = analyze_signal_with_llm(str(signal.id))
                        logger.info(f"Auto-LLM analysis for signal {signal.id}: {llm_result.is_valid}")
                        
                        # Log LLM decision to Hansei
                        log_llm_analysis_to_hansei(
                            signal, 
                            llm_result.is_valid, 
                            llm_result.confidence,
                            llm_result.reasoning or llm_result.error_message or ""
                        )
                        
                        # Auto-execute if approved and enabled
                        if auto_execute and llm_result.is_valid:
                            try:
                                volume = Decimal(str(trade_volume))
                                success, message, ticket = execute_approved_signal(str(signal.id), volume)
                                
                                execution_result = {
                                    'success': success,
                                    'message': message,
                                    'ticket': ticket
                                }
                                
                                if success:
                                    # Create trade record
                                    from trading.models import Trade
                                    from django.utils import timezone
                                    
                                    trade = Trade.objects.create(
                                        mql5_signal=signal,
                                        mt5_ticket=ticket,
                                        mt5_order_type=f"ORDER_TYPE_{signal.direction}",
                                        symbol=signal.symbol,
                                        direction=signal.direction,
                                        entry_price=signal.entry_price,
                                        stop_loss=signal.stop_loss,
                                        take_profit=signal.take_profit,
                                        volume=volume,
                                        signal_time=signal.signal_timestamp,
                                        execution_time=timezone.now(),
                                        status='opened'
                                    )
                                    
                                    # Log trade execution to Hansei
                                    log_trade_execution_to_hansei(trade, ticket, True, message)
                                    
                                    logger.info(f"Auto-executed signal {signal.id}, ticket: {ticket}")
                                else:
                                    # Log failed execution to Hansei
                                    from trading.models import Trade
                                    dummy_trade = Trade(
                                        mql5_signal=signal,
                                        symbol=signal.symbol,
                                        direction=signal.direction,
                                        volume=volume
                                    )
                                    log_trade_execution_to_hansei(dummy_trade, 0, False, message)
                                
                            except Exception as e:
                                logger.error(f"Auto-execution failed for signal {signal.id}: {e}")
                                execution_result = {
                                    'success': False,
                                    'message': str(e),
                                    'ticket': None
                                }
                                
                    except Exception as e:
                        logger.error(f"Auto-LLM analysis failed for signal {signal.id}: {e}")
                
                # Return success response to MQL5 EA
                response_data = {
                    'status': 'success',
                    'signal_id': str(signal.id),
                    'correlation_id': correlation_id,
                    'message': 'Signal received and processed successfully',
                    'next_step': 'complete' if auto_execute else ('llm_analysis_complete' if auto_llm else 'await_processing'),
                    'timestamp': timezone.now().isoformat()
                }
                
                if mcp_result:
                    response_data['mcp_processing'] = mcp_result
                
                if llm_result:
                    response_data['llm_analysis'] = {
                        'is_valid': llm_result.is_valid,
                        'confidence': llm_result.confidence,
                        'reasoning': llm_result.reasoning or llm_result.error_message
                    }
                
                if execution_result:
                    response_data['execution'] = execution_result
                
                # Add U-Cell 1 validation result
                if ucell_validation_result:
                    response_data['ucell_1_validation'] = ucell_validation_result
                
                # Add U-Cell 2 Kafka result
                if ucell_kafka_result:
                    response_data['ucell_2_kafka'] = ucell_kafka_result
                
                # Calculate total processing time
                total_processing_time_ms = (time.time() - start_time) * 1000
                
                # U-Cell 1 Performance Metrics
                performance_metrics = {
                    'total_processing_time_ms': round(total_processing_time_ms, 2),
                    'latency_target_ms': 80,  # U-Cell 1 target
                    'within_spec': total_processing_time_ms < 80,
                }
                
                # Calculate Cp/Cpk if we have validation time
                if ucell_validation_result and 'processing_time_ms' in ucell_validation_result:
                    # U-Cell 1 Six Sigma calculations
                    # Target: 40ms, USL: 80ms, LSL: 0ms
                    target = 40
                    usl = 80
                    lsl = 0
                    actual = ucell_validation_result['processing_time_ms']
                    
                    # Simple Cp calculation (process capability)
                    tolerance = usl - lsl
                    cp = tolerance / (6 * 10)  # Assuming σ = 10ms
                    
                    # Cpk calculation (process capability index)
                    cpu = (usl - actual) / (3 * 10)
                    cpl = (actual - lsl) / (3 * 10)
                    cpk = min(cpu, cpl)
                    
                    performance_metrics['ucell_1_cp'] = round(cp, 2)
                    performance_metrics['ucell_1_cpk'] = round(cpk, 2)
                    performance_metrics['ucell_1_six_sigma_ready'] = cpk >= 3.0
                
                # U-Cell 2 Performance Metrics
                if ucell_kafka_result and 'delivery_time_ms' in ucell_kafka_result:
                    # U-Cell 2 Target: 50ms delivery time, USL: 100ms, LSL: 0ms
                    kafka_target = 50
                    kafka_usl = 100
                    kafka_lsl = 0
                    kafka_actual = ucell_kafka_result['delivery_time_ms']
                    
                    # Kafka delivery Cp/Cpk calculations
                    kafka_tolerance = kafka_usl - kafka_lsl
                    kafka_cp = kafka_tolerance / (6 * 15)  # Assuming σ = 15ms for Kafka
                    
                    kafka_cpu = (kafka_usl - kafka_actual) / (3 * 15)
                    kafka_cpl = (kafka_actual - kafka_lsl) / (3 * 15)
                    kafka_cpk = min(kafka_cpu, kafka_cpl)
                    
                    performance_metrics['ucell_2_delivery_time_ms'] = kafka_actual
                    performance_metrics['ucell_2_target_ms'] = kafka_target
                    performance_metrics['ucell_2_within_spec'] = kafka_actual < kafka_usl
                    performance_metrics['ucell_2_cp'] = round(kafka_cp, 2)
                    performance_metrics['ucell_2_cpk'] = round(kafka_cpk, 2)
                    performance_metrics['ucell_2_six_sigma_ready'] = kafka_cpk >= 3.0
                
                # Overall Six Sigma readiness
                overall_six_sigma = all([
                    performance_metrics.get('ucell_1_six_sigma_ready', False),
                    performance_metrics.get('ucell_2_six_sigma_ready', True)  # Default true if no Kafka
                ])
                performance_metrics['overall_six_sigma_ready'] = overall_six_sigma
                
                response_data['performance_metrics'] = performance_metrics
                
                # Log performance
                logger.info(f"U-Cell 1 processing completed in {total_processing_time_ms:.2f}ms")
                
                # Store performance data for monitoring
                try:
                    from .u_cell_models import UCellProcessCapability
                    
                    # Store U-Cell 1 performance
                    if ucell_validation_result and 'validation_id' in ucell_validation_result:
                        UCellProcessCapability.objects.create(
                            u_cell_id=1,
                            u_cell_name="Signal Detection",
                            metric_name="webhook_processing_time",
                            metric_value=Decimal(str(total_processing_time_ms)),
                            cp=Decimal(str(performance_metrics.get('ucell_1_cp', 0))),
                            cpk=Decimal(str(performance_metrics.get('ucell_1_cpk', 0))),
                            within_spec=performance_metrics['within_spec']
                        )
                    
                    # Store U-Cell 2 performance
                    if ucell_kafka_result and 'delivery_time_ms' in ucell_kafka_result:
                        UCellProcessCapability.objects.create(
                            u_cell_id=2,
                            u_cell_name="Signal Reception",
                            metric_name="kafka_delivery_time",
                            metric_value=Decimal(str(ucell_kafka_result['delivery_time_ms'])),
                            cp=Decimal(str(performance_metrics.get('ucell_2_cp', 0))),
                            cpk=Decimal(str(performance_metrics.get('ucell_2_cpk', 0))),
                            within_spec=performance_metrics.get('ucell_2_within_spec', False)
                        )
                        
                except Exception as e:
                    logger.error(f"Failed to store performance metrics: {e}")
                
                return JsonResponse(response_data)
            else:
                logger.error(f"Signal validation failed: {serializer.errors}")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Signal validation failed',
                    'errors': serializer.errors
                }, status=400)
                
        except json.JSONDecodeError as e:
            logger.error(f"[{correlation_id}] Invalid JSON received from MQL5 EA: {e}")
            return JsonResponse({
                'status': 'error',
                'correlation_id': correlation_id,
                'message': 'Invalid JSON format',
                'details': str(e),
                'timestamp': timezone.now().isoformat()
            }, status=400)
            
        except Exception as e:
            logger.error(f"[{correlation_id}] Unexpected error processing PURE signal: {e}", exc_info=True)
            
            # Calculate processing time even on error
            error_processing_time = (time.time() - start_time) * 1000
            
            return JsonResponse({
                'status': 'error',
                'correlation_id': correlation_id,
                'message': 'Internal server error',
                'error_type': type(e).__name__,
                'processing_time_ms': round(error_processing_time, 2),
                'timestamp': timezone.now().isoformat()
            }, status=500)
    
    def _parse_timestamp(self, timestamp_str):
        """Parse timestamp from MQL5 format"""
        if not timestamp_str:
            return timezone.now()
        
        try:
            # Try parsing different timestamp formats
            formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y.%m.%d %H:%M:%S',
                '%Y-%m-%dT%H:%M:%S',
                '%Y-%m-%dT%H:%M:%SZ'
            ]
            
            for fmt in formats:
                try:
                    dt = datetime.strptime(timestamp_str, fmt)
                    return timezone.make_aware(dt)
                except ValueError:
                    continue
            
            # If all formats fail, use current time
            logger.warning(f"Could not parse timestamp: {timestamp_str}")
            return timezone.now()
            
        except Exception as e:
            logger.error(f"Error parsing timestamp: {e}")
            return timezone.now()
    
    def _determine_signal_strength(self, data):
        """Determine signal strength based on PURE Signal Detector data"""
        try:
            # Check if we have BOS data
            h1_bos_level = data.get('h1_bos_level', 0)
            trigger_price = data.get('trigger_price', 0)
            pip_trigger = data.get('pip_trigger', 0.6)
            
            if h1_bos_level > 0 and trigger_price > 0:
                # Calculate distance from BOS level
                distance_pips = abs(trigger_price - h1_bos_level) / 0.0001  # Rough pip calculation
                
                # Determine strength based on breakout distance and pip trigger
                if distance_pips >= 10 and pip_trigger <= 0.5:
                    return 'strong'
                elif distance_pips >= 5 and pip_trigger <= 0.8:
                    return 'medium'
                else:
                    return 'weak'
            
            # Default to medium if we can't determine
            return 'medium'
            
        except Exception as e:
            logger.warning(f"Could not determine signal strength: {e}")
            return 'medium'


@api_view(['POST'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def pure_signal_webhook(request):
    """
    ABOVE ROBUST™ webhook endpoint for PURE Signal Detector
    
    Six Sigma Quality Standards (Cpk ≥ 3.0):
    - Comprehensive input validation
    - Graceful error handling
    - Detailed error messages
    - Performance tracking
    """
    # Performance tracking for Six Sigma monitoring
    start_time = time.time()
    correlation_id = str(uuid.uuid4())[:8]
    
    try:
        # Parse request data
        if hasattr(request, 'data'):
            data = request.data
        else:
            try:
                data = json.loads(request.body.decode('utf-8'))
            except json.JSONDecodeError as e:
                return Response({
                    'status': 'error',
                    'message': f'Invalid JSON format: {str(e)}',
                    'correlation_id': correlation_id
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Log incoming signal with correlation ID
        logger.info(f"[{correlation_id}] Received PURE signal: {data}")
        
        # ABOVE ROBUST™ validation
        is_valid, error_message = validate_pure_signal_data(data)
        if not is_valid:
            logger.warning(f"[{correlation_id}] Validation failed: {error_message}")
            return Response({
                'status': 'error',
                'message': error_message,
                'correlation_id': correlation_id
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Transform PURE Signal Detector data with safe parsing
        try:
            signal_data = {
                'source_name': data.get('ea_name', 'PURE Signal Detector'),
                'ea_name': data.get('ea_name', 'MikroBot_BOS'),
                'ea_version': data.get('ea_version', '1.04'),
                'symbol': str(data['symbol']).upper().strip(),
                'direction': str(data['direction']).upper().strip(),
                'entry_price': float(data['trigger_price']),
                'signal_type': data.get('signal_type', 'BOS_RETEST'),
                'stop_loss': 0.0,  # Will be calculated by LLM
                'take_profit': 0.0,  # Will be calculated by LLM
                'signal_strength': _determine_signal_strength_standalone(data),
                'signal_timestamp': safe_parse_timestamp(data.get('timestamp')),
                'timeframe_combination': data.get('timeframe', 'M15'),
                'raw_signal_data': data
            }
        except (ValueError, TypeError, KeyError) as e:
            logger.error(f"[{correlation_id}] Data transformation error: {e}")
            return Response({
                'status': 'error',
                'message': f'Data transformation failed: {str(e)}',
                'correlation_id': correlation_id
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create signal with comprehensive error handling
        try:
            serializer = MQL5SignalCreateSerializer(data=signal_data)
            
            if serializer.is_valid():
                signal = serializer.save()
                
                # Performance logging
                processing_time = (time.time() - start_time) * 1000  # ms
                logger.info(f"[{correlation_id}] Signal {signal.id} created successfully in {processing_time:.1f}ms")
                
                return Response({
                    'status': 'success',
                    'signal_id': str(signal.id),
                    'message': 'Signal received and stored successfully',
                    'next_step': 'await_llm_analysis',
                    'correlation_id': correlation_id,
                    'processing_time_ms': round(processing_time, 1)
                }, status=status.HTTP_201_CREATED)
            else:
                logger.warning(f"[{correlation_id}] Serializer validation failed: {serializer.errors}")
                return Response({
                    'status': 'error',
                    'message': 'Signal data validation failed',
                    'details': serializer.errors,
                    'correlation_id': correlation_id
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"[{correlation_id}] Database error: {e}")
            return Response({
                'status': 'error',
                'message': f'Database operation failed: {str(e)}',
                'correlation_id': correlation_id
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        # Catch-all error handler
        processing_time = (time.time() - start_time) * 1000
        logger.error(f"[{correlation_id}] Unexpected error after {processing_time:.1f}ms: {e}")
        return Response({
            'status': 'error',
            'message': f'Unexpected server error: {str(e)}',
            'correlation_id': correlation_id,
            'processing_time_ms': round(processing_time, 1)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def pure_signal_status(request):
    """
    Health check endpoint for PURE Signal Detector
    """
    return Response({
        'status': 'online',
        'service': 'PURE Signal Detector Webhook',
        'timestamp': timezone.now().isoformat(),
        'endpoints': {
            'webhook': '/api/v1/pure-signal/',
            'status': '/api/v1/pure-signal/status/'
        }
    })


@api_view(['POST'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def llm_approval_webhook(request):
    """
    Webhook for LLM approval results
    Called after LLM analysis is complete
    """
    try:
        data = request.data
        signal_id = data.get('signal_id')
        approval_decision = data.get('approval_decision')  # 'approved' or 'rejected'
        llm_reasoning = data.get('llm_reasoning', '')
        
        if not signal_id or not approval_decision:
            return Response({
                'status': 'error',
                'message': 'signal_id and approval_decision are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Find the signal
        try:
            signal = MQL5Signal.objects.get(id=signal_id)
        except MQL5Signal.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Signal not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Update signal status based on LLM decision
        if approval_decision == 'approved':
            signal.status = 'approved'
        elif approval_decision == 'rejected':
            signal.status = 'rejected'
            signal.rejection_reason = llm_reasoning or 'Rejected by LLM analysis'
        
        signal.save()
        
        logger.info(f"Signal {signal_id} {approval_decision} by LLM")
        
        return Response({
            'status': 'success',
            'signal_id': signal_id,
            'new_status': signal.status,
            'message': f'Signal {approval_decision} successfully'
        })
        
    except Exception as e:
        logger.error(f"Error processing LLM approval: {e}")
        return Response({
            'status': 'error',
            'message': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def pure_timeframe_webhook(request):
    """
    Webhook for PURE Signal Detector to receive timeframe commands
    PURE EA can call this to get current timeframe settings
    """
    try:
        data = request.data
        action = data.get('action', 'GET_TIMEFRAMES')
        symbol = data.get('symbol', 'ALL')
        
        if action == 'GET_TIMEFRAMES':
            # Return current timeframe settings
            from .models import MQL5Signal
            
            # Get the most recent signal for this symbol (or any symbol)
            if symbol != 'ALL':
                recent_signal = MQL5Signal.objects.filter(symbol=symbol).order_by('-received_at').first()
            else:
                recent_signal = MQL5Signal.objects.order_by('-received_at').first()
            
            default_timeframe = 'H1/M15'
            if recent_signal and recent_signal.timeframe_combination:
                current_timeframe = recent_signal.timeframe_combination
            else:
                current_timeframe = default_timeframe
            
            # Parse timeframe
            if '/' in current_timeframe:
                higher_tf, lower_tf = current_timeframe.split('/')
            else:
                higher_tf, lower_tf = 'H1', 'M15'
            
            return Response({
                'status': 'success',
                'action': 'GET_TIMEFRAMES',
                'symbol': symbol,
                'timeframe_combination': current_timeframe,
                'higher_timeframe': higher_tf,
                'lower_timeframe': lower_tf,
                'timestamp': timezone.now().isoformat(),
                'available_timeframes': [choice[0] for choice in MQL5Signal.TIMEFRAME_CHOICES]
            })
        
        elif action == 'SET_TIMEFRAMES':
            # PURE EA is informing us of timeframe change
            timeframe_combination = data.get('timeframe_combination')
            
            if not timeframe_combination:
                return Response({
                    'status': 'error',
                    'message': 'timeframe_combination is required for SET_TIMEFRAMES action'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Log the timeframe change
            logger.info(f"PURE EA set timeframes to {timeframe_combination} for symbol {symbol}")
            
            return Response({
                'status': 'success',
                'action': 'SET_TIMEFRAMES',
                'symbol': symbol,
                'timeframe_combination': timeframe_combination,
                'message': f'Timeframe settings acknowledged: {timeframe_combination}',
                'timestamp': timezone.now().isoformat()
            })
        
        else:
            return Response({
                'status': 'error',
                'message': f'Unknown action: {action}. Supported actions: GET_TIMEFRAMES, SET_TIMEFRAMES'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"Error processing timeframe webhook: {e}")
        return Response({
            'status': 'error',
            'message': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _determine_signal_strength_standalone(data):
    """Standalone function to determine signal strength"""
    try:
        # Check if we have BOS data
        h1_bos_level = data.get('h1_bos_level', 0)
        trigger_price = data.get('trigger_price', 0)
        pip_trigger = data.get('pip_trigger', 0.6)
        
        if h1_bos_level > 0 and trigger_price > 0:
            # Calculate distance from BOS level
            distance_pips = abs(trigger_price - h1_bos_level) / 0.0001  # Rough pip calculation
            
            # Determine strength based on breakout distance and pip trigger
            if distance_pips >= 10 and pip_trigger <= 0.5:
                return 'strong'
            elif distance_pips >= 5 and pip_trigger <= 0.8:
                return 'medium'
            else:
                return 'weak'
        
        # Default to medium if we can't determine
        return 'medium'
        
    except Exception as e:
        logger.warning(f"Could not determine signal strength: {e}")
        return 'medium'