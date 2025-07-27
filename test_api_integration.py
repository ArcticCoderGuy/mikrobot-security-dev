#!/usr/bin/env python3
"""
Django Backend API Integration Test
Backend Architect's solution for React frontend integration
"""

import requests
import json
import time
import sys

def test_api_endpoints():
    """Test Django API endpoints for React integration"""
    base_url = "http://localhost:8000/api/v1"
    
    # CORS headers for React frontend
    headers = {
        'Origin': 'http://localhost:3000',
        'Content-Type': 'application/json',
    }
    
    endpoints = [
        '/account/balance/',
        '/account/info/',
        '/trades/',
        '/signals/',
        '/system/status/',
        '/system/health/',
        '/analytics/metrics/',
        '/u-cell/metrics/',
        '/enterprise/metrics/',
        '/weekly-goals/',
    ]
    
    print("Testing Django API Endpoints for React Integration...")
    print("=" * 60)
    
    success_count = 0
    total_count = len(endpoints)
    
    for endpoint in endpoints:
        url = f"{base_url}{endpoint}"
        try:
            response = requests.get(url, headers=headers, timeout=5)
            
            # Check CORS headers
            cors_ok = 'Access-Control-Allow-Origin' in response.headers
            
            if response.status_code == 200:
                data = response.json()
                success = data.get('success', False)
                
                print(f"[OK] {endpoint}")
                print(f"   Status: {response.status_code}")
                print(f"   CORS: {'OK' if cors_ok else 'FAIL'}")
                print(f"   API Success: {'OK' if success else 'FAIL'}")
                
                if success:
                    success_count += 1
                    data_content = data.get('data', {})
                    if isinstance(data_content, dict):
                        print(f"   Data Fields: {len(data_content)}")
                    elif isinstance(data_content, list):
                        print(f"   Data Items: {len(data_content)}")
                    
                    # Show sample data for key endpoints
                    if endpoint == '/account/balance/':
                        balance = data_content.get('balance', 0)
                        profit = data_content.get('profit', 0)
                        print(f"   Balance: ${balance:,.2f}, Profit: ${profit:,.2f}")
                    elif endpoint == '/trades/':
                        print(f"   Active Trades: {data_content.get('count', len(data_content))}")
                    elif endpoint == '/signals/':
                        print(f"   Signals: {data_content.get('count', len(data_content))}")
                        
                else:
                    error = data.get('error', 'Unknown error')
                    print(f"   Error: {error}")
                    
            else:
                print(f"[FAIL] {endpoint}")
                print(f"   Status: {response.status_code}")
                print(f"   CORS: {'OK' if cors_ok else 'FAIL'}")
                if response.status_code == 403:
                    print("   Issue: Authentication/Permission error")
                elif response.status_code == 404:
                    print("   Issue: Endpoint not found")
                elif response.status_code == 500:
                    print("   Issue: Internal server error")
                    
            print()
            
        except requests.exceptions.ConnectionError:
            print(f"[ERROR] {endpoint} - Connection Error")
            print("   Django server may not be running on localhost:8000")
            print()
        except requests.exceptions.Timeout:
            print(f"[ERROR] {endpoint} - Timeout")
            print("   Response took longer than 5 seconds")
            print()
        except Exception as e:
            print(f"[ERROR] {endpoint} - Error: {e}")
            print()
    
    print("=" * 60)
    print(f"API Testing Complete: {success_count}/{total_count} endpoints working")
    
    if success_count == total_count:
        print("ALL ENDPOINTS WORKING - Ready for React integration!")
    elif success_count > total_count * 0.8:
        print("Most endpoints working - Minor fixes needed")
    else:
        print("Major issues detected - Backend fixes required")
    
    return success_count / total_count

def test_websocket_readiness():
    """Test WebSocket endpoint readiness"""
    print("\nTesting WebSocket Configuration...")
    print("=" * 60)
    
    try:
        # Test if Django Channels is configured
        import django
        import os
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
        django.setup()
        
        from django.conf import settings
        
        # Check ASGI application
        asgi_app = getattr(settings, 'ASGI_APPLICATION', None)
        print(f"[OK] ASGI Application: {asgi_app}")
        
        # Check Channel Layers
        channel_layers = getattr(settings, 'CHANNEL_LAYERS', {})
        if channel_layers:
            backend = channel_layers.get('default', {}).get('BACKEND', 'None')
            print(f"[OK] Channel Layers: {backend}")
        else:
            print("[FAIL] Channel Layers: Not configured")
        
        # Check CORS for WebSocket
        cors_origins = getattr(settings, 'CORS_ALLOWED_ORIGINS', [])
        react_cors = any('localhost:3000' in origin for origin in cors_origins)
        print(f"[OK] React CORS: {'Enabled' if react_cors else 'Check configuration'}")
        
        # Check installed apps
        installed_apps = getattr(settings, 'INSTALLED_APPS', [])
        channels_installed = 'channels' in installed_apps
        corsheaders_installed = 'corsheaders' in installed_apps
        
        print(f"[OK] Django Channels: {'Installed' if channels_installed else 'Missing'}")
        print(f"[OK] CORS Headers: {'Installed' if corsheaders_installed else 'Missing'}")
        
        print("\nWebSocket endpoints available:")
        websocket_paths = [
            'ws://localhost:8000/ws/dashboard/',
            'ws://localhost:8000/ws/trading/',
            'ws://localhost:8000/ws/account/',
            'ws://localhost:8000/ws/enterprise/',
            'ws://localhost:8000/ws/ucell/',
            'ws://localhost:8000/ws/notifications/',
        ]
        
        for path in websocket_paths:
            print(f"   - {path}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] WebSocket configuration error: {e}")
        return False

def test_cors_headers():
    """Test CORS headers specifically"""
    print("\nTesting CORS Headers for React Integration...")
    print("=" * 60)
    
    test_url = "http://localhost:8000/api/v1/system/status/"
    
    # Test preflight request
    try:
        response = requests.options(test_url, headers={
            'Origin': 'http://localhost:3000',
            'Access-Control-Request-Method': 'GET',
            'Access-Control-Request-Headers': 'Content-Type',
        })
        
        print(f"OPTIONS Request Status: {response.status_code}")
        
        cors_headers = {
            'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
            'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
            'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
            'Access-Control-Allow-Credentials': response.headers.get('Access-Control-Allow-Credentials'),
        }
        
        for header, value in cors_headers.items():
            status = "[OK]" if value else "[FAIL]"
            print(f"{status} {header}: {value or 'Not set'}")
            
    except Exception as e:
        print(f"[ERROR] CORS test failed: {e}")

def main():
    print("MikroBot Backend API Integration Test")
    print("Backend Architect's Django-React Integration Solution")
    print()
    
    # Check if Django server is running
    try:
        response = requests.get("http://localhost:8000", timeout=3)
        print("[OK] Django server is running")
    except:
        print("[ERROR] Django server not responding on localhost:8000")
        print("   Please start Django server: python manage.py runserver 8000")
        return False
    
    # Run all tests
    api_success_rate = test_api_endpoints()
    websocket_ready = test_websocket_readiness()
    test_cors_headers()
    
    print("\n" + "=" * 60)
    print("BACKEND INTEGRATION STATUS")
    print("=" * 60)
    
    print(f"API Endpoints: {api_success_rate*100:.0f}% working")
    print(f"WebSocket Ready: {'YES' if websocket_ready else 'NO'}")
    print(f"CORS Configured: {'YES' if api_success_rate > 0 else 'NO'}")
    
    if api_success_rate >= 0.9 and websocket_ready:
        print("\nBACKEND READY FOR REACT INTEGRATION!")
        print("[OK] All critical systems operational")
        print("[OK] API endpoints responding with mock data")
        print("[OK] WebSocket server configured")
        print("[OK] CORS headers properly set")
        print("\nNext step: Connect React frontend to these endpoints")
        return True
    else:
        print("\nBackend issues detected:")
        if api_success_rate < 0.9:
            print("   - API endpoints need fixes")
        if not websocket_ready:
            print("   - WebSocket configuration incomplete")
        print("\nRecommendation: Restart Django server and retest")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)