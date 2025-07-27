#!/usr/bin/env python
"""
MikroBot Django Access Fix - Multi-Agent Parallel Solution
Session #16 - Complete Django Browser Access Restoration
"""

import os
import sys
import subprocess
import socket
import time
from pathlib import Path

class DjangoAccessFixer:
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.env_file = self.project_dir / '.env'
        
    def step1_windows_firewall_fix(self):
        """Agent 1: Fix Windows Firewall"""
        print("\n🔧 STEP 1: Windows Firewall Configuration")
        print("=" * 50)
        
        commands = [
            # Add firewall rules for Django ports
            'netsh advfirewall firewall add rule name="Django Dev Server 8000" dir=in action=allow protocol=TCP localport=8000',
            'netsh advfirewall firewall add rule name="Django Dev Server 8001" dir=in action=allow protocol=TCP localport=8001',
            'netsh advfirewall firewall add rule name="Django Dev Server 8080" dir=in action=allow protocol=TCP localport=8080',
            # Also add rules for WebSocket
            'netsh advfirewall firewall add rule name="Django WebSocket" dir=in action=allow protocol=TCP localport=8000-8010'
        ]
        
        for cmd in commands:
            print(f"Executing: {cmd}")
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                if result.returncode == 0:
                    print("✅ Success")
                else:
                    print(f"⚠️  Warning: {result.stderr}")
            except Exception as e:
                print(f"❌ Error: {e}")
                
        print("\n💡 Alternative: If running as non-admin, manually add firewall rules:")
        print("   1. Open Windows Defender Firewall")
        print("   2. Click 'Allow an app or feature'")
        print("   3. Add Python.exe with ports 8000, 8001, 8080")
        
    def step2_update_env_file(self):
        """Agent 2: Update .env configuration"""
        print("\n🔧 STEP 2: Update .env Configuration")
        print("=" * 50)
        
        env_updates = {
            'DEBUG': 'True',
            'ALLOWED_HOSTS': 'localhost,127.0.0.1,0.0.0.0,[::1],testserver',
            'SECURE_SSL_REDIRECT': 'False',
            'SESSION_COOKIE_SECURE': 'False',
            'CSRF_COOKIE_SECURE': 'False',
            'SECURE_HSTS_SECONDS': '0',
            'SECURE_HSTS_INCLUDE_SUBDOMAINS': 'False',
            'SECURE_HSTS_PRELOAD': 'False',
            'SECURE_BROWSER_XSS_FILTER': 'False',
            'SECURE_CONTENT_TYPE_NOSNIFF': 'False',
            'CORS_ALLOW_ALL_ORIGINS': 'True',  # For development only
        }
        
        # Read existing .env
        env_content = []
        existing_keys = set()
        
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                for line in f:
                    key = line.split('=')[0].strip()
                    if key and not line.strip().startswith('#'):
                        existing_keys.add(key)
                    env_content.append(line)
        
        # Update or add new values
        for key, value in env_updates.items():
            if key not in existing_keys:
                env_content.append(f"{key}={value}\n")
                print(f"✅ Added: {key}={value}")
            else:
                print(f"ℹ️  Exists: {key} (check value manually)")
                
        # Write back
        with open(self.env_file, 'w') as f:
            f.writelines(env_content)
            
        print("\n✅ .env file updated for development access")
        
    def step3_create_dev_settings(self):
        """Agent 3: Create development-specific settings"""
        print("\n🔧 STEP 3: Create Development Settings Override")
        print("=" * 50)
        
        dev_settings = '''"""
Development settings override for browser access
"""
import os
from pathlib import Path

# SECURITY WARNING: Only use these settings in development!
DEBUG = True
ALLOWED_HOSTS = ['*']  # Allow all hosts in development

# Disable all security features for local development
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_BROWSER_XSS_FILTER = False
SECURE_CONTENT_TYPE_NOSNIFF = False

# CORS settings for development
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# Ensure we bind to all interfaces
# This can be set when running: python manage.py runserver 0.0.0.0:8000

print("⚠️  DEVELOPMENT SETTINGS ACTIVE - DO NOT USE IN PRODUCTION!")
'''
        
        settings_dev_file = self.project_dir / 'mikrobot_mcp' / 'settings_dev.py'
        with open(settings_dev_file, 'w') as f:
            f.write(dev_settings)
            
        print(f"✅ Created: {settings_dev_file}")
        print("\nTo use: set DJANGO_SETTINGS_MODULE=mikrobot_mcp.settings_dev")
        
    def step4_create_startup_scripts(self):
        """Agent 4: Create easy startup scripts"""
        print("\n🔧 STEP 4: Create Startup Scripts")
        print("=" * 50)
        
        # Windows batch script
        bat_script = '''@echo off
echo Starting MikroBot Django Server...
echo ================================

REM Kill any existing Django processes
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *manage.py runserver*" 2>nul

REM Set development environment
set DJANGO_SETTINGS_MODULE=mikrobot_mcp.settings
set PYTHONUNBUFFERED=1

REM Start Django on all interfaces
echo.
echo Starting Django server on http://0.0.0.0:8000
echo Access via: http://localhost:8000 or http://127.0.0.1:8000
echo.
python manage.py runserver 0.0.0.0:8000

pause
'''
        
        bat_file = self.project_dir / 'start_django_dev.bat'
        with open(bat_file, 'w') as f:
            f.write(bat_script)
            
        print(f"✅ Created: {bat_file}")
        
        # Python script for cross-platform
        py_script = '''#!/usr/bin/env python
"""Start Django with proper development settings"""
import os
import sys
import subprocess

def start_django():
    os.environ['DJANGO_SETTINGS_MODULE'] = 'mikrobot_mcp.settings'
    os.environ['PYTHONUNBUFFERED'] = '1'
    
    print("🚀 Starting MikroBot Django Server")
    print("=" * 50)
    print("Server: http://0.0.0.0:8000")
    print("Access: http://localhost:8000")
    print("=" * 50)
    
    subprocess.run([
        sys.executable, 'manage.py', 'runserver', '0.0.0.0:8000'
    ])

if __name__ == '__main__':
    start_django()
'''
        
        py_file = self.project_dir / 'start_django.py'
        with open(py_file, 'w') as f:
            f.write(py_script)
            
        print(f"✅ Created: {py_file}")
        
    def step5_test_connectivity(self):
        """Agent 5: Test connectivity"""
        print("\n🔧 STEP 5: Test Connectivity")
        print("=" * 50)
        
        # Check if port 8000 is available
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 8000))
        sock.close()
        
        if result == 0:
            print("✅ Port 8000 is already in use (Django might be running)")
        else:
            print("ℹ️  Port 8000 is available")
            
        # Test URLs to try
        test_urls = [
            'http://localhost:8000',
            'http://127.0.0.1:8000',
            'http://0.0.0.0:8000',
        ]
        
        print("\n📝 Test these URLs in your browser:")
        for url in test_urls:
            print(f"   - {url}")
            print(f"   - {url}/admin/")
            print(f"   - {url}/api/v1/")
            
    def run_all_fixes(self):
        """Execute all fixes"""
        print("🚀 MikroBot Django Access Fix - Multi-Agent Solution")
        print("=" * 60)
        
        # Check if running as admin
        try:
            is_admin = os.getuid() == 0
        except AttributeError:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
            
        if not is_admin:
            print("⚠️  WARNING: Not running as administrator")
            print("   Some firewall fixes may require admin rights")
            print()
        
        # Run all steps
        self.step1_windows_firewall_fix()
        self.step2_update_env_file()
        self.step3_create_dev_settings()
        self.step4_create_startup_scripts()
        self.step5_test_connectivity()
        
        print("\n" + "=" * 60)
        print("✅ DJANGO ACCESS FIX COMPLETE!")
        print("=" * 60)
        print("\n🎯 NEXT STEPS:")
        print("1. Run as Administrator for firewall rules (if needed)")
        print("2. Execute: python start_django.py")
        print("3. Open browser: http://localhost:8000")
        print("\n💡 Quick Start:")
        print("   start_django_dev.bat  (Windows)")
        print("   python start_django.py (Cross-platform)")
        

if __name__ == '__main__':
    fixer = DjangoAccessFixer()
    fixer.run_all_fixes()