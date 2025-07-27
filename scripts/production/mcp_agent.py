#!/usr/bin/env python
"""
U-Cell 3: MCP AGENT - Signal Processing & Risk Management
Above Robust™ Quality (Cp/Cpk Target: 3.4)
Integrates Context7 MCP for trading strategies and risk management
"""

from confluent_kafka import Consumer, Producer
import json
import logging
import time
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, Any, Optional
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('U-Cell-3-MCPAgent')

class MCPAgent:
    """
    Main MCP Agent that processes signals with risk management
    and Enterprise Strategy (Captain Picard's two-phase approach)
    """
    
    def __init__(self):
        # Kafka setup
        self.consumer = Consumer({
            'bootstrap.servers': 'localhost:9092',
            'group.id': 'mcp-agent-group',
            'auto.offset.reset': 'latest'
        })
        self.consumer.subscribe(['mikrobot.signals.raw'])
        
        self.producer = Producer({
            'bootstrap.servers': 'localhost:9092',
            'acks': 'all'
        })
        
        # Risk management configuration
        self.risk_config = {
            'max_risk_per_trade': 0.01,      # 1% risk per trade
            'max_daily_risk': 0.02,          # 2% daily risk limit
            'account_balance': 99810.26,      # Demo account balance
            'min_risk_reward': 1.0,          # Minimum R:R ratio
            'atr_safe_range': (4, 12),       # Safe ATR range in pips
            'fibonacci_sl_default': 0.382,    # 38.2% Fibonacci level
            'weekly_profit_target': 0.10      # 10% weekly target per pair
        }
        
        # Enterprise Strategy tracking
        self.weekly_performance = {}  # Track per pair per week
        self.current_week = datetime.now().isocalendar()[1]
        
        # U-Cell 3 metrics
        self.metrics = {
            'signals_processed': 0,
            'signals_approved': 0,
            'signals_rejected': 0,
            'processing_times': [],  # Last 100 processing times
            'risk_calculations': 0,
            'start_time': datetime.utcnow()
        }
        
        # Initialize Context7 strategies (simulated)
        self.load_trading_strategies()
        
    def load_trading_strategies(self):
        """Load trading strategies from Context7 MCP (simulated)"""
        # In real implementation, this would connect to Context7
        logger.info("Loading trading strategies from Context7...")
        
        self.strategies = {
            'BOS_RETEST': {
                'min_confidence': 0.6,
                'preferred_sessions': ['London', 'NewYork'],
                'max_spread_pips': 2.0
            },
            'FIBONACCI': {
                'levels': [0.236, 0.382, 0.500, 0.618],
                'default_sl': 0.382,
                'tp_multipliers': {
                    'phase1': 1.0,  # 1:1 R:R
                    'phase2': 2.0   # 1:2 R:R
                }
            }
        }
        
        logger.info("Strategies loaded successfully")
        
    def calculate_position_size(self, signal: Dict[str, Any]) -> float:
        """
        Calculate position size based on ATR and risk management
        Uses Above Robust™ quality standards
        """
        # Get ATR (simulated for now, would come from MT5)
        atr_pips = signal.get('atr_pips', 8.0)
        
        # Check if ATR is in safe range
        min_atr, max_atr = self.risk_config['atr_safe_range']
        if not (min_atr <= atr_pips <= max_atr):
            logger.warning(f"ATR {atr_pips} outside safe range {self.risk_config['atr_safe_range']}")
            return 0.0
        
        # Calculate position size
        risk_amount = self.risk_config['account_balance'] * self.risk_config['max_risk_per_trade']
        
        # Get stop loss distance
        sl_pips = signal.get('stop_loss_pips', self.calculate_sl_pips(signal))
        
        # Pip value calculation
        if 'JPY' in signal['symbol']:
            pip_value = 0.01 / signal.get('entry_price', 100) * 100000  # Standard lot
        else:
            pip_value = 10  # Standard lot for other pairs
        
        # Position size in lots
        position_size = risk_amount / (sl_pips * pip_value)
        
        # Round to broker's lot step (usually 0.01)
        position_size = round(position_size, 2)
        
        # Ensure minimum lot size
        return max(position_size, 0.01)
        
    def calculate_sl_pips(self, signal: Dict[str, Any]) -> float:
        """Calculate stop loss in pips using Fibonacci levels"""
        # Get price range from signal (M5/M1 multi-timeframe)
        high = signal.get('m1_break_high', signal.get('entry_price', 1.0) + 0.0010)
        low = signal.get('m1_break_low', signal.get('entry_price', 1.0) - 0.0010)
        
        range_pips = abs(high - low) * 10000  # Convert to pips
        
        # Apply Fibonacci level
        fib_level = self.risk_config['fibonacci_sl_default']
        sl_pips = range_pips * fib_level
        
        # Ensure minimum SL
        return max(sl_pips, 10.0)  # Minimum 10 pips
        
    def check_weekly_performance(self, symbol: str) -> str:
        """
        Check weekly performance for Enterprise Strategy
        Returns 'phase1' or 'phase2' based on weekly profit
        """
        week_key = f"{symbol}_{self.current_week}"
        weekly_profit = self.weekly_performance.get(week_key, 0.0)
        
        if weekly_profit >= self.risk_config['weekly_profit_target']:
            return 'phase2'  # Go for 1:2 R:R
        else:
            return 'phase1'  # Conservative 1:1 R:R
            
    def process_signal(self, signal: Dict[str, Any]):
        """Main signal processing logic with Above Robust™ quality"""
        start_time = time.time()
        
        try:
            logger.info(f"Processing signal for {signal.get('symbol', 'unknown')}")
            
            # Add processing timestamp
            signal['ucell_3_processed_at'] = datetime.utcnow().isoformat()
            
            # Risk assessment
            position_size = self.calculate_position_size(signal)
            
            if position_size == 0:
                # Reject signal
                signal['rejection_reason'] = 'Position size calculation failed or ATR out of range'
                signal['ucell_3_decision'] = 'rejected'
                signal_json = json.dumps(signal).encode('utf-8')
                self.producer.produce('mikrobot.signals.rejected', signal_json)
                self.metrics['signals_rejected'] += 1
                logger.warning(f"Signal rejected: {signal['rejection_reason']}")
                return
            
            # Calculate SL/TP based on Enterprise Strategy
            phase = self.check_weekly_performance(signal['symbol'])
            sl_pips = self.calculate_sl_pips(signal)
            
            if phase == 'phase1':
                tp_pips = sl_pips * 1.0  # 1:1 R:R
            else:
                tp_pips = sl_pips * 2.0  # 1:2 R:R
                
            # Enrich signal with risk management data
            signal.update({
                'position_size': position_size,
                'stop_loss_pips': round(sl_pips, 1),
                'take_profit_pips': round(tp_pips, 1),
                'risk_reward_ratio': round(tp_pips / sl_pips, 2),
                'enterprise_phase': phase,
                'risk_amount': round(position_size * sl_pips * 10, 2),  # Approximate
                'ucell_3_decision': 'approved'
            })
            
            # Route based on confidence
            confidence = float(signal.get('confidence', 0))
            
            if confidence >= 0.8:
                topic = 'mikrobot.signals.execute'
                signal['routing'] = 'immediate_execution'
            elif confidence >= 0.6:
                topic = 'mikrobot.signals.analyze'
                signal['routing'] = 'further_analysis'
            else:
                topic = 'mikrobot.signals.queue'
                signal['routing'] = 'queued_for_review'
                
            # Send to appropriate topic  
            signal_json = json.dumps(signal).encode('utf-8')
            self.producer.produce(topic, signal_json)
            self.producer.flush()
            
            # Update metrics
            self.metrics['signals_processed'] += 1
            self.metrics['signals_approved'] += 1
            
            processing_time = (time.time() - start_time) * 1000
            self.metrics['processing_times'].append(processing_time)
            if len(self.metrics['processing_times']) > 100:
                self.metrics['processing_times'].pop(0)
                
            logger.info(f"Signal processed successfully: {signal['symbol']} -> {topic} "
                       f"(Phase: {phase}, Size: {position_size}, RR: {signal['risk_reward_ratio']})")
            
        except Exception as e:
            logger.error(f"Error processing signal: {e}", exc_info=True)
            signal['error'] = str(e)
            signal['ucell_3_decision'] = 'error'
            signal_json = json.dumps(signal).encode('utf-8')
            self.producer.produce('mikrobot.signals.rejected', signal_json)
            self.metrics['signals_rejected'] += 1
            
    def get_metrics(self) -> Dict[str, Any]:
        """Calculate U-Cell 3 metrics including Cp/Cpk"""
        
        # Calculate Cp/Cpk for processing time
        if len(self.metrics['processing_times']) > 10:
            times = np.array(self.metrics['processing_times'])
            
            # Target: 50ms, USL: 75ms, LSL: 0ms
            target = 50.0
            usl = 75.0
            lsl = 0.0
            
            mean = np.mean(times)
            std = np.std(times) if np.std(times) > 0 else 0.1
            
            cp = (usl - lsl) / (6 * std)
            cpu = (usl - mean) / (3 * std)
            cpl = (mean - lsl) / (3 * std)
            cpk = min(cpu, cpl)
            
            # Cap at reasonable values
            cpk = min(cpk, 5.0)
        else:
            cpk = mean = std = 0.0
            
        approval_rate = (
            self.metrics['signals_approved'] / self.metrics['signals_processed']
            if self.metrics['signals_processed'] > 0 else 0
        )
        
        return {
            'ucell': 'U-Cell 3 - MCP Agent',
            'status': 'operational',
            'metrics': {
                'signals_processed': self.metrics['signals_processed'],
                'signals_approved': self.metrics['signals_approved'],
                'signals_rejected': self.metrics['signals_rejected'],
                'approval_rate': round(approval_rate, 4),
                'processing_time_mean_ms': round(mean, 2),
                'processing_time_std_ms': round(std, 2),
                'cpk': round(cpk, 2)
            },
            'health': 'ABOVE_ROBUST' if cpk >= 3.4 else 'NEEDS_IMPROVEMENT',
            'strategies_loaded': list(self.strategies.keys()),
            'uptime': str(datetime.utcnow() - self.metrics['start_time'])
        }
        
    def run(self):
        """Main processing loop"""
        logger.info("MCP Agent started successfully")
        logger.info(f"Consuming from: mikrobot.signals.raw")
        logger.info(f"Risk config: {self.risk_config}")
        
        try:
            while True:
                msg = self.consumer.poll(1.0)
                if msg is None:
                    continue
                if msg.error():
                    logger.error(f"Consumer error: {msg.error()}")
                    continue
                    
                # Parse message
                try:
                    signal_data = json.loads(msg.value().decode('utf-8'))
                    self.process_signal(signal_data)
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error: {e}")
                    
        except KeyboardInterrupt:
            logger.info("MCP Agent shutting down...")
        except Exception as e:
            logger.error(f"Fatal error in MCP Agent: {e}", exc_info=True)
        finally:
            self.consumer.close()

if __name__ == '__main__':
    agent = MCPAgent()
    agent.run()