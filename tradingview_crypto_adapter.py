#!/usr/bin/env python
"""
TradingView Crypto Adapter for MikroBot
Simulates Bitcoin BOS signals for weekend testing
"""

import requests
import json
import time
import random
from datetime import datetime, timedelta

class CryptoBOSSimulator:
    """Simulates Bitcoin BOS signals for weekend testing"""
    
    def __init__(self, webhook_url="http://localhost:5000/webhook/mt5"):
        self.webhook_url = webhook_url
        self.btc_price = 45000.0  # Starting BTC price
        self.trend = 1  # 1 = bullish, -1 = bearish
        
    def get_mock_btc_price(self):
        """Generate realistic Bitcoin price movement"""
        # Simulate price volatility
        change_pct = random.uniform(-0.02, 0.02)  # ±2% moves
        self.btc_price *= (1 + change_pct)
        
        # Trend changes occasionally
        if random.random() < 0.1:  # 10% chance
            self.trend *= -1
            
        return round(self.btc_price, 2)
        
    def detect_bos_signal(self):
        """Simulate BOS detection on Bitcoin"""
        current_price = self.get_mock_btc_price()
        
        # Simulate BOS conditions
        if random.random() < 0.15:  # 15% chance of signal
            direction = "BUY" if self.trend > 0 else "SELL"
            confidence = random.uniform(0.65, 0.95)
            
            # Create realistic Bitcoin signal
            signal = {
                "symbol": "BTCUSD",
                "action": direction,
                "confidence": round(confidence, 3),
                "trigger_price": current_price,
                "ea_name": "CryptoBOS_Simulator",
                "ea_version": "1.0",
                "signal_type": "BOS_RETEST_CRYPTO",
                "timeframe": "H1",
                "h1_bos_level": current_price * (1.001 if direction == "BUY" else 0.999),
                "m15_break_high": current_price * 1.002,
                "m15_break_low": current_price * 0.998,
                "atr_pips": random.uniform(200, 800),  # Bitcoin has higher volatility
                "pip_trigger": random.uniform(50, 150),  # Larger pip moves
                "timestamp": datetime.utcnow().isoformat(),
                "crypto_testing": True,
                "weekend_demo": True
            }
            
            return signal
        return None
        
    def send_signal(self, signal):
        """Send signal to MikroBot webhook"""
        try:
            response = requests.post(
                self.webhook_url,
                json=signal,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"OK Bitcoin signal sent: {signal['symbol']} {signal['action']} @ ${signal['trigger_price']}")
                print(f"   Confidence: {signal['confidence']:.1%}, Response: {result.get('status')}")
                return True
            else:
                print(f"ERROR Signal failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"ERROR Connection error: {e}")
            return False
            
    def run_simulation(self, duration_minutes=60):
        """Run Bitcoin BOS simulation"""
        print(f"Starting Bitcoin BOS Simulation")
        print(f"Duration: {duration_minutes} minutes")
        print(f"Webhook: {self.webhook_url}")
        print(f"Starting BTC Price: ${self.btc_price:,.2f}")
        print("=" * 50)
        
        start_time = datetime.utcnow()
        signals_sent = 0
        
        try:
            while True:
                # Check for BOS signal
                signal = self.detect_bos_signal()
                
                if signal:
                    if self.send_signal(signal):
                        signals_sent += 1
                        
                # Wait 30 seconds between checks
                time.sleep(30)
                
                # Check duration
                elapsed = (datetime.utcnow() - start_time).total_seconds() / 60
                if elapsed >= duration_minutes:
                    break
                    
                # Progress update every 5 minutes
                if int(elapsed) % 5 == 0 and elapsed > 0:
                    print(f"Progress: {elapsed:.0f}/{duration_minutes} min, "
                          f"Signals: {signals_sent}, BTC: ${self.btc_price:,.2f}")
                    
        except KeyboardInterrupt:
            print("\nSimulation stopped by user")
            
        print(f"\nSimulation Complete!")
        print(f"Duration: {elapsed:.1f} minutes")
        print(f"Signals sent: {signals_sent}")
        print(f"Final BTC price: ${self.btc_price:,.2f}")

if __name__ == '__main__':
    print("MikroBot Bitcoin Weekend Testing")
    print("1. Make sure Kafka Bridge is running (port 5000)")
    print("2. Start MCP Agent and MT5 Executor")
    print("3. This simulator will generate realistic Bitcoin BOS signals")
    print()
    
    duration = input("Simulation duration in minutes (default 60): ").strip()
    duration = int(duration) if duration.isdigit() else 60
    
    simulator = CryptoBOSSimulator()
    simulator.run_simulation(duration)