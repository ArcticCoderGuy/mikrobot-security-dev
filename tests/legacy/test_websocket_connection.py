#!/usr/bin/env python
"""
Quick WebSocket connection test
"""

import asyncio
import websockets
import json
import sys

async def test_websocket_connection():
    """Test WebSocket connection to Django server"""
    uri = "ws://127.0.0.1:9999/ws/trading/"
    
    print(f"Attempting to connect to {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connected successfully!")
            
            # Send a test message
            test_message = {
                "type": "test_connection",
                "data": {"message": "Hello from test client"}
            }
            
            await websocket.send(json.dumps(test_message))
            print("✅ Test message sent")
            
            # Wait for response for 5 seconds
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"✅ Received response: {response}")
            except asyncio.TimeoutError:
                print("⚠️  No response received (timeout after 5s)")
                
    except ConnectionRefusedError:
        print("❌ Connection refused - Make sure Django server is running on port 9999")
        print("   Start with: python start_django_9999.py")
    except Exception as e:
        print(f"❌ Connection error: {e}")

def main():
    print("Testing WebSocket connection...")
    try:
        asyncio.run(test_websocket_connection())
    except KeyboardInterrupt:
        print("\nTest interrupted by user")

if __name__ == "__main__":
    main()