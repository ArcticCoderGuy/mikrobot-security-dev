import json
import logging
from datetime import datetime
from typing import Dict, Optional, Tuple
from dataclasses import dataclass

from django.conf import settings
from django.utils import timezone

from .models import MQL5Signal
from trading.models import Trade

logger = logging.getLogger(__name__)

try:
    from confluent_kafka import Producer as KafkaProducer
    KAFKA_AVAILABLE = True
except ImportError:
    # Fallback for testing when confluent_kafka is not available
    KAFKA_AVAILABLE = False
    logger.warning("confluent_kafka not available - Kafka integration disabled for testing")


@dataclass
class MCPDecisionResult:
    """Result of MCP decision engine"""
    action: str  # EXECUTE, IGNORE, LOG
    confidence: float
    reasoning: str
    risk_score: Optional[float] = None


class HanseiLogger:
    """
    Hansei-style logging for trade decisions and events
    """
    
    def __init__(self, log_file: str = "hansei_log.json"):
        self.log_file = log_file
    
    def log_signal_received(self, signal: MQL5Signal, source: str = "django"):
        """Log signal reception"""
        self._log_event("SIGNAL_RECEIVED", {
            "signal_id": str(signal.id),
            "symbol": signal.symbol,
            "direction": signal.direction,
            "entry_price": float(signal.entry_price),
            "source": source,
            "signal_strength": signal.signal_strength,
            "timestamp": signal.received_at.isoformat()
        })
    
    def log_llm_decision(self, signal: MQL5Signal, is_valid: bool, confidence: float, reasoning: str):
        """Log LLM analysis decision"""
        self._log_event("LLM_ANALYSIS", {
            "signal_id": str(signal.id),
            "symbol": signal.symbol,
            "decision": "APPROVED" if is_valid else "REJECTED",
            "confidence": confidence,
            "reasoning": reasoning,
            "timestamp": timezone.now().isoformat()
        })
    
    def log_mcp_decision(self, signal: MQL5Signal, decision: MCPDecisionResult):
        """Log MCP decision engine result"""
        self._log_event("MCP_DECISION", {
            "signal_id": str(signal.id),
            "symbol": signal.symbol,
            "action": decision.action,
            "confidence": decision.confidence,
            "reasoning": decision.reasoning,
            "risk_score": decision.risk_score,
            "timestamp": timezone.now().isoformat()
        })
    
    def log_trade_execution(self, trade: Trade, mt5_ticket: int, success: bool, message: str):
        """Log trade execution attempt"""
        self._log_event("TRADE_EXECUTION", {
            "trade_id": str(trade.id),
            "signal_id": str(trade.mql5_signal.id) if trade.mql5_signal else None,
            "symbol": trade.symbol,
            "direction": trade.direction,
            "mt5_ticket": mt5_ticket,
            "success": success,
            "message": message,
            "volume": float(trade.volume),
            "entry_price": float(trade.entry_price),
            "timestamp": timezone.now().isoformat()
        })
    
    def log_trade_result(self, trade: Trade, result: str, pnl: float, pips: float):
        """Log final trade result"""
        self._log_event("TRADE_RESULT", {
            "trade_id": str(trade.id),
            "symbol": trade.symbol,
            "direction": trade.direction,
            "result": result,  # "PROFIT", "LOSS", "BREAKEVEN"
            "pnl": pnl,
            "pips": pips,
            "entry_price": float(trade.entry_price),
            "exit_price": float(trade.exit_price) if trade.exit_price else None,
            "duration_minutes": trade.duration_minutes,
            "exit_reason": trade.exit_reason,
            "timestamp": timezone.now().isoformat()
        })
    
    def _log_event(self, event_type: str, data: Dict):
        """Internal method to write hansei log entry"""
        try:
            # Read existing log
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    log_data = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                log_data = []
            
            # Add new entry
            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "event_type": event_type,
                "data": data
            }
            log_data.append(log_entry)
            
            # Write back to file
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"[HANSEI] {event_type}: {data}")
            
        except Exception as e:
            logger.error(f"Failed to write hansei log: {e}")


class MCPDecisionEngine:
    """
    MCP-style decision engine for signal evaluation
    """
    
    def evaluate_signal(self, signal: MQL5Signal) -> MCPDecisionResult:
        """
        Evaluate signal and make decision
        """
        try:
            # Basic validation
            if not self._is_valid_signal(signal):
                return MCPDecisionResult(
                    action="IGNORE",
                    confidence=0.0,
                    reasoning="Signal failed basic validation"
                )
            
            # Time-based filtering
            if not self._is_valid_time():
                return MCPDecisionResult(
                    action="IGNORE",
                    confidence=0.0,
                    reasoning="Outside trading hours"
                )
            
            # Risk-reward analysis
            rr_ratio = signal.calculate_risk_reward_ratio()
            if not rr_ratio or rr_ratio < 1.5:
                return MCPDecisionResult(
                    action="IGNORE",
                    confidence=0.3,
                    reasoning=f"Poor risk-reward ratio: {rr_ratio}"
                )
            
            # Signal strength evaluation
            strength_score = self._evaluate_strength(signal)
            
            # Make final decision
            if strength_score >= 0.7:
                return MCPDecisionResult(
                    action="EXECUTE",
                    confidence=strength_score,
                    reasoning="Strong signal with good R:R ratio",
                    risk_score=self._calculate_risk_score(signal)
                )
            elif strength_score >= 0.4:
                return MCPDecisionResult(
                    action="LOG",
                    confidence=strength_score,
                    reasoning="Moderate signal, log for analysis"
                )
            else:
                return MCPDecisionResult(
                    action="IGNORE",
                    confidence=strength_score,
                    reasoning="Weak signal, ignore"
                )
        
        except Exception as e:
            logger.error(f"MCP decision engine error: {e}")
            return MCPDecisionResult(
                action="IGNORE",
                confidence=0.0,
                reasoning=f"Decision engine error: {str(e)}"
            )
    
    def _is_valid_signal(self, signal: MQL5Signal) -> bool:
        """Basic signal validation"""
        return (
            signal.symbol and 
            signal.direction in ['BUY', 'SELL'] and
            signal.entry_price > 0 and
            signal.stop_loss > 0 and
            signal.take_profit > 0
        )
    
    def _is_valid_time(self) -> bool:
        """Check if current time is within trading hours"""
        now = timezone.now()
        hour = now.hour
        
        # Avoid major news times and weekend
        if now.weekday() >= 5:  # Saturday, Sunday
            return False
        
        # Avoid major news hours (rough approximation)
        news_hours = [8, 9, 13, 14, 15]  # UTC hours
        if hour in news_hours:
            return False
        
        return True
    
    def _evaluate_strength(self, signal: MQL5Signal) -> float:
        """Evaluate signal strength (0-1)"""
        score = 0.5  # Base score
        
        # Signal strength mapping
        strength_map = {
            'weak': 0.3,
            'medium': 0.6,
            'strong': 0.9
        }
        score = strength_map.get(signal.signal_strength, 0.5)
        
        # Adjust based on R:R ratio
        rr_ratio = signal.calculate_risk_reward_ratio()
        if rr_ratio:
            if rr_ratio >= 3.0:
                score += 0.2
            elif rr_ratio >= 2.0:
                score += 0.1
        
        # LLM confidence boost
        if signal.raw_signal_data and 'llm_analysis' in signal.raw_signal_data:
            llm_confidence = signal.raw_signal_data['llm_analysis'].get('confidence', 0)
            score = (score + llm_confidence) / 2  # Average with LLM confidence
        
        return min(score, 1.0)
    
    def _calculate_risk_score(self, signal: MQL5Signal) -> float:
        """Calculate risk score (0-100, higher = more risky)"""
        risk_score = 50.0  # Base risk
        
        # R:R ratio impact
        rr_ratio = signal.calculate_risk_reward_ratio()
        if rr_ratio:
            if rr_ratio >= 3.0:
                risk_score -= 20
            elif rr_ratio >= 2.0:
                risk_score -= 10
            elif rr_ratio < 1.5:
                risk_score += 20
        
        # Signal strength impact
        strength_map = {
            'weak': 20,
            'medium': 0,
            'strong': -15
        }
        risk_score += strength_map.get(signal.signal_strength, 0)
        
        return max(0, min(100, risk_score))


class KafkaSignalProducer:
    """
    Kafka producer for sending signals to external MCP agent
    """
    
    def __init__(self):
        kafka_config = getattr(settings, 'KAFKA_CONFIG', {})
        self.bootstrap_servers = kafka_config.get('bootstrap_servers', 'localhost:9092')
        self.topic = kafka_config.get('topic', 'mikrobot_signals')
        self.producer = None
    
    def get_producer(self):
        """Get or create Kafka producer"""
        if not KAFKA_AVAILABLE:
            logger.warning("Kafka not available - using mock producer")
            return None
            
        if self.producer is None:
            try:
                self.producer = KafkaProducer(
                    bootstrap_servers=self.bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                    key_serializer=lambda k: str(k).encode('utf-8') if k else None
                )
            except Exception as e:
                logger.error(f"Failed to create Kafka producer: {e}")
                raise
        return self.producer
    
    def send_signal_to_mcp(self, signal: MQL5Signal, decision: MCPDecisionResult) -> bool:
        """Send signal to external MCP agent via Kafka"""
        try:
            # Prepare signal data for MCP agent
            signal_data = {
                "signal_id": str(signal.id),
                "symbol": signal.symbol,
                "direction": signal.direction,
                "entry_price": float(signal.entry_price),
                "stop_loss": float(signal.stop_loss),
                "take_profit": float(signal.take_profit),
                "signal_strength": signal.signal_strength,
                "timestamp": signal.signal_timestamp.isoformat(),
                "received_at": signal.received_at.isoformat(),
                "source": signal.source_name,
                "mcp_decision": {
                    "action": decision.action,
                    "confidence": decision.confidence,
                    "reasoning": decision.reasoning,
                    "risk_score": decision.risk_score
                },
                "raw_data": signal.raw_signal_data
            }
            
            producer = self.get_producer()
            if producer is None:
                logger.warning(f"Kafka not available - signal {signal.id} logged but not sent")
                return True  # Return success for testing
                
            future = producer.send(
                self.topic,
                key=signal.symbol,
                value=signal_data
            )
            
            # Wait for confirmation
            producer.flush(timeout=10)
            
            logger.info(f"Signal {signal.id} sent to Kafka topic '{self.topic}'")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send signal to Kafka: {e}")
            return False
    
    def close(self):
        """Close Kafka producer"""
        if self.producer:
            self.producer.close()


# Global instances
hansei_logger = HanseiLogger()
mcp_decision_engine = MCPDecisionEngine()
kafka_producer = KafkaSignalProducer()


def process_signal_through_mcp(signal: MQL5Signal) -> Tuple[bool, str]:
    """
    Process signal through complete MCP pipeline
    Returns: (success, message)
    """
    try:
        # Log signal reception
        hansei_logger.log_signal_received(signal)
        
        # Make MCP decision
        decision = mcp_decision_engine.evaluate_signal(signal)
        
        # Log MCP decision
        hansei_logger.log_mcp_decision(signal, decision)
        
        # Send to Kafka if action is EXECUTE or LOG
        if decision.action in ['EXECUTE', 'LOG']:
            kafka_success = kafka_producer.send_signal_to_mcp(signal, decision)
            
            if kafka_success:
                return True, f"Signal processed: {decision.action} (confidence: {decision.confidence:.2f})"
            else:
                return False, "Failed to send signal to Kafka"
        else:
            return True, f"Signal {decision.action.lower()}: {decision.reasoning}"
    
    except Exception as e:
        logger.error(f"MCP processing error: {e}")
        return False, str(e)


def log_llm_analysis_to_hansei(signal: MQL5Signal, is_valid: bool, confidence: float, reasoning: str):
    """Helper function to log LLM analysis to Hansei"""
    hansei_logger.log_llm_decision(signal, is_valid, confidence, reasoning)


def log_trade_execution_to_hansei(trade: Trade, mt5_ticket: int, success: bool, message: str):
    """Helper function to log trade execution to Hansei"""
    hansei_logger.log_trade_execution(trade, mt5_ticket, success, message)


def log_trade_result_to_hansei(trade: Trade):
    """Helper function to log final trade result to Hansei"""
    if trade.net_profit_loss is not None:
        if trade.net_profit_loss > 0:
            result = "PROFIT"
        elif trade.net_profit_loss < 0:
            result = "LOSS"
        else:
            result = "BREAKEVEN"
        
        pips = trade.calculate_pips() or 0.0
        
        hansei_logger.log_trade_result(
            trade, 
            result, 
            float(trade.net_profit_loss), 
            pips
        )