"""
MikroBot Trade Executor
Reads signals from Django API and executes trades in MT5
"""
import MetaTrader5 as mt5
import requests
import time
import json
from datetime import datetime

class MikroBotTrader:
    def __init__(self):
        self.api_url = "http://127.0.0.1:8000/api/v1"
        self.account = 107033913
        self.magic = 123456
        
    def initialize_mt5(self):
        """Initialize MT5 connection"""
        if not mt5.initialize():
            print("❌ MT5 initialization failed")
            return False
            
        account_info = mt5.account_info()
        if account_info.login != self.account:
            print(f"❌ Wrong account: {account_info.login}")
            return False
            
        print(f"✅ MT5 connected: Account {account_info.login}, Balance: ${account_info.balance}")
        return True
    
    def get_pending_signals(self):
        """Get pending signals from Django API"""
        try:
            # TODO: Add actual API endpoint for pending signals
            # For now, return test signal
            return [{
                'id': 'test-001',
                'symbol': 'BTCUSD',
                'direction': 'BUY',
                'confidence': 0.85,
                'sl_pips': 100,
                'tp_pips': 200
            }]
        except Exception as e:
            print(f"❌ Error getting signals: {e}")
            return []
    
    def calculate_position_size(self, balance, risk_percent=1.0):
        """Calculate position size based on risk"""
        risk_amount = balance * (risk_percent / 100)
        # For demo, use fixed 0.01 lot
        return 0.01
    
    def execute_trade(self, signal):
        """Execute trade based on signal"""
        symbol = signal['symbol']
        
        # Select symbol
        if not mt5.symbol_select(symbol, True):
            print(f"❌ Failed to select {symbol}")
            return False
            
        # Get current price
        tick = mt5.symbol_info_tick(symbol)
        if not tick:
            print(f"❌ Failed to get tick for {symbol}")
            return False
            
        # Prepare trade request
        if signal['direction'] == 'BUY':
            trade_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
            sl = price - signal.get('sl_pips', 100)
            tp = price + signal.get('tp_pips', 200)
        else:
            trade_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
            sl = price + signal.get('sl_pips', 100)
            tp = price - signal.get('tp_pips', 200)
        
        # Get account info for position sizing
        account_info = mt5.account_info()
        volume = self.calculate_position_size(account_info.balance)
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": trade_type,
            "price": price,
            "sl": sl,
            "tp": tp,
            "deviation": 50,
            "magic": self.magic,
            "comment": f"MikroBot-{signal.get('id', 'manual')}",
        }
        
        print(f"\n📊 Trade Parameters:")
        print(f"  Symbol: {symbol}")
        print(f"  Direction: {signal['direction']}")
        print(f"  Volume: {volume}")
        print(f"  Price: {price}")
        print(f"  SL: {sl} ({signal.get('sl_pips', 100)} pips)")
        print(f"  TP: {tp} ({signal.get('tp_pips', 200)} pips)")
        
        # Send order
        result = mt5.order_send(request)
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Trade failed: {result.comment}")
            return False
        
        print(f"✅ TRADE EXECUTED!")
        print(f"  Order: {result.order}")
        print(f"  Deal: {result.deal}")
        print(f"  Price: {result.price}")
        
        # Update signal status in Django
        self.update_signal_status(signal['id'], 'executed', result.order)
        
        return True
    
    def update_signal_status(self, signal_id, status, order_id=None):
        """Update signal status in Django"""
        try:
            # TODO: Implement actual API call
            print(f"📝 Signal {signal_id} marked as {status}")
        except Exception as e:
            print(f"❌ Error updating signal: {e}")
    
    def check_positions(self):
        """Check current open positions"""
        positions = mt5.positions_get()
        if positions:
            print(f"\n📈 Open Positions: {len(positions)}")
            for pos in positions:
                profit = pos.profit
                symbol = pos.symbol
                volume = pos.volume
                price = pos.price_open
                current = pos.price_current
                
                profit_symbol = "🟢" if profit >= 0 else "🔴"
                print(f"  {profit_symbol} {symbol}: {volume} @ {price} → {current} (P&L: ${profit:.2f})")
        else:
            print("\n📊 No open positions")
    
    def run(self, single_run=False):
        """Main execution loop"""
        print("🚀 MikroBot Trade Executor Started")
        print(f"📡 API: {self.api_url}")
        print(f"🎯 Account: {self.account}")
        
        if not self.initialize_mt5():
            return
        
        try:
            while True:
                print(f"\n⏰ {datetime.now().strftime('%H:%M:%S')} - Checking for signals...")
                
                # Get pending signals
                signals = self.get_pending_signals()
                
                if signals:
                    print(f"📨 Found {len(signals)} pending signals")
                    
                    for signal in signals:
                        print(f"\n🎯 Processing signal: {signal['id']}")
                        if self.execute_trade(signal):
                            print("✅ Signal processed successfully")
                        else:
                            print("❌ Signal processing failed")
                
                # Check positions
                self.check_positions()
                
                if single_run:
                    break
                    
                # Wait before next check
                time.sleep(10)  # Check every 10 seconds
                
        except KeyboardInterrupt:
            print("\n⏹️ Stopping MikroBot...")
        finally:
            mt5.shutdown()
            print("👋 MT5 connection closed")

if __name__ == "__main__":
    trader = MikroBotTrader()
    
    # For testing, run once
    trader.run(single_run=True)
    
    # For production, uncomment this:
    # trader.run(single_run=False)