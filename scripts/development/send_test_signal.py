#!/usr/bin/env python
"""
Send a fresh test signal for pipeline testing
"""

import requests
import json
import time

def send_fresh_signal():
    """Send a new signal with current timestamp"""
    
    # Create unique signal (M5/M1 multi-timeframe)
    timestamp = int(time.time())
    signal = {
        "signal_id": f"test_pipeline_{timestamp}",
        "symbol": "EURUSD",
        "action": "BUY",
        "confidence": 0.85,  # High confidence for execute topic
        "signal_type": "BOS_RETEST",
        "timeframe": "M1",  # Primary M1 timeframe
        "entry_price": 1.0955,
        "m5_bos_level": 1.0950,  # M5 structure level
        "m5_bos_direction": "BULLISH", 
        "m1_break_high": 1.0957,  # M1 break levels
        "m1_break_low": 1.0953,
        "pip_trigger": 0.4,  # Tighter for M1
        "atr_pips": 6.0,  # Adjusted for faster timeframe
        "timestamp": f"2025-01-26T{time.strftime('%H:%M:%S')}Z",
        "test_run": True,
        "session_id": timestamp
    }
    
    print(f"Sending fresh test signal: {signal['signal_id']}")
    
    try:
        response = requests.post(
            'http://localhost:5000/webhook/mt5',
            json=signal,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"OK Signal sent successfully")
            print(f"   Status: {result['status']}")
            print(f"   Latency: {result['latency_ms']}ms")
            return True
        else:
            print(f"ERROR: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == '__main__':
    print("SENDING FRESH TEST SIGNAL")
    print("=" * 30)
    send_fresh_signal()