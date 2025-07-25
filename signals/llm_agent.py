import json
import logging
import time
from decimal import Decimal
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone

import openai
from django.conf import settings
from django.core.cache import cache

from .models import MQL5Signal
from .risk_config import (
    RiskConfig, validate_risk_parameters, 
    calculate_fibonacci_stop_loss, log_risk_decision,
    FIBONACCI_SL, ADX_THRESHOLD, ATR_MULTIPLIER, 
    MIN_STOP_LOSS_PIPS, DEFAULT_RR_RATIO
)
from .weekly_risk_state import (
    get_rr_strategy_for_llm, calculate_trade_break_even,
    RRStrategy, BreakEvenCalculator
)

logger = logging.getLogger(__name__)


@dataclass
class LLMAnalysisResult:
    """Result of LLM signal analysis"""
    is_valid: bool
    confidence: float
    stop_loss: Optional[Decimal] = None
    take_profit: Optional[Decimal] = None
    break_even_price: Optional[Decimal] = None
    halfway_tp: Optional[Decimal] = None
    rr_strategy_used: Optional[str] = None
    risk_score: Optional[float] = None
    reasoning: Optional[str] = None
    error_message: Optional[str] = None


class LLMSignalAnalyzer:
    """
    LLM-powered signal analysis for PURE Signal Detector signals
    """
    
    def __init__(self, model: str = None):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = model or getattr(settings, 'LLM_CONFIG', {}).get('model', 'gpt-4')
        self.max_retries = getattr(settings, 'LLM_CONFIG', {}).get('max_retries', 3)
        self.timeout = getattr(settings, 'LLM_CONFIG', {}).get('timeout', 30)
        self.rate_limit_delay = 1.0
    
    def analyze_signal(self, signal: MQL5Signal) -> LLMAnalysisResult:
        """
        Analyze signal using LLM and return validation result with SL/TP
        """
        try:
            # Check rate limiting
            if not self._check_rate_limit():
                return LLMAnalysisResult(
                    is_valid=False,
                    confidence=0.0,
                    error_message="Rate limit exceeded"
                )
            
            # Prepare signal data for LLM
            signal_data = self._prepare_signal_data(signal)
            
            # Generate prompt
            prompt = self._create_analysis_prompt(signal_data)
            
            # Call LLM with retry logic
            response = self._call_llm_with_retry(prompt)
            
            if not response:
                return LLMAnalysisResult(
                    is_valid=False,
                    confidence=0.0,
                    error_message="LLM call failed after retries"
                )
            
            # Parse LLM response
            return self._parse_llm_response(response, signal)
            
        except Exception as e:
            logger.error(f"LLM analysis failed for signal {signal.id}: {e}")
            return LLMAnalysisResult(
                is_valid=False,
                confidence=0.0,
                error_message=str(e)
            )
    
    def _check_rate_limit(self) -> bool:
        """Check if we're within rate limits"""
        cache_key = "llm_rate_limit"
        current_count = cache.get(cache_key, 0)
        
        # Allow 100 requests per minute
        rate_limit = getattr(settings, 'LLM_CONFIG', {}).get('rate_limit_per_minute', 100)
        if current_count >= rate_limit:
            return False
        
        cache.set(cache_key, current_count + 1, timeout=60)
        return True
    
    def _prepare_signal_data(self, signal: MQL5Signal) -> Dict:
        """Extract relevant data from signal for LLM analysis with risk management"""
        raw_data = signal.raw_signal_data or {}
        
        # Get timeframe combination from signal
        timeframe_combination = getattr(signal, 'timeframe_combination', 'H1/M15')
        if not timeframe_combination and raw_data:
            timeframe_combination = raw_data.get('timeframe_combination', 'H1/M15')
        
        # Create risk configuration for this signal
        risk_config = RiskConfig.from_signal_data(
            symbol=signal.symbol,
            timeframe_combination=timeframe_combination,
            custom_config=raw_data.get('risk_config', {})
        )
        
        # Get weekly R:R strategy information
        rr_strategy_info = get_rr_strategy_for_llm(signal.symbol, signal.signal_timestamp)
        
        # Prepare base signal data
        signal_data = {
            "symbol": signal.symbol,
            "direction": signal.direction,
            "entry_price": float(signal.entry_price),
            "signal_timestamp": signal.signal_timestamp.isoformat(),
            "signal_strength": signal.signal_strength,
            "timeframe_combination": timeframe_combination,
            "higher_timeframe": getattr(signal, 'timeframe_higher', 'H1'),
            "lower_timeframe": getattr(signal, 'timeframe_lower', 'M15'),
            
            # PURE Signal Detector data
            "h1_bos_level": raw_data.get("h1_bos_level", 0),
            "h1_bos_direction": raw_data.get("h1_bos_direction", ""),
            "m15_break_high": raw_data.get("m15_break_high", 0),
            "m15_break_low": raw_data.get("m15_break_low", 0),
            "pip_trigger": raw_data.get("pip_trigger", 0.6),
            
            # Risk management indicators (with fallbacks)
            "atr": raw_data.get("atr", 0),
            "adx": raw_data.get("adx", 0),
            "swing_high": raw_data.get("swing_high", 0),
            "swing_low": raw_data.get("swing_low", 0),
            
            # Current R:R ratio
            "current_rr_ratio": signal.calculate_risk_reward_ratio(),
            
            # Risk configuration
            "risk_config": risk_config.to_dict(),
            
            # Weekly R:R strategy information
            "rr_strategy": rr_strategy_info
        }
        
        # Apply risk validation
        validation_result = validate_risk_parameters(signal_data, risk_config)
        signal_data["risk_validation"] = validation_result
        
        # Log missing indicators
        missing_indicators = []
        if signal_data["atr"] == 0:
            missing_indicators.append("ATR")
        if signal_data["adx"] == 0:
            missing_indicators.append("ADX")
        if signal_data["swing_high"] == 0 or signal_data["swing_low"] == 0:
            missing_indicators.append("Swing levels")
        
        if missing_indicators:
            logger.warning(f"Signal {signal.id} missing indicators: {', '.join(missing_indicators)}")
            signal_data["missing_indicators"] = missing_indicators
        
        return signal_data
    
    def _create_analysis_prompt(self, signal_data: Dict) -> str:
        """Create analysis prompt for LLM with comprehensive risk management"""
        risk_config = signal_data.get('risk_config', {})
        missing_indicators = signal_data.get('missing_indicators', [])
        risk_validation = signal_data.get('risk_validation', {})
        rr_strategy = signal_data.get('rr_strategy', {})
        
        # Format missing indicators warning
        missing_warning = ""
        if missing_indicators:
            missing_warning = f"\n⚠️ MISSING INDICATORS: {', '.join(missing_indicators)}"
        
        # Format risk validation results
        risk_status = ""
        if risk_validation.get('warnings'):
            risk_status += f"\n⚠️ WARNINGS: {'; '.join(risk_validation['warnings'])}"
        if risk_validation.get('failures'):
            risk_status += f"\n❌ FAILURES: {'; '.join(risk_validation['failures'])}"
        
        return f"""
Analyze this PURE Signal Detector trading signal with comprehensive risk assessment:

SIGNAL DATA:
- Symbol: {signal_data['symbol']}
- Direction: {signal_data['direction']}
- Entry Price: {signal_data['entry_price']}
- Timeframe: {signal_data['timeframe_combination']} ({signal_data['higher_timeframe']}/{signal_data['lower_timeframe']})
- H1 BOS Level: {signal_data['h1_bos_level']}
- H1 BOS Direction: {signal_data['h1_bos_direction']}
- M15 Break High: {signal_data['m15_break_high']}
- M15 Break Low: {signal_data['m15_break_low']}
- Pip Trigger: {signal_data['pip_trigger']}
- Current R:R Ratio: {signal_data.get('current_rr_ratio', 'N/A')}

RISK INDICATORS:
- ATR Value: {signal_data.get('atr', 'N/A')}
- ADX Value: {signal_data.get('adx', 'N/A')}
- Swing High: {signal_data.get('swing_high', 'N/A')}
- Swing Low: {signal_data.get('swing_low', 'N/A')}{missing_warning}

RISK CONFIGURATION:
- Fibonacci SL Level: {risk_config.get('fibonacci_sl', 0.28)}
- ADX Threshold: {risk_config.get('adx_threshold', 25)}
- ATR Multiplier: {risk_config.get('atr_multiplier', 1.5)}
- Min Stop Loss: {risk_config.get('min_stop_loss_pips', 4)} pips
- Target R:R Ratio: {risk_config.get('target_rr_ratio', 1.5)}:1
- Max Risk: {risk_config.get('max_risk_percent', 1.5)}% of account{risk_status}

WEEKLY R:R STRATEGY:
- Current Strategy: {rr_strategy.get('current_rr_strategy', '1:1')}
- Strategy Description: {rr_strategy.get('strategy_description', 'Standard 1:1 R:R')}
- Weekly Performance: {rr_strategy.get('weekly_performance_pct', 0):.1f}% ({rr_strategy.get('weekly_trade_count', 0)} trades)
- Break-even Logic Required: {rr_strategy.get('break_even_logic_required', False)}

ANALYSIS REQUIREMENTS:
1. Validate signal quality (BOS strength, retest pattern, market structure)
2. Apply Fibonacci {risk_config.get('fibonacci_sl', 0.28)} stop loss calculation
3. Validate ADX > {risk_config.get('adx_threshold', 25)} for trend strength (if available)
4. Consider ATR-based position sizing (if available)
5. Apply WEEKLY R:R STRATEGY: {rr_strategy.get('current_rr_strategy', '1:1')} ratio
6. If 1:2 R:R: Calculate break-even level for when price hits 1:1 (halfway point)
7. Assess overall risk score (0-100, where 0 = lowest risk)
8. Account for timeframe-specific risk profile and weekly performance

VALIDATION RULES:
- ADX must be > {risk_config.get('adx_threshold', 25)} (if data available)
- Stop loss minimum {risk_config.get('min_stop_loss_pips', 4)} pips from entry
- R:R ratio: Use {rr_strategy.get('current_rr_strategy', '1:1')} based on weekly performance
- Consider volatility via ATR if available
- Fibonacci {risk_config.get('fibonacci_sl', 0.28)} retracement for SL
- Account for symbol-specific characteristics
- If 1:2 R:R: Include break-even price calculation in response

RESPONSE FORMAT (JSON only):
{{
    "is_valid": true/false,
    "confidence": 0.85,
    "stop_loss": 1.12000,
    "take_profit": 1.13500,
    "break_even_price": 1.12250,
    "halfway_tp": 1.12500,
    "rr_strategy_used": "{rr_strategy.get('current_rr_strategy', '1:1')}",
    "risk_score": 25.5,
    "reasoning": "Strong H1 BOS with clean M15 retest. Using {rr_strategy.get('current_rr_strategy', '1:1')} R:R based on {rr_strategy.get('weekly_performance_pct', 0):.1f}% weekly performance."
}}

Consider missing indicators and provide conservative analysis if key data unavailable.
Respond with JSON only:
"""
    
    def _call_llm_with_retry(self, prompt: str) -> Optional[str]:
        """Call LLM with retry logic and timeout handling"""
        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{
                        "role": "system",
                        "content": "You are an expert forex trader analyzing PURE Signal Detector signals. Respond with JSON only."
                    }, {
                        "role": "user",
                        "content": prompt
                    }],
                    max_tokens=500,
                    temperature=0.1,
                    timeout=self.timeout
                )
                
                return response.choices[0].message.content.strip()
                
            except openai.RateLimitError:
                wait_time = self.rate_limit_delay * (2 ** attempt)
                logger.warning(f"Rate limit hit, waiting {wait_time}s")
                time.sleep(wait_time)
                
            except openai.APITimeoutError:
                logger.warning(f"LLM timeout on attempt {attempt + 1}")
                
            except Exception as e:
                logger.error(f"LLM call failed on attempt {attempt + 1}: {e}")
                
            if attempt < self.max_retries - 1:
                time.sleep(self.rate_limit_delay)
        
        return None
    
    def _parse_llm_response(self, response: str, signal: MQL5Signal) -> LLMAnalysisResult:
        """Parse LLM JSON response into structured result"""
        try:
            # Clean response and extract JSON
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:-3].strip()
            elif cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:-3].strip()
            
            data = json.loads(cleaned_response)
            
            # Validate required fields
            if not isinstance(data.get('is_valid'), bool):
                raise ValueError("Invalid 'is_valid' field")
            
            confidence = float(data.get('confidence', 0.0))
            if not 0.0 <= confidence <= 1.0:
                raise ValueError("Confidence must be between 0 and 1")
            
            # Parse optional fields
            stop_loss = None
            take_profit = None
            break_even_price = None
            halfway_tp = None
            
            if data.get('stop_loss'):
                stop_loss = Decimal(str(data['stop_loss']))
            
            if data.get('take_profit'):
                take_profit = Decimal(str(data['take_profit']))
            
            if data.get('break_even_price'):
                break_even_price = Decimal(str(data['break_even_price']))
            
            if data.get('halfway_tp'):
                halfway_tp = Decimal(str(data['halfway_tp']))
            
            # Validate SL/TP logic
            if data['is_valid'] and stop_loss and take_profit:
                if not self._validate_sl_tp(signal, stop_loss, take_profit):
                    return LLMAnalysisResult(
                        is_valid=False,
                        confidence=0.0,
                        error_message="Invalid SL/TP levels"
                    )
            
            return LLMAnalysisResult(
                is_valid=data['is_valid'],
                confidence=confidence,
                stop_loss=stop_loss,
                take_profit=take_profit,
                break_even_price=break_even_price,
                halfway_tp=halfway_tp,
                rr_strategy_used=data.get('rr_strategy_used', '1:1'),
                risk_score=data.get('risk_score'),
                reasoning=data.get('reasoning', ''),
                error_message=None
            )
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            logger.error(f"Failed to parse LLM response: {e}")
            return LLMAnalysisResult(
                is_valid=False,
                confidence=0.0,
                error_message=f"Response parsing error: {str(e)}"
            )
    
    def _validate_sl_tp(self, signal: MQL5Signal, stop_loss: Decimal, take_profit: Decimal) -> bool:
        """Validate stop loss and take profit levels"""
        entry_price = signal.entry_price
        
        # Calculate pip values
        pip_value = self._get_pip_value(signal.symbol)
        min_stop_distance = Decimal('4') * pip_value
        
        if signal.direction == 'BUY':
            # For BUY: SL below entry, TP above entry
            if stop_loss >= entry_price or take_profit <= entry_price:
                return False
            
            # Check minimum distance
            if (entry_price - stop_loss) < min_stop_distance:
                return False
            
            # Check risk-reward ratio
            risk = entry_price - stop_loss
            reward = take_profit - entry_price
            
        else:  # SELL
            # For SELL: SL above entry, TP below entry
            if stop_loss <= entry_price or take_profit >= entry_price:
                return False
            
            # Check minimum distance
            if (stop_loss - entry_price) < min_stop_distance:
                return False
            
            # Check risk-reward ratio
            risk = stop_loss - entry_price
            reward = entry_price - take_profit
        
        # Minimum 1.5:1 risk-reward ratio
        if reward / risk < Decimal('1.5'):
            return False
        
        return True
    
    def _get_pip_value(self, symbol: str) -> Decimal:
        """Get pip value for symbol"""
        if 'JPY' in symbol:
            return Decimal('0.01')
        else:
            return Decimal('0.0001')
    
    def update_signal_with_analysis(self, signal: MQL5Signal, analysis: LLMAnalysisResult) -> None:
        """Update signal with LLM analysis results"""
        if analysis.is_valid:
            signal.status = 'approved'
            if analysis.stop_loss:
                signal.stop_loss = analysis.stop_loss
            if analysis.take_profit:
                signal.take_profit = analysis.take_profit
        else:
            signal.status = 'rejected'
            signal.rejection_reason = analysis.reasoning or analysis.error_message or 'LLM analysis failed'
        
        # Store analysis metadata
        if not signal.raw_signal_data:
            signal.raw_signal_data = {}
        
        signal.raw_signal_data['llm_analysis'] = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'confidence': analysis.confidence,
            'risk_score': analysis.risk_score,
            'reasoning': analysis.reasoning,
            'model_used': self.model,
            'rr_strategy_used': analysis.rr_strategy_used,
            'break_even_price': float(analysis.break_even_price) if analysis.break_even_price else None,
            'halfway_tp': float(analysis.halfway_tp) if analysis.halfway_tp else None
        }
        
        signal.save()
        
        logger.info(f"Signal {signal.id} analyzed: {analysis.is_valid} (confidence: {analysis.confidence})")


def analyze_signal_with_llm(signal_id: str) -> LLMAnalysisResult:
    """
    Convenience function to analyze a signal by ID
    """
    try:
        signal = MQL5Signal.objects.get(id=signal_id)
        analyzer = LLMSignalAnalyzer()
        result = analyzer.analyze_signal(signal)
        analyzer.update_signal_with_analysis(signal, result)
        return result
    except MQL5Signal.DoesNotExist:
        return LLMAnalysisResult(
            is_valid=False,
            confidence=0.0,
            error_message="Signal not found"
        )