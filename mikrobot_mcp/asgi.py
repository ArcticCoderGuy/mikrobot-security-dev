"""
ASGI config for mikrobot_mcp project - WebSocket Support

It exposes the ASGI callable as a module-level variable named ``application``.
Supports both HTTP and WebSocket protocols for real-time trading updates.
"""

import os
import django

# Setup Django FIRST
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
django.setup()

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from core.websocket_auth import TokenAuthMiddlewareStack
from channels.security.websocket import AllowedHostsOriginValidator

# Import routing after Django is setup
import core.routing

# Initialize Django ASGI application early to ensure Django is ready
django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    # HTTP requests
    "http": django_asgi_app,
    
    # WebSocket requests with authentication and origin validation
    "websocket": AllowedHostsOriginValidator(
        TokenAuthMiddlewareStack(
            URLRouter(
                core.routing.websocket_urlpatterns
            )
        )
    ),
})
