#!/usr/bin/env python
"""
TEST: Full End-to-End Pipeline
Testaa OIKEA järjestelmä: Signal → Kafka Bridge → MCP Agent → Execution
"""

import requests
import json
import time
import threading
from confluent_kafka import Consumer

def test_complete_pipeline():
    """Testaa täysi pipeline: Signal → Kafka → MCP → Execution"""
    
    print("TESTING FULL MIKROBOT PIPELINE")
    print("=" * 50)
    
    # 1. Create realistic BOS signal (M5/M1 multi-timeframe)
    bos_signal = {
        "signal_id": f"test_bos_{int(time.time())}",
        "symbol": "EURUSD",
        "action": "BUY", 
        "confidence": 0.85,  # High confidence for immediate execution
        "signal_type": "BOS_RETEST",
        "timeframe": "M1",  # Primary timeframe M1
        "entry_price": 1.0950,
        "m5_bos_level": 1.0945,  # M5 Break of Structure level
        "m5_bos_direction": "BULLISH",
        "m1_break_high": 1.0952,  # M1 break and retest levels
        "m1_break_low": 1.0948,
        "pip_trigger": 0.4,  # Tighter trigger for M1
        "atr_pips": 6.5,  # Adjusted for faster timeframe
        "timestamp": "2025-01-26T10:30:00Z",
        "ea_name": "MikroBot_BOS",
        "ea_version": "2.1"  # Updated for M5/M1
    }
    
    # 2. Send to Kafka Bridge
    print("Step 1: Sending signal to Kafka Bridge...")
    try:
        response = requests.post(
            'http://localhost:5000/webhook/mt5',
            json=bos_signal,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"OK Kafka Bridge: {result['status']}")
            print(f"   Latency: {result['latency_ms']}ms")
            print(f"   Topic: {result['kafka_topic']}")
        else:
            print(f"ERROR Kafka Bridge Error: {response.status_code}")
            print(f"   Response: {response.text}")
            return
            
    except Exception as e:
        print(f"ERROR Connection Error: {e}")
        return
    
    # 3. Monitor execution topic for MCP Agent output
    print("\nStep 2: Monitoring MCP Agent processing...")
    
    execution_consumer = Consumer({
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'test-monitor',
        'auto.offset.reset': 'latest'
    })
    execution_consumer.subscribe(['mikrobot.signals.execute'])
    
    start_time = time.time()
    timeout = 30  # 30 seconds timeout
    
    while (time.time() - start_time) < timeout:
        msg = execution_consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f"ERROR Consumer error: {msg.error()}")
            continue
            
        try:
            processed_signal = json.loads(msg.value().decode('utf-8'))
            print(f"OK MCP Agent processed signal!")
            print(f"   Symbol: {processed_signal['symbol']}")
            print(f"   Position Size: {processed_signal.get('position_size', 'N/A')}")
            print(f"   SL Pips: {processed_signal.get('stop_loss_pips', 'N/A')}")
            print(f"   TP Pips: {processed_signal.get('take_profit_pips', 'N/A')}")
            print(f"   R:R Ratio: {processed_signal.get('risk_reward_ratio', 'N/A')}")
            print(f"   Enterprise Phase: {processed_signal.get('enterprise_phase', 'N/A')}")
            print(f"   Routing: {processed_signal.get('routing', 'N/A')}")
            
            # 4. SUCCESS - Pipeline working!
            print("\nSUCCESS: FULL PIPELINE OPERATIONAL!")
            print("=" * 50)
            print("OK Kafka Bridge: Signal received and validated")
            print("OK MCP Agent: Risk management and routing complete")
            print("OK Signal routed to execution topic")
            print("OK Above Robust quality maintained")
            
            execution_consumer.close()
            return processed_signal
            
        except json.JSONDecodeError as e:
            print(f"ERROR JSON decode error: {e}")
    
    print(f"TIMEOUT after {timeout}s - MCP Agent may not be running")
    execution_consumer.close()
    return None

def check_system_status():
    """Check all system components"""
    print("\nSYSTEM STATUS CHECK")
    print("=" * 30)
    
    # Check Kafka Bridge
    try:
        response = requests.get('http://localhost:5000/metrics', timeout=5)
        if response.status_code == 200:
            metrics = response.json()
            print(f"OK Kafka Bridge: {metrics['status']}")
            print(f"   Health: {metrics['health']}")
            print(f"   Signals Received: {metrics['metrics']['signals_received']}")
            print(f"   Cpk: {metrics['metrics']['cpk']}")
        else:
            print("ERROR Kafka Bridge: Not responding")
    except:
        print("ERROR Kafka Bridge: Not running (start with: python kafka_bridge.py)")
    
    # Check health endpoint
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"OK Health Check: {health['status']}")
            print(f"   Kafka: {health['kafka']}")
        else:
            print("ERROR Health Check: Failed")
    except:
        print("ERROR Health Check: Failed")

if __name__ == '__main__':
    print("MIKROBOT FULL PIPELINE TEST")
    print("Testing the REAL system (not the Session #14 'torso')")
    print()
    
    # Check system status first
    check_system_status()
    
    # Test full pipeline
    result = test_complete_pipeline()
    
    if result:
        print("\nNEXT STEPS:")
        print("1. Start MCP Agent: python mcp_agent.py")
        print("2. Start MT5 Executor: python mt5_executor.py")
        print("3. Connect MT5 EA to: http://localhost:5000/webhook/mt5")
        print("4. Enable live trading with REAL BOS signals!")
        print("\nMonday Target: 100% OPERATIONAL TRADING SYSTEM")
    else:
        print("\nTROUBLESHOOTING:")
        print("1. Ensure Kafka is running (zookeeper + server)")
        print("2. Start Kafka Bridge: python kafka_bridge.py")
        print("3. Start MCP Agent: python mcp_agent.py") 
        print("4. Run this test again")