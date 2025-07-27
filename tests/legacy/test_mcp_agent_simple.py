#!/usr/bin/env python
"""
Simple test for MCP Agent - minimal version
"""

from confluent_kafka import Consumer, Producer
import json
import time

def test_mcp_consumer():
    """Test MCP Agent-style consumer"""
    consumer = Consumer({
        'bootstrap.servers': 'localhost:9092',
        'group.id': 'test-mcp-group',  # Different group
        'auto.offset.reset': 'latest'  # Start from latest
    })
    consumer.subscribe(['mikrobot.signals.raw'])
    
    producer = Producer({'bootstrap.servers': 'localhost:9092'})
    
    print("Test MCP Agent Consumer starting...")
    print("Waiting for new messages (15 seconds)...")
    
    processed = 0
    start_time = time.time()
    
    while (time.time() - start_time) < 15:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print(f"ERROR: {msg.error()}")
            continue
            
        try:
            signal = json.loads(msg.value().decode('utf-8'))
            print(f"\nProcessing signal: {signal.get('symbol', 'unknown')}")
            
            # Simple processing - add MCP fields
            signal['mcp_processed'] = True
            signal['mcp_timestamp'] = time.time()
            signal['position_size'] = 0.05  # Simple calculation
            signal['confidence'] = float(signal.get('confidence', 0))
            
            # Route based on confidence
            if signal['confidence'] >= 0.8:
                topic = 'mikrobot.signals.execute'
                signal['routing'] = 'immediate_execution'
                print(f"  -> EXECUTE (confidence: {signal['confidence']})")
            elif signal['confidence'] >= 0.6:
                topic = 'mikrobot.signals.analyze'
                signal['routing'] = 'further_analysis'
                print(f"  -> ANALYZE (confidence: {signal['confidence']})")
            else:
                topic = 'mikrobot.signals.queue'
                signal['routing'] = 'queued'
                print(f"  -> QUEUE (confidence: {signal['confidence']})")
            
            # Send to target topic
            producer.produce(topic, json.dumps(signal))
            producer.flush()
            
            processed += 1
            print(f"  OK Sent to {topic}")
            
        except Exception as e:
            print(f"ERROR processing message: {e}")
    
    consumer.close()
    print(f"\nProcessed {processed} signals")
    return processed > 0

if __name__ == '__main__':
    print("SIMPLE MCP AGENT TEST")
    print("=" * 25)
    
    # Test the consumer
    success = test_mcp_consumer()
    
    if success:
        print("\nOK MCP Agent style processing works!")
        print("The issue may be with the full MCP Agent code")
    else:
        print("\nWARNING No new messages processed")
        print("Try sending a new signal while this is running")