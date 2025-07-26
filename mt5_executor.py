#!/usr/bin/env python
"""
U-Cell 4: MT5 EXECUTOR - Trade Execution
Above Robust™ Quality (Cp/Cpk Target: 3.0)
Direct MT5 execution with quality metrics
"""

import MetaTrader5 as mt5
from kafka import KafkaConsumer, KafkaProducer
import json
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('U-Cell-4-MT5Executor')

class MT5Executor:
    """
    Executes trades in MT5 with Above Robust™ quality standards
    """
    
    def __init__(self, account: int = 107033449):
        """Initialize MT5 connection and Kafka consumers"""
        
        # MT5 initialization
        self.account = account
        if not self.initialize_mt5():
            raise Exception("Failed to initialize MT5")
            
        # Kafka setup
        self.consumer = KafkaConsumer(
            'mikrobot.signals.execute',
            bootstrap_servers=['localhost:9092'],
            auto_offset_reset='latest',
            enable_auto_commit=True,
            group_id='mt5-executor-group',
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        
        self.producer = KafkaProducer(
            bootstrap_servers=['localhost:9092'],
            value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8')
        )
        
        # U-Cell 4 metrics
        self.metrics = {
            'trades_attempted': 0,
            'trades_successful': 0,
            'trades_failed': 0,
            'execution_times': [],  # Last 100 execution times
            'slippage_pips': [],    # Last 100 slippage measurements
            'start_time': datetime.utcnow()
        }
        
        # Magic number for trade identification
        self.magic_number = 20250126  # Today's date
        
    def initialize_mt5(self) -> bool:
        """Initialize MT5 connection"""
        try:
            # Initialize MT5
            if not mt5.initialize():
                logger.error("MT5 initialization failed")
                return False
                
            # Login to account (if needed)
            account_info = mt5.account_info()
            if account_info is None:
                logger.error("Failed to get account info")
                return False
                
            logger.info(f"MT5 initialized successfully")
            logger.info(f"Account: {account_info.login}")
            logger.info(f"Balance: {account_info.balance}")
            logger.info(f"Server: {account_info.server}")
            
            return True
            
        except Exception as e:
            logger.error(f"MT5 initialization error: {e}")
            return False
            
    def calculate_volume_step(self, symbol: str) -> float:
        """Get the minimum volume step for a symbol"""
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info:
            return symbol_info.volume_step
        return 0.01  # Default
        
    def normalize_volume(self, volume: float, symbol: str) -> float:
        """Normalize volume to broker's requirements"""
        step = self.calculate_volume_step(symbol)
        return round(volume / step) * step
        
    def execute_trade(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """Execute trade in MT5"""
        start_time = time.time()
        result = {
            'success': False,
            'order_ticket': None,
            'execution_time_ms': 0,
            'slippage_pips': 0,
            'error': None
        }
        
        try:
            # Extract signal data
            symbol = signal['symbol']
            action = signal['action']
            position_size = float(signal.get('position_size', 0.01))
            sl_pips = float(signal.get('stop_loss_pips', 20))
            tp_pips = float(signal.get('take_profit_pips', 20))
            
            # Get symbol info
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                raise Exception(f"Symbol {symbol} not found")
                
            if not symbol_info.visible:
                # Try to add symbol to Market Watch
                if not mt5.symbol_select(symbol, True):
                    raise Exception(f"Failed to select symbol {symbol}")
                    
            # Get current price
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                raise Exception(f"Failed to get tick for {symbol}")
                
            # Determine order type and prices
            if action == 'BUY':
                order_type = mt5.ORDER_TYPE_BUY
                price = tick.ask
                sl = price - (sl_pips * symbol_info.point * 10)
                tp = price + (tp_pips * symbol_info.point * 10)
            else:  # SELL
                order_type = mt5.ORDER_TYPE_SELL
                price = tick.bid
                sl = price + (sl_pips * symbol_info.point * 10)
                tp = price - (tp_pips * symbol_info.point * 10)
                
            # Normalize volume
            volume = self.normalize_volume(position_size, symbol)
            
            # Prepare order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "price": price,
                "sl": round(sl, symbol_info.digits),
                "tp": round(tp, symbol_info.digits),
                "deviation": 20,  # Max slippage in points
                "magic": self.magic_number,
                "comment": f"MikroBot|{signal.get('signal_id', 'unknown')}|Phase{signal.get('enterprise_phase', 1)}",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Send order
            order_result = mt5.order_send(request)
            
            if order_result is None:
                raise Exception("Order send returned None")
                
            # Check result
            if order_result.retcode != mt5.TRADE_RETCODE_DONE:
                raise Exception(f"Order failed: {order_result.comment}")
                
            # Calculate execution metrics
            execution_time = (time.time() - start_time) * 1000
            
            # Calculate slippage
            expected_price = signal.get('entry_price', price)
            actual_price = order_result.price
            
            if 'JPY' in symbol:
                pip_size = 0.01
            else:
                pip_size = 0.0001
                
            slippage_pips = abs(actual_price - expected_price) / pip_size
            
            # Update result
            result['success'] = True
            result['order_ticket'] = order_result.order
            result['execution_time_ms'] = execution_time
            result['slippage_pips'] = slippage_pips
            result['actual_price'] = actual_price
            result['actual_volume'] = order_result.volume
            
            # Log success
            logger.info(f"Trade executed successfully: {symbol} {action} "
                       f"{volume} lots @ {actual_price} "
                       f"(Ticket: {order_result.order}, Slippage: {slippage_pips:.1f} pips)")
            
            # Update metrics
            self.metrics['trades_successful'] += 1
            self.metrics['execution_times'].append(execution_time)
            self.metrics['slippage_pips'].append(slippage_pips)
            
            # Keep only last 100 measurements
            if len(self.metrics['execution_times']) > 100:
                self.metrics['execution_times'].pop(0)
            if len(self.metrics['slippage_pips']) > 100:
                self.metrics['slippage_pips'].pop(0)
                
        except Exception as e:
            logger.error(f"Trade execution failed: {e}")
            result['error'] = str(e)
            self.metrics['trades_failed'] += 1
            
        finally:
            self.metrics['trades_attempted'] += 1
            
        return result
        
    def process_signal(self, signal: Dict[str, Any]):
        """Process signal and execute trade"""
        try:
            logger.info(f"Executing signal for {signal.get('symbol', 'unknown')}")
            
            # Add execution timestamp
            signal['ucell_4_execution_start'] = datetime.utcnow().isoformat()
            
            # Execute trade
            execution_result = self.execute_trade(signal)
            
            # Add execution results to signal
            signal['ucell_4_execution_result'] = execution_result
            signal['ucell_4_execution_end'] = datetime.utcnow().isoformat()
            
            # Send confirmation or failure notification
            if execution_result['success']:
                # Send to success topic
                signal['final_status'] = 'executed'
                self.producer.send('mikrobot.trades.executed', signal)
                
                # Also send update for monitoring
                trade_update = {
                    'type': 'trade_executed',
                    'symbol': signal['symbol'],
                    'action': signal['action'],
                    'volume': signal.get('position_size'),
                    'ticket': execution_result['order_ticket'],
                    'price': execution_result.get('actual_price'),
                    'timestamp': datetime.utcnow().isoformat()
                }
                self.producer.send('mikrobot.monitoring.updates', trade_update)
            else:
                # Send to failure topic
                signal['final_status'] = 'execution_failed'
                self.producer.send('mikrobot.trades.failed', signal)
                
            self.producer.flush()
            
        except Exception as e:
            logger.error(f"Error processing signal: {e}", exc_info=True)
            
    def get_metrics(self) -> Dict[str, Any]:
        """Calculate U-Cell 4 metrics including Cp/Cpk"""
        
        # Calculate Cp/Cpk for execution time
        cpk_execution = 0.0
        mean_execution = 0.0
        std_execution = 0.0
        
        if len(self.metrics['execution_times']) > 10:
            times = np.array(self.metrics['execution_times'])
            
            # Target: 100ms, USL: 150ms, LSL: 0ms
            target = 100.0
            usl = 150.0
            lsl = 0.0
            
            mean_execution = np.mean(times)
            std_execution = np.std(times) if np.std(times) > 0 else 0.1
            
            cp = (usl - lsl) / (6 * std_execution)
            cpu = (usl - mean_execution) / (3 * std_execution)
            cpl = (mean_execution - lsl) / (3 * std_execution)
            cpk_execution = min(cpu, cpl)
            cpk_execution = min(cpk_execution, 5.0)
            
        # Calculate slippage metrics
        mean_slippage = 0.0
        if len(self.metrics['slippage_pips']) > 0:
            mean_slippage = np.mean(self.metrics['slippage_pips'])
            
        success_rate = (
            self.metrics['trades_successful'] / self.metrics['trades_attempted']
            if self.metrics['trades_attempted'] > 0 else 0
        )
        
        return {
            'ucell': 'U-Cell 4 - MT5 Executor',
            'status': 'operational' if mt5.terminal_info() else 'MT5 disconnected',
            'metrics': {
                'trades_attempted': self.metrics['trades_attempted'],
                'trades_successful': self.metrics['trades_successful'],
                'trades_failed': self.metrics['trades_failed'],
                'success_rate': round(success_rate, 4),
                'execution_time_mean_ms': round(mean_execution, 2),
                'execution_time_std_ms': round(std_execution, 2),
                'slippage_mean_pips': round(mean_slippage, 2),
                'cpk': round(cpk_execution, 2)
            },
            'health': 'ABOVE_ROBUST' if cpk_execution >= 3.0 else 'NEEDS_IMPROVEMENT',
            'mt5_connected': mt5.terminal_info() is not None,
            'uptime': str(datetime.utcnow() - self.metrics['start_time'])
        }
        
    def run(self):
        """Main execution loop"""
        logger.info("MT5 Executor started successfully")
        logger.info(f"Consuming from: mikrobot.signals.execute")
        logger.info(f"MT5 Account: {self.account}")
        
        try:
            for message in self.consumer:
                self.process_signal(message.value)
        except KeyboardInterrupt:
            logger.info("MT5 Executor shutting down...")
        except Exception as e:
            logger.error(f"Fatal error in MT5 Executor: {e}", exc_info=True)
        finally:
            self.consumer.close()
            self.producer.close()
            mt5.shutdown()

if __name__ == '__main__':
    executor = MT5Executor()
    executor.run()