"""
WebSocket routing configuration for MikroBot real-time updates
Session #10 - Enterprise WebSocket Implementation
"""

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Main trading dashboard WebSocket
    re_path(r'ws/dashboard/$', consumers.DashboardConsumer.as_asgi()),
    
    # Enterprise strategy updates  
    re_path(r'ws/enterprise/$', consumers.EnterpriseConsumer.as_asgi()),
    
    # U-Cell performance monitoring
    re_path(r'ws/ucell/$', consumers.UCellConsumer.as_asgi()),
    
    # Trading signals and execution
    re_path(r'ws/trading/$', consumers.TradingConsumer.as_asgi()),
    
    # Account and balance updates
    re_path(r'ws/account/$', consumers.AccountConsumer.as_asgi()),
    
    # General notifications
    re_path(r'ws/notifications/$', consumers.NotificationConsumer.as_asgi()),
]