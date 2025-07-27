#!/usr/bin/env python
"""
Debug Django server startup
"""

import os
import sys
import django

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')

print("1. Setting up Django...")
try:
    django.setup()
    print("   Django setup: OK")
except Exception as e:
    print(f"   Django setup failed: {e}")
    sys.exit(1)

print("2. Testing database...")
try:
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    print("   Database: OK")
except Exception as e:
    print(f"   Database failed: {e}")

print("3. Testing models...")
try:
    from signals.models import MQL5Signal
    count = MQL5Signal.objects.count()
    print(f"   Models: OK ({count} signals)")
except Exception as e:
    print(f"   Models failed: {e}")

print("4. Starting simple Django server...")
try:
    from django.core.management import execute_from_command_line
    print("   Starting on http://127.0.0.1:8002/")
    print("   Press Ctrl+C to stop")
    execute_from_command_line(['manage.py', 'runserver', '8002'])
except Exception as e:
    print(f"   Server failed: {e}")