"""
Real-time API endpoints for dashboard data
Secure API with proper authentication and CSRF protection
"""
from django.http import JsonResponse
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from core.authentication import WebhookAPIKeyAuthentication, WebhookAPIKeyPermission
from .utils import get_active_trades, get_mt5_account_info, get_sts_signals
import json
import logging

logger = logging.getLogger(__name__)

@api_view(['GET'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def live_trades_api(request):
    """
    API endpoint for live trade data
    Returns current MT5 positions with real-time P&L
    Requires API key authentication via X-API-Key header
    """
    try:
        trades = get_active_trades()
        logger.info(f"Live trades API accessed by user: {request.user}")
        return Response({
            'success': True,
            'trades': trades,
            'timestamp': int(__import__('time').time())
        }, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Live trades API error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def live_account_api(request):
    """
    API endpoint for live account information
    Requires API key authentication via X-API-Key header
    """
    try:
        account_info = get_mt5_account_info()
        logger.info(f"Live account API accessed by user: {request.user}")
        return Response({
            'success': True,
            'account': account_info,
            'timestamp': int(__import__('time').time())
        }, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Live account API error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([WebhookAPIKeyAuthentication])
@permission_classes([WebhookAPIKeyPermission])
def live_all_data_api(request):
    """
    Combined API endpoint for all dashboard data
    Requires API key authentication via X-API-Key header
    """
    try:
        trades = get_active_trades()
        account_info = get_mt5_account_info()
        sts_signals = get_sts_signals()
        
        logger.info(f"Live all data API accessed by user: {request.user}")
        return Response({
            'success': True,
            'data': {
                'trades': trades,
                'account': account_info,
                'sts_signals': sts_signals,
                'timestamp': int(__import__('time').time())
            }
        }, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Live all data API error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)