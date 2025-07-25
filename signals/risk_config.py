"""
Risk Management Configuration for MikroBot Trading System

This module defines standardized risk management parameters that are used
across the entire signal flow: MQL5 EA → Django → MCP → LLM Agent

Author: NorthFox1975 - FoxInTheCode.fi
Version: 1.0
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# CORE RISK MANAGEMENT CONSTANTS
# ============================================================================

# Fibonacci-based Stop Loss (28.6% retracement level)
FIBONACCI_SL = 0.28

# ADX (Average Directional Index) threshold for trend strength
ADX_THRESHOLD = 25

# ATR (Average True Range) multiplier for position sizing
ATR_MULTIPLIER = 1.5

# Minimum stop loss in pips to avoid broker limitations
MIN_STOP_LOSS_PIPS = 4

# Default Risk:Reward ratio (1:1.5 = optimal between conservative and aggressive)
DEFAULT_RR_RATIO = 1.5

# Maximum allowed Risk:Reward ratio
MAX_RR_RATIO = 5.0

# Minimum allowed Risk:Reward ratio
MIN_RR_RATIO = 1.0

# ============================================================================
# TIMEFRAME-SPECIFIC RISK PROFILES
# ============================================================================

TIMEFRAME_RISK_PROFILES = {
    'D1/H4': {
        'max_risk_percent': 2.0,
        'preferred_rr_ratio': 2.0,
        'min_stop_loss_pips': 15,
        'atr_multiplier': 2.0,
        'adx_threshold': 30
    },
    'H4/H1': {
        'max_risk_percent': 1.8,
        'preferred_rr_ratio': 1.8,
        'min_stop_loss_pips': 12,
        'atr_multiplier': 1.8,
        'adx_threshold': 28
    },
    'H1/M15': {
        'max_risk_percent': 1.5,
        'preferred_rr_ratio': 1.5,
        'min_stop_loss_pips': 8,
        'atr_multiplier': 1.5,
        'adx_threshold': 25
    },
    'M15/M5': {
        'max_risk_percent': 1.2,
        'preferred_rr_ratio': 1.3,
        'min_stop_loss_pips': 6,
        'atr_multiplier': 1.3,
        'adx_threshold': 22
    },
    'M15/M3': {
        'max_risk_percent': 1.0,
        'preferred_rr_ratio': 1.2,
        'min_stop_loss_pips': 5,
        'atr_multiplier': 1.2,
        'adx_threshold': 20
    },
    'M5/M1': {
        'max_risk_percent': 0.8,
        'preferred_rr_ratio': 1.1,
        'min_stop_loss_pips': 4,
        'atr_multiplier': 1.0,
        'adx_threshold': 18
    }
}

# ============================================================================
# SYMBOL-SPECIFIC RISK ADJUSTMENTS
# ============================================================================

SYMBOL_RISK_ADJUSTMENTS = {
    # Major pairs - standard risk
    'EURUSD': {'risk_multiplier': 1.0, 'min_pips': 4},
    'GBPUSD': {'risk_multiplier': 1.0, 'min_pips': 4},
    'USDCHF': {'risk_multiplier': 1.0, 'min_pips': 4},
    'USDJPY': {'risk_multiplier': 1.0, 'min_pips': 4},
    
    # Volatile pairs - reduced risk
    'GBPJPY': {'risk_multiplier': 0.8, 'min_pips': 6},
    'EURJPY': {'risk_multiplier': 0.8, 'min_pips': 6},
    'AUDJPY': {'risk_multiplier': 0.8, 'min_pips': 6},
    
    # Exotic pairs - significantly reduced risk
    'EURTRY': {'risk_multiplier': 0.5, 'min_pips': 10},
    'USDZAR': {'risk_multiplier': 0.5, 'min_pips': 10},
    'USDMXN': {'risk_multiplier': 0.5, 'min_pips': 10},
}

# ============================================================================
# RISK CONFIGURATION DATACLASS
# ============================================================================

@dataclass
class RiskConfig:
    """Risk management configuration for a specific signal"""
    fibonacci_sl: float
    adx_threshold: float
    atr_multiplier: float
    min_stop_loss_pips: int
    target_rr_ratio: float
    max_risk_percent: float
    symbol: str
    timeframe_combination: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'fibonacci_sl': self.fibonacci_sl,
            'adx_threshold': self.adx_threshold,
            'atr_multiplier': self.atr_multiplier,
            'min_stop_loss_pips': self.min_stop_loss_pips,
            'target_rr_ratio': self.target_rr_ratio,
            'max_risk_percent': self.max_risk_percent,
            'symbol': self.symbol,
            'timeframe_combination': self.timeframe_combination
        }
    
    @classmethod
    def from_signal_data(cls, symbol: str, timeframe_combination: str, 
                        custom_config: Optional[Dict[str, Any]] = None) -> 'RiskConfig':
        """Create RiskConfig from signal data with fallback to defaults"""
        
        # Get timeframe-specific profile
        timeframe_profile = TIMEFRAME_RISK_PROFILES.get(
            timeframe_combination, 
            TIMEFRAME_RISK_PROFILES['H1/M15']  # Default fallback
        )
        
        # Get symbol-specific adjustments
        symbol_adjustment = SYMBOL_RISK_ADJUSTMENTS.get(
            symbol, 
            {'risk_multiplier': 1.0, 'min_pips': MIN_STOP_LOSS_PIPS}
        )
        
        # Apply custom config overrides if provided
        config = custom_config or {}
        
        return cls(
            fibonacci_sl=config.get('fibonacci_sl', FIBONACCI_SL),
            adx_threshold=config.get('adx_threshold', timeframe_profile['adx_threshold']),
            atr_multiplier=config.get('atr_multiplier', timeframe_profile['atr_multiplier']),
            min_stop_loss_pips=config.get('min_stop_loss_pips', 
                                        max(timeframe_profile['min_stop_loss_pips'], 
                                            symbol_adjustment['min_pips'])),
            target_rr_ratio=config.get('target_rr_ratio', timeframe_profile['preferred_rr_ratio']),
            max_risk_percent=config.get('max_risk_percent', 
                                      timeframe_profile['max_risk_percent'] * symbol_adjustment['risk_multiplier']),
            symbol=symbol,
            timeframe_combination=timeframe_combination
        )

# ============================================================================
# RISK VALIDATION FUNCTIONS
# ============================================================================

def validate_risk_parameters(signal_data: Dict[str, Any], risk_config: RiskConfig) -> Dict[str, Any]:
    """
    Validate signal against risk management rules
    
    Returns:
        Dict with validation results and reasoning
    """
    validation_result = {
        'is_valid': True,
        'warnings': [],
        'failures': [],
        'risk_score': 0.0,
        'reasoning': []
    }
    
    # Check ADX threshold
    adx_value = signal_data.get('adx', 0)
    if adx_value > 0:
        if adx_value < risk_config.adx_threshold:
            validation_result['failures'].append(
                f"ADX {adx_value:.1f} below threshold {risk_config.adx_threshold} - weak trend"
            )
            validation_result['is_valid'] = False
        else:
            validation_result['reasoning'].append(
                f"ADX {adx_value:.1f} above threshold {risk_config.adx_threshold} - strong trend confirmed"
            )
    else:
        validation_result['warnings'].append("ADX data not available - unable to validate trend strength")
    
    # Check ATR for position sizing
    atr_value = signal_data.get('atr', 0)
    if atr_value > 0:
        volatility_score = atr_value * risk_config.atr_multiplier
        validation_result['reasoning'].append(
            f"ATR {atr_value:.5f} * {risk_config.atr_multiplier} = {volatility_score:.5f} volatility adjustment"
        )
    else:
        validation_result['warnings'].append("ATR data not available - using default position sizing")
    
    # Check minimum stop loss
    entry_price = signal_data.get('entry_price', 0)
    stop_loss = signal_data.get('stop_loss', 0)
    
    if entry_price > 0 and stop_loss > 0:
        pip_value = get_pip_value(risk_config.symbol)
        stop_distance_pips = abs(entry_price - stop_loss) / pip_value
        
        if stop_distance_pips < risk_config.min_stop_loss_pips:
            validation_result['failures'].append(
                f"Stop loss {stop_distance_pips:.1f} pips below minimum {risk_config.min_stop_loss_pips} pips"
            )
            validation_result['is_valid'] = False
        else:
            validation_result['reasoning'].append(
                f"Stop loss {stop_distance_pips:.1f} pips meets minimum requirement"
            )
    
    # Calculate risk score (0-100, lower is better)
    risk_score = 50.0  # Base score
    
    if validation_result['failures']:
        risk_score += len(validation_result['failures']) * 25
    if validation_result['warnings']:
        risk_score += len(validation_result['warnings']) * 10
    
    validation_result['risk_score'] = min(100.0, risk_score)
    
    return validation_result

def get_pip_value(symbol: str) -> float:
    """Get pip value for symbol (simplified calculation)"""
    if 'JPY' in symbol:
        return 0.01  # JPY pairs
    else:
        return 0.0001  # Major pairs

def calculate_fibonacci_stop_loss(entry_price: float, direction: str, 
                                 swing_high: float, swing_low: float, 
                                 fibonacci_level: float = FIBONACCI_SL) -> float:
    """
    Calculate Fibonacci-based stop loss
    
    Args:
        entry_price: Signal entry price
        direction: 'BUY' or 'SELL'
        swing_high: Recent swing high
        swing_low: Recent swing low
        fibonacci_level: Fibonacci retracement level (default 0.28)
    
    Returns:
        Calculated stop loss price
    """
    swing_range = swing_high - swing_low
    fibonacci_distance = swing_range * fibonacci_level
    
    if direction.upper() == 'BUY':
        # For buy signals, SL below entry using fibonacci retracement
        stop_loss = entry_price - fibonacci_distance
    else:
        # For sell signals, SL above entry using fibonacci retracement
        stop_loss = entry_price + fibonacci_distance
    
    return stop_loss

def calculate_atr_position_size(account_balance: float, risk_percent: float, 
                               atr_value: float, atr_multiplier: float,
                               symbol: str) -> float:
    """
    Calculate position size based on ATR volatility
    
    Args:
        account_balance: Trading account balance
        risk_percent: Percentage of account to risk (e.g., 1.5)
        atr_value: Current ATR value
        atr_multiplier: ATR multiplier from risk config
        symbol: Currency pair symbol
    
    Returns:
        Recommended position size in lots
    """
    risk_amount = account_balance * (risk_percent / 100)
    atr_stop_distance = atr_value * atr_multiplier
    
    # Get pip value and lot size for symbol
    pip_value = get_pip_value(symbol)
    standard_lot_value = 100000  # Standard lot size
    
    # Calculate position size
    stop_distance_pips = atr_stop_distance / pip_value
    pip_cost_per_lot = pip_value * standard_lot_value
    position_size = risk_amount / (stop_distance_pips * pip_cost_per_lot)
    
    # Round to reasonable lot size (0.01 increments)
    position_size = round(position_size, 2)
    
    # Apply minimum and maximum position size limits
    min_lot_size = 0.01
    max_lot_size = 10.0  # Configurable maximum
    
    return max(min_lot_size, min(max_lot_size, position_size))

# ============================================================================
# LOGGING AND DEBUGGING
# ============================================================================

def log_risk_decision(signal_id: str, risk_config: RiskConfig, 
                     validation_result: Dict[str, Any], decision: str):
    """Log risk management decision for audit trail"""
    
    log_entry = {
        'signal_id': signal_id,
        'timestamp': logger.handlers[0].format(logger.makeRecord(
            logger.name, logging.INFO, __file__, 0, "", (), None
        )) if logger.handlers else "N/A",
        'risk_config': risk_config.to_dict(),
        'validation': validation_result,
        'final_decision': decision
    }
    
    logger.info(f"Risk Management Decision - Signal {signal_id}: {decision}")
    logger.debug(f"Risk Config: {risk_config.to_dict()}")
    logger.debug(f"Validation: {validation_result}")
    
    return log_entry

# ============================================================================
# CONFIGURATION HELPERS
# ============================================================================

def get_default_risk_config(symbol: str = "EURUSD", 
                           timeframe_combination: str = "H1/M15") -> RiskConfig:
    """Get default risk configuration for quick testing"""
    return RiskConfig.from_signal_data(symbol, timeframe_combination)

def override_risk_config(base_config: RiskConfig, **overrides) -> RiskConfig:
    """Create new RiskConfig with specific overrides"""
    config_dict = base_config.to_dict()
    config_dict.update(overrides)
    
    return RiskConfig(
        fibonacci_sl=config_dict['fibonacci_sl'],
        adx_threshold=config_dict['adx_threshold'],
        atr_multiplier=config_dict['atr_multiplier'],
        min_stop_loss_pips=config_dict['min_stop_loss_pips'],
        target_rr_ratio=config_dict['target_rr_ratio'],
        max_risk_percent=config_dict['max_risk_percent'],
        symbol=config_dict['symbol'],
        timeframe_combination=config_dict['timeframe_combination']
    )

# ============================================================================
# EXPORT FOR TESTING
# ============================================================================

__all__ = [
    'FIBONACCI_SL', 'ADX_THRESHOLD', 'ATR_MULTIPLIER', 'MIN_STOP_LOSS_PIPS', 
    'DEFAULT_RR_RATIO', 'RiskConfig', 'validate_risk_parameters',
    'calculate_fibonacci_stop_loss', 'calculate_atr_position_size',
    'get_default_risk_config', 'override_risk_config', 'log_risk_decision'
]