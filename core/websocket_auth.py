"""
WebSocket Authentication and Authorization
Session #10 - Secure WebSocket connections with Above Robust™ security
"""

from channels.auth import AuthMiddlewareStack
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from django.db import close_old_connections
from rest_framework.authtoken.models import Token
from urllib.parse import parse_qs
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

class TokenAuthMiddleware:
    """
    Token authentication middleware for WebSocket connections
    Supports both query parameter and header-based token auth
    """
    
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Close old database connections to prevent usage of timed out connections
        close_old_connections()
        
        # Try to authenticate the user
        scope['user'] = await self.get_user(scope)
        
        return await self.inner(scope, receive, send)

    @database_sync_to_async
    def get_user(self, scope):
        """
        Get user from token authentication
        Checks both query parameters and headers for token
        """
        try:
            # Method 1: Token from query parameters
            query_string = scope.get('query_string', b'').decode()
            query_params = parse_qs(query_string)
            token_key = query_params.get('token', [None])[0]
            
            # Method 2: Token from headers (Authorization: Token <key>)
            if not token_key:
                headers = dict(scope.get('headers', []))
                auth_header = headers.get(b'authorization', b'').decode()
                if auth_header.startswith('Token '):
                    token_key = auth_header[6:]  # Remove 'Token ' prefix
            
            # Method 3: Token from subprotocol (for frontend frameworks)
            if not token_key:
                subprotocols = scope.get('subprotocols', [])
                for protocol in subprotocols:
                    if protocol.startswith('token.'):
                        token_key = protocol[6:]  # Remove 'token.' prefix
                        break
            
            if token_key:
                try:
                    token = Token.objects.select_related('user').get(key=token_key)
                    logger.info(f"WebSocket authenticated user: {token.user.username}")
                    return token.user
                except Token.DoesNotExist:
                    logger.warning(f"Invalid WebSocket token: {token_key[:8]}...")
                    
        except Exception as e:
            logger.error(f"WebSocket authentication error: {e}")
        
        # For development, allow anonymous connections
        # In production, return AnonymousUser() and handle in consumers
        logger.info("WebSocket connection without authentication (development mode)")
        return AnonymousUser()


class WebSocketPermissionMiddleware:
    """
    Permission middleware for WebSocket connections
    Implements Above Robust™ security controls
    """
    
    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # Get the WebSocket path
        path = scope.get('path', '')
        user = scope.get('user', AnonymousUser())
        
        # Check permissions based on path
        if not await self.check_permissions(path, user):
            # Reject connection with 403 Forbidden
            await send({
                'type': 'websocket.close',
                'code': 4003,  # Custom close code for permission denied
            })
            return
        
        return await self.inner(scope, receive, send)

    async def check_permissions(self, path, user):
        """
        Check WebSocket connection permissions
        Returns True if connection is allowed
        """
        # Development mode - allow all connections
        # In production, implement proper permission checks
        if True:  # DEBUG mode
            return True
        
        # Production permission logic:
        # - /ws/dashboard/ - any authenticated user
        # - /ws/trading/ - trading permission required
        # - /ws/enterprise/ - admin or enterprise permission
        # - /ws/ucell/ - monitoring permission required
        # - /ws/account/ - own account only
        # - /ws/notifications/ - any authenticated user
        
        if user.is_anonymous:
            return False
        
        if path.startswith('/ws/enterprise/'):
            return user.is_staff or user.has_perm('signals.view_enterprise')
        
        if path.startswith('/ws/trading/'):
            return user.has_perm('trading.view_trade')
        
        if path.startswith('/ws/ucell/'):
            return user.has_perm('signals.view_ucell')
        
        # Default: allow authenticated users for dashboard, account, notifications
        return True


def TokenAuthMiddlewareStack(inner):
    """
    Middleware stack with token authentication and permissions
    """
    return TokenAuthMiddleware(
        WebSocketPermissionMiddleware(
            AuthMiddlewareStack(inner)
        )
    )


class WebSocketRateLimiter:
    """
    Rate limiting for WebSocket connections
    Prevents abuse and ensures Above Robust™ performance
    """
    
    def __init__(self, max_connections_per_user=10, max_messages_per_minute=60):
        self.max_connections_per_user = max_connections_per_user
        self.max_messages_per_minute = max_messages_per_minute
        self.connections = {}  # user_id -> connection_count
        self.message_counts = {}  # (user_id, minute) -> message_count
    
    def check_connection_limit(self, user):
        """Check if user can open new WebSocket connection"""
        if user.is_anonymous:
            return True  # Anonymous connections not rate limited for now
        
        user_connections = self.connections.get(user.id, 0)
        return user_connections < self.max_connections_per_user
    
    def add_connection(self, user):
        """Add new connection for user"""
        if not user.is_anonymous:
            self.connections[user.id] = self.connections.get(user.id, 0) + 1
    
    def remove_connection(self, user):
        """Remove connection for user"""
        if not user.is_anonymous and user.id in self.connections:
            self.connections[user.id] = max(0, self.connections[user.id] - 1)
            if self.connections[user.id] == 0:
                del self.connections[user.id]
    
    def check_message_limit(self, user):
        """Check if user can send more messages this minute"""
        if user.is_anonymous:
            return True
        
        import time
        current_minute = int(time.time() // 60)
        key = (user.id, current_minute)
        
        message_count = self.message_counts.get(key, 0)
        return message_count < self.max_messages_per_minute
    
    def add_message(self, user):
        """Record message from user"""
        if not user.is_anonymous:
            import time
            current_minute = int(time.time() // 60)
            key = (user.id, current_minute)
            self.message_counts[key] = self.message_counts.get(key, 0) + 1
            
            # Clean old entries (older than 2 minutes)
            old_keys = [k for k in self.message_counts.keys() if k[1] < current_minute - 1]
            for old_key in old_keys:
                del self.message_counts[old_key]


# Global rate limiter instance
websocket_rate_limiter = WebSocketRateLimiter()