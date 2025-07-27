#!/usr/bin/env python
"""
WebSocket-enabled Django server startup with better error handling
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

def main():
    print("Starting MikroBot WebSocket Server on port 9999...")
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
    
    try:
        # Setup Django
        django.setup()
        print("✅ Django setup complete")
        
        # Test ASGI application
        from mikrobot_mcp.asgi import application
        print("✅ ASGI application loaded")
        
        # Test WebSocket routing
        from core.routing import websocket_urlpatterns
        print(f"✅ WebSocket routing: {len(websocket_urlpatterns)} patterns")
        
    except Exception as e:
        print(f"❌ Setup error: {e}")
        return
    
    print("")
    print("🚀 Starting WebSocket server...")
    print("📡 WebSocket: ws://127.0.0.1:9999/ws/trading/")
    print("🌐 API: http://127.0.0.1:9999/api/")
    print("⚙️  Admin: http://127.0.0.1:9999/admin/")
    print("Press Ctrl+C to stop")
    print("")
    
    try:
        # Use Daphne directly for WebSocket support
        import subprocess
        subprocess.run([
            sys.executable, '-m', 'daphne',
            '-b', '127.0.0.1',
            '-p', '9999',
            '--verbosity', '2',
            'mikrobot_mcp.asgi:application'
        ])
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Daphne startup failed: {e}")
        print("\nTrying fallback with Django runserver (no WebSocket)...")
        
        try:
            # Fallback: Regular Django server
            sys.argv = ['manage.py', 'runserver', '127.0.0.1:9999']
            execute_from_command_line(sys.argv)
        except Exception as e2:
            print(f"❌ Fallback also failed: {e2}")

if __name__ == "__main__":
    main()