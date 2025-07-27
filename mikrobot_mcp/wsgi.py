"""
WSGI config for mikrobot_mcp project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# Use Vercel-specific settings if deployed on Vercel
if os.environ.get('VERCEL'):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings_vercel')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')

application = get_wsgi_application()
