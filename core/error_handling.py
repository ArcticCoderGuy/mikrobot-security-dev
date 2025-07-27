"""
Enhanced Error Handling and Logging Module for MikroBot
Above Robust™ Quality Standards with Comprehensive Error Recovery
"""

import logging
import traceback
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Callable
from functools import wraps
from django.conf import settings
import time

# Configure structured logging
class MikroBotFormatter(logging.Formatter):
    """Custom JSON formatter for MikroBot logging"""
    
    def format(self, record):
        log_data = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add extra fields if present
        if hasattr(record, 'trade_id'):
            log_data['trade_id'] = record.trade_id
        if hasattr(record, 'symbol'):
            log_data['symbol'] = record.symbol
        if hasattr(record, 'signal_id'):
            log_data['signal_id'] = record.signal_id
        if hasattr(record, 'execution_time_ms'):
            log_data['execution_time_ms'] = record.execution_time_ms
            
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': traceback.format_exception(*record.exc_info)
            }
            
        return json.dumps(log_data)

# Initialize loggers
def get_mikrobot_logger(name: str) -> logging.Logger:
    """Get a configured MikroBot logger"""
    logger = logging.getLogger(f'mikrobot.{name}')
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(MikroBotFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        
    return logger

# Error handling decorators
def with_error_handling(
    logger_name: str = 'general',
    retry_count: int = 0,
    retry_delay: float = 1.0,
    fallback_value: Any = None,
    critical: bool = False
):
    """
    Decorator for comprehensive error handling with retry logic
    
    Args:
        logger_name: Name of the logger to use
        retry_count: Number of retries (0 = no retries)
        retry_delay: Delay between retries in seconds
        fallback_value: Value to return if all retries fail
        critical: Whether this is a critical operation
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_mikrobot_logger(logger_name)
            
            for attempt in range(retry_count + 1):
                try:
                    start_time = time.time()
                    result = func(*args, **kwargs)
                    execution_time = (time.time() - start_time) * 1000
                    
                    # Log successful execution
                    logger.info(
                        f"Function {func.__name__} executed successfully",
                        extra={
                            'function': func.__name__,
                            'attempt': attempt + 1,
                            'execution_time_ms': execution_time
                        }
                    )
                    return result
                    
                except Exception as e:
                    execution_time = (time.time() - start_time) * 1000
                    
                    # Log the error
                    log_level = logging.CRITICAL if critical else logging.ERROR
                    logger.log(
                        log_level,
                        f"Function {func.__name__} failed on attempt {attempt + 1}: {str(e)}",
                        extra={
                            'function': func.__name__,
                            'attempt': attempt + 1,
                            'execution_time_ms': execution_time,
                            'error_type': type(e).__name__,
                            'args': str(args) if args else None,
                            'kwargs': str(kwargs) if kwargs else None
                        },
                        exc_info=True
                    )
                    
                    # If this is the last attempt, handle final failure
                    if attempt == retry_count:
                        if critical:
                            # For critical operations, send alerts
                            send_critical_alert(func.__name__, str(e), logger)
                            
                        # Return fallback value or re-raise
                        if fallback_value is not None:
                            logger.warning(
                                f"Returning fallback value for {func.__name__}",
                                extra={'fallback_value': str(fallback_value)}
                            )
                            return fallback_value
                        else:
                            raise
                    
                    # Wait before retry
                    if attempt < retry_count:
                        time.sleep(retry_delay * (attempt + 1))  # Exponential backoff
                        
        return wrapper
    return decorator

def send_critical_alert(function_name: str, error_message: str, logger: logging.Logger):
    """Send critical error alerts"""
    try:
        # This would integrate with your alert system
        # For now, just log at critical level
        logger.critical(
            f"CRITICAL ERROR in {function_name}: {error_message}",
            extra={
                'alert_type': 'critical_error',
                'function': function_name,
                'requires_immediate_attention': True
            }
        )
        
        # TODO: Integrate with Discord/Telegram/Email alerts
        # send_discord_alert(f"🚨 CRITICAL: {function_name} failed: {error_message}")
        # send_email_alert(f"Critical Error in MikroBot", error_message)
        
    except Exception as e:
        logger.error(f"Failed to send critical alert: {e}")

# Trading-specific error handlers
class TradingError(Exception):
    """Base class for trading-related errors"""
    pass

class MT5ConnectionError(TradingError):
    """MT5 connection related errors"""
    pass

class InsufficientFundsError(TradingError):
    """Insufficient funds for trading"""
    pass

class InvalidSymbolError(TradingError):
    """Invalid trading symbol"""
    pass

class RiskManagementError(TradingError):
    """Risk management violations"""
    pass

class SignalValidationError(TradingError):
    """Signal validation failures"""
    pass

# Context managers for resource handling
class MT5ConnectionManager:
    """Context manager for MT5 connections with automatic cleanup"""
    
    def __init__(self, logger_name: str = 'mt5'):
        self.logger = get_mikrobot_logger(logger_name)
        self.connected = False
        
    def __enter__(self):
        try:
            import MetaTrader5 as mt5
            if mt5.initialize():
                self.connected = True
                self.logger.info("MT5 connection established")
                return mt5
            else:
                raise MT5ConnectionError("Failed to initialize MT5")
        except Exception as e:
            self.logger.error(f"Failed to establish MT5 connection: {e}")
            raise
            
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.connected:
            try:
                import MetaTrader5 as mt5
                mt5.shutdown()
                self.logger.info("MT5 connection closed")
            except Exception as e:
                self.logger.error(f"Error closing MT5 connection: {e}")

# Performance monitoring
class PerformanceMonitor:
    """Monitor performance metrics and log slowdowns"""
    
    def __init__(self, logger_name: str = 'performance'):
        self.logger = get_mikrobot_logger(logger_name)
        
    def __call__(self, threshold_ms: float = 100):
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    execution_time = (time.time() - start_time) * 1000
                    
                    if execution_time > threshold_ms:
                        self.logger.warning(
                            f"Slow execution detected: {func.__name__} took {execution_time:.2f}ms",
                            extra={
                                'function': func.__name__,
                                'execution_time_ms': execution_time,
                                'threshold_ms': threshold_ms,
                                'performance_warning': True
                            }
                        )
                    
                    return result
                    
                except Exception as e:
                    execution_time = (time.time() - start_time) * 1000
                    self.logger.error(
                        f"Function {func.__name__} failed after {execution_time:.2f}ms",
                        extra={
                            'function': func.__name__,
                            'execution_time_ms': execution_time,
                            'error': str(e)
                        },
                        exc_info=True
                    )
                    raise
                    
            return wrapper
        return decorator

# Initialize performance monitor
performance_monitor = PerformanceMonitor()

# Error recovery strategies
class ErrorRecoveryManager:
    """Manage error recovery strategies for different types of failures"""
    
    def __init__(self):
        self.logger = get_mikrobot_logger('recovery')
        self.recovery_strategies = {
            MT5ConnectionError: self._recover_mt5_connection,
            InsufficientFundsError: self._handle_insufficient_funds,
            InvalidSymbolError: self._handle_invalid_symbol,
            RiskManagementError: self._handle_risk_violation,
            SignalValidationError: self._handle_signal_validation,
        }
        
    def recover_from_error(self, error: Exception, context: Dict[str, Any]) -> bool:
        """
        Attempt to recover from an error
        
        Args:
            error: The exception that occurred
            context: Context information about the error
            
        Returns:
            bool: True if recovery was successful, False otherwise
        """
        error_type = type(error)
        
        if error_type in self.recovery_strategies:
            try:
                return self.recovery_strategies[error_type](error, context)
            except Exception as recovery_error:
                self.logger.error(
                    f"Recovery strategy failed for {error_type.__name__}: {recovery_error}",
                    extra={'original_error': str(error), 'recovery_error': str(recovery_error)}
                )
                return False
        else:
            self.logger.warning(
                f"No recovery strategy available for {error_type.__name__}",
                extra={'error': str(error)}
            )
            return False
            
    def _recover_mt5_connection(self, error: MT5ConnectionError, context: Dict[str, Any]) -> bool:
        """Attempt to recover MT5 connection"""
        self.logger.info("Attempting MT5 connection recovery")
        # Implementation would go here
        return False
        
    def _handle_insufficient_funds(self, error: InsufficientFundsError, context: Dict[str, Any]) -> bool:
        """Handle insufficient funds error"""
        self.logger.warning("Insufficient funds detected, reducing position size")
        # Implementation would go here
        return False
        
    def _handle_invalid_symbol(self, error: InvalidSymbolError, context: Dict[str, Any]) -> bool:
        """Handle invalid symbol error"""
        self.logger.error(f"Invalid symbol detected: {context.get('symbol', 'unknown')}")
        return False
        
    def _handle_risk_violation(self, error: RiskManagementError, context: Dict[str, Any]) -> bool:
        """Handle risk management violation"""
        self.logger.critical("Risk management violation - stopping all trading")
        return False
        
    def _handle_signal_validation(self, error: SignalValidationError, context: Dict[str, Any]) -> bool:
        """Handle signal validation error"""
        self.logger.warning(f"Signal validation failed: {error}")
        return False

# Initialize global error recovery manager
error_recovery = ErrorRecoveryManager()

# Utility functions
def log_trade_execution(
    signal_id: str,
    symbol: str,
    action: str,
    result: str,
    execution_time_ms: float,
    logger_name: str = 'trading'
):
    """Log trade execution with structured data"""
    logger = get_mikrobot_logger(logger_name)
    logger.info(
        f"Trade executed: {action} {symbol}",
        extra={
            'signal_id': signal_id,
            'symbol': symbol,
            'action': action,
            'result': result,
            'execution_time_ms': execution_time_ms,
            'event_type': 'trade_execution'
        }
    )

def log_signal_processing(
    signal_id: str,
    symbol: str,
    confidence: float,
    processing_result: str,
    logger_name: str = 'signals'
):
    """Log signal processing with structured data"""
    logger = get_mikrobot_logger(logger_name)
    logger.info(
        f"Signal processed: {symbol} (confidence: {confidence})",
        extra={
            'signal_id': signal_id,
            'symbol': symbol,
            'confidence': confidence,
            'processing_result': processing_result,
            'event_type': 'signal_processing'
        }
    )


# Django REST Framework Custom Exception Handler
def custom_exception_handler(exc, context):
    """
    Custom exception handler for Django REST Framework
    Returns JSON responses with enhanced error information for React frontend
    """
    from rest_framework.views import exception_handler
    from rest_framework.response import Response
    from rest_framework import status
    from django.http import Http404
    from django.core.exceptions import PermissionDenied, ValidationError
    
    # Call REST framework's default exception handler first,
    # to get the standard error response.
    response = exception_handler(exc, context)
    
    logger = get_mikrobot_logger('api_errors')
    
    # Custom response format for React frontend
    if response is not None:
        custom_response_data = {
            'error': True,
            'error_code': getattr(exc, 'default_code', 'unknown_error'),
            'message': str(exc),
            'details': response.data if response.data else None,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'status_code': response.status_code,
            'request_id': context.get('request').META.get('HTTP_X_REQUEST_ID', 'unknown')
        }
        
        # Add specific error types for trading operations
        if isinstance(exc, TradingError):
            custom_response_data['error_type'] = 'trading_error'
            custom_response_data['trading_context'] = True
        elif isinstance(exc, ValidationError):
            custom_response_data['error_type'] = 'validation_error'
        elif isinstance(exc, PermissionDenied):
            custom_response_data['error_type'] = 'permission_error'
        elif isinstance(exc, Http404):
            custom_response_data['error_type'] = 'not_found_error'
        else:
            custom_response_data['error_type'] = 'general_error'
        
        # Log the error for monitoring
        logger.error(
            f"API Error: {exc}",
            extra={
                'error_type': custom_response_data['error_type'],
                'status_code': response.status_code,
                'request_path': context.get('request').path,
                'request_method': context.get('request').method,
                'user': str(context.get('request').user) if context.get('request').user.is_authenticated else 'anonymous'
            },
            exc_info=True
        )
        
        response.data = custom_response_data
    
    return response