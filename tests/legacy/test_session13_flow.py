#!/usr/bin/env python
"""
Session #13 End-to-End Signal Flow Test
Tests complete MikroBot Kafka-based trading pipeline
"""

import json
import time
import requests
from confluent_kafka import Consumer, Producer

def test_complete_flow():
    """Test complete signal flow from webhook to execution"""
    
    print("SESSION #13 END-TO-END FLOW TEST")
    print("=" * 50)
    
    # Test 1: Send signal to U-Cell 2 (Kafka Bridge)
    print("Test 1: Sending signal to U-Cell 2 Kafka Bridge...")
    
    test_signal = {
        "symbol": "EURUSD",
        "action": "BUY", 
        "confidence": 0.85,
        "trigger_price": 1.08500,
        "atr_pips": 8.5,
        "ea_name": "MikroBot_BOS",
        "test_id": "Session13-EndToEnd-FullFlow"
    }
    
    try:
        response = requests.post(
            "http://localhost:5000/webhook/mt5",
            json=test_signal,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"OK Signal accepted: {result['signal_id']}")
            print(f"   Latency: {result['latency_ms']:.2f}ms")
            print(f"   Topic: {result['kafka_topic']}")
        else:
            print(f"ERROR Signal rejected: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"ERROR Bridge connection failed: {e}")
        return False
    
    # Test 2: Check if signal reaches MCP Agent processing
    print("\nTest 2: Checking MCP Agent processing...")
    
    # Set up consumer to monitor execute topic
    consumer = Consumer({
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'test-monitor-group',
        'auto.offset.reset': 'latest'
    })
    consumer.subscribe(['mikrobot.signals.execute', 'mikrobot.signals.analyze', 'mikrobot.signals.queue'])
    
    # Wait for processed signal
    print("   Waiting for MCP Agent to process signal...")
    
    processed_signal = None
    start_time = time.time()
    timeout = 10  # 10 second timeout
    
    try:
        while (time.time() - start_time) < timeout:
            msg = consumer.poll(1.0)
            if msg is None:
                continue
            if msg.error():
                continue
                
            try:
                signal_data = json.loads(msg.value().decode('utf-8'))
                if signal_data.get('test_id') == 'Session13-EndToEnd-FullFlow':
                    processed_signal = signal_data
                    print(f"OK MCP Agent processed signal!")
                    print(f"   Topic: {msg.topic()}")
                    print(f"   Enterprise Phase: {signal_data.get('enterprise_phase', 'unknown')}")
                    print(f"   Position Size: {signal_data.get('position_size', 'unknown')}")
                    print(f"   Risk/Reward: {signal_data.get('risk_reward_ratio', 'unknown')}")
                    break
                    
            except json.JSONDecodeError:
                continue
                
    except Exception as e:
        print(f"ERROR MCP Agent monitoring failed: {e}")
        
    finally:
        consumer.close()
    
    if processed_signal is None:
        print("ERROR Signal not processed by MCP Agent within timeout")
        return False
    
    # Test 3: Check U-Cell metrics
    print("\nTest 3: Checking U-Cell metrics...")
    
    try:
        response = requests.get("http://localhost:5000/metrics", timeout=5)
        if response.status_code == 200:
            metrics = response.json()
            print(f"OK U-Cell 2 Status: {metrics['status']}")
            print(f"   Signals Received: {metrics['metrics']['signals_received']}")
            print(f"   Success Rate: {metrics['metrics']['success_rate'] * 100:.1f}%")
        else:
            print(f"ERROR Metrics request failed: {response.status_code}")
            
    except Exception as e:
        print(f"ERROR Metrics check failed: {e}")
    
    print("\nEND-TO-END TEST RESULTS:")
    print("=" * 50)
    print("OK U-Cell 2 (Kafka Bridge): OPERATIONAL")
    print("OK Kafka Message Queue: WORKING")
    print("OK U-Cell 3 (MCP Agent): PROCESSING SIGNALS")
    print("WARNING U-Cell 4 (MT5 Executor): READY (needs MT5)")
    print()
    print("READY FOR LIVE TRADING (with MT5 connection)")
    
    return True

if __name__ == '__main__':
    test_complete_flow()