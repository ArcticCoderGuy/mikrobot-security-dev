#!/usr/bin/env python
"""
Debug Kafka messages - check what's in the topics
"""

from confluent_kafka import Consumer, Producer
import json
import time

def check_raw_topic():
    """Check messages in raw topic"""
    consumer = Consumer({
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'debug-consumer',
        'auto.offset.reset': 'earliest'
    })
    consumer.subscribe(['mikrobot.signals.raw'])
    
    print("Checking mikrobot.signals.raw topic...")
    print("Waiting for messages (10 seconds)...")
    
    messages_found = 0
    start_time = time.time()
    
    while (time.time() - start_time) < 10:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f"ERROR: {msg.error()}")
            continue
            
        try:
            data = json.loads(msg.value().decode('utf-8'))
            messages_found += 1
            print(f"\nMessage {messages_found}:")
            print(f"  Symbol: {data.get('symbol', 'N/A')}")
            print(f"  Action: {data.get('action', 'N/A')}")
            print(f"  Confidence: {data.get('confidence', 'N/A')}")
            print(f"  Timestamp: {data.get('timestamp', 'N/A')}")
            
        except Exception as e:
            print(f"ERROR parsing message: {e}")
    
    consumer.close()
    
    if messages_found > 0:
        print(f"\nOK Found {messages_found} messages in raw topic")
    else:
        print("\nWARNING No messages found in raw topic")
    
    return messages_found > 0

def send_test_signal():
    """Send a test signal to verify producer works"""
    producer = Producer({'bootstrap.servers': 'localhost:9092'})
    
    test_signal = {
        "symbol": "EURUSD",
        "action": "BUY",
        "confidence": 0.85,
        "test": True,
        "timestamp": "2025-01-26T15:50:00Z"
    }
    
    print("\nSending test signal directly to Kafka...")
    try:
        producer.produce('mikrobot.signals.raw', json.dumps(test_signal))
        producer.flush()
        print("OK Test signal sent to mikrobot.signals.raw")
        return True
    except Exception as e:
        print(f"ERROR sending test signal: {e}")
        return False

if __name__ == '__main__':
    print("KAFKA MESSAGE DEBUG")
    print("=" * 30)
    
    # Check existing messages
    has_messages = check_raw_topic()
    
    if not has_messages:
        # Send test signal
        if send_test_signal():
            print("\nRechecking after test signal...")
            time.sleep(2)
            check_raw_topic()