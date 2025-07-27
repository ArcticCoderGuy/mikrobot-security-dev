#!/usr/bin/env python
"""
Quick Bitcoin test - Single signal
"""

import requests
import json
from datetime import datetime

def send_single_bitcoin_signal():
    """Send one Bitcoin signal for testing"""
    
    signal = {
        "symbol": "BTCUSD",
        "action": "BUY",
        "confidence": 0.85,
        "trigger_price": 45000.0,
        "ea_name": "CryptoBOS_Test",
        "signal_type": "BOS_RETEST_CRYPTO",
        "timeframe": "H1",
        "atr_pips": 500,
        "pip_trigger": 100,
        "timestamp": datetime.utcnow().isoformat(),
        "weekend_test": True
    }
    
    try:
        print("Sending Bitcoin test signal...")
        response = requests.post(
            "http://localhost:5000/webhook/mt5",
            json=signal,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"SUCCESS: Signal accepted!")
            print(f"Signal ID: {result.get('signal_id')}")
            print(f"Latency: {result.get('latency_ms')}ms")
            print(f"Topic: {result.get('kafka_topic')}")
            return True
        else:
            print(f"FAILED: Status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == '__main__':
    print("=== Quick Bitcoin Signal Test ===")
    success = send_single_bitcoin_signal()
    
    if success:
        print("\nNow check:")
        print("1. U-Cell 2 metrics: curl http://localhost:5000/metrics")
        print("2. MCP Agent should process the signal")
        print("3. Check Kafka topics for message flow")
    else:
        print("\nCheck that U-Cell 2 is running on port 5000")