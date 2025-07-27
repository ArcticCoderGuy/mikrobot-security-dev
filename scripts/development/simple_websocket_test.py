#!/usr/bin/env python
"""
Simple WebSocket test using Django management command
"""

import os
import sys
import django

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
django.setup()

def test_django_websocket():
    """Test Django WebSocket setup"""
    print("Testing Django WebSocket configuration...")
    
    try:
        # Test Django Channels routing
        from core.routing import websocket_urlpatterns
        print(f"✅ WebSocket routing loaded: {len(websocket_urlpatterns)} patterns")
        
        # Test consumers
        from core.consumers import TradingConsumer
        print("✅ TradingConsumer imported successfully")
        
        # Test ASGI application
        from mikrobot_mcp.asgi import application
        print("✅ ASGI application loaded")
        
        print("\n🎯 Django WebSocket setup is ready!")
        print("You can now start the server with: python start_django_9999.py")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure Django Channels is installed: pip install channels")
    except Exception as e:
        print(f"❌ Configuration error: {e}")

if __name__ == "__main__":
    test_django_websocket()