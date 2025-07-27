"""
Live MT5 Account Management API
Dynamic account addition/removal and real-time monitoring
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import logging
from datetime import datetime
from decimal import Decimal

from core.live_mt5_service import (
    live_mt5_service, 
    add_mt5_account, 
    remove_mt5_account, 
    get_live_service_status
)
from trading.mt5_executor import MT5Executor, MT5ConnectionConfig

logger = logging.getLogger(__name__)


class LiveAccountManagementView(APIView):
    """
    Dynamic MT5 account management
    Add/remove accounts for live monitoring
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get list of monitored accounts"""
        try:
            status_data = get_live_service_status()
            return Response({
                'success': True,
                'service_status': status_data,
                'message': f"Monitoring {status_data['accounts_count']} accounts"
            })
        except Exception as e:
            logger.error(f"Error getting account status: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def post(self, request):
        """Add new MT5 account for monitoring"""
        try:
            data = request.data
            login = data.get('login')
            password = data.get('password')
            server = data.get('server')
            
            if not all([login, password, server]):
                return Response({
                    'success': False,
                    'error': 'Missing required fields: login, password, server'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Validate login is integer
            try:
                login = int(login)
            except ValueError:
                return Response({
                    'success': False,
                    'error': 'Login must be a valid integer'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Add account to monitoring
            success = add_mt5_account(login, password, server)
            
            if success:
                return Response({
                    'success': True,
                    'message': f'Account {login} added to live monitoring',
                    'account': {
                        'login': login,
                        'server': server,
                        'added_at': datetime.now().isoformat()
                    }
                })
            else:
                return Response({
                    'success': False,
                    'error': f'Failed to connect to account {login}'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error adding MT5 account: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def delete(self, request):
        """Remove MT5 account from monitoring"""
        try:
            login = request.query_params.get('login')
            
            if not login:
                return Response({
                    'success': False,
                    'error': 'Login parameter is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                login = int(login)
            except ValueError:
                return Response({
                    'success': False,
                    'error': 'Login must be a valid integer'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            success = remove_mt5_account(login)
            
            if success:
                return Response({
                    'success': True,
                    'message': f'Account {login} removed from monitoring'
                })
            else:
                return Response({
                    'success': False,
                    'error': f'Account {login} not found in monitoring list'
                }, status=status.HTTP_404_NOT_FOUND)
                
        except Exception as e:
            logger.error(f"Error removing MT5 account: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class LiveAccountDataView(APIView):
    """
    Get real-time account data for specific account
    """
    permission_classes = [AllowAny]
    
    def get(self, request, login=None):
        """Get live account data"""
        try:
            if login:
                # Get data for specific account
                data = self._get_account_data(int(login))
                return Response({
                    'success': True,
                    'account': login,
                    'data': data,
                    'timestamp': datetime.now().isoformat()
                })
            else:
                # Get data for all monitored accounts
                service_status = get_live_service_status()
                accounts_data = {}
                
                for account_login in service_status['accounts']:
                    accounts_data[str(account_login)] = self._get_account_data(account_login)
                
                return Response({
                    'success': True,
                    'accounts': accounts_data,
                    'timestamp': datetime.now().isoformat()
                })
                
        except Exception as e:
            logger.error(f"Error getting account data: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_account_data(self, login):
        """Get real-time data for specific account"""
        try:
            # Create executor for this account (assumes credentials are in service)
            executor = MT5Executor()
            
            if executor.connect():
                account_info = executor.get_account_info()
                executor.disconnect()
                
                if account_info:
                    return {
                        'connected': True,
                        'balance': account_info['balance'],
                        'equity': account_info['equity'],
                        'margin': account_info['margin'],
                        'free_margin': account_info['free_margin'],
                        'margin_level': account_info['margin_level'],
                        'profit': account_info['profit'],
                        'currency': account_info['currency'],
                        'server': account_info['server'],
                        'last_update': datetime.now().isoformat()
                    }
            
            return {
                'connected': False,
                'error': 'Could not connect to account'
            }
            
        except Exception as e:
            return {
                'connected': False,
                'error': str(e)
            }


class LiveTradesView(APIView):
    """
    Get real-time trades for specific account
    """
    permission_classes = [AllowAny]
    
    def get(self, request, login=None):
        """Get live trades data"""
        try:
            if login:
                trades = self._get_account_trades(int(login))
                return Response({
                    'success': True,
                    'account': login,
                    'trades': trades,
                    'count': len(trades),
                    'timestamp': datetime.now().isoformat()
                })
            else:
                # Get trades for all accounts
                service_status = get_live_service_status()
                all_trades = {}
                
                for account_login in service_status['accounts']:
                    all_trades[str(account_login)] = self._get_account_trades(account_login)
                
                return Response({
                    'success': True,
                    'accounts_trades': all_trades,
                    'timestamp': datetime.now().isoformat()
                })
                
        except Exception as e:
            logger.error(f"Error getting trades data: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_account_trades(self, login):
        """Get live trades for specific account"""
        try:
            import MetaTrader5 as mt5
            
            if mt5.initialize():
                positions = mt5.positions_get()
                
                if not positions:
                    return []
                
                trades = []
                for pos in positions:
                    # Get current price
                    tick = mt5.symbol_info_tick(pos.symbol)
                    current_price = tick.bid if pos.type == 0 else tick.ask
                    
                    # Calculate pips
                    if pos.type == 0:  # BUY
                        pips = (current_price - pos.price_open) * 10000
                    else:  # SELL
                        pips = (pos.price_open - current_price) * 10000
                    
                    trades.append({
                        'ticket': pos.ticket,
                        'symbol': pos.symbol,
                        'type': 'BUY' if pos.type == 0 else 'SELL',
                        'volume': pos.volume,
                        'open_price': pos.price_open,
                        'current_price': current_price,
                        'stop_loss': pos.sl,
                        'take_profit': pos.tp,
                        'profit': pos.profit,
                        'profit_pips': round(pips, 1),
                        'swap': pos.swap,
                        'commission': pos.commission,
                        'open_time': datetime.fromtimestamp(pos.time).isoformat(),
                        'comment': pos.comment,
                        'magic': pos.magic
                    })
                
                return trades
            
            return []
            
        except Exception as e:
            logger.error(f"Error getting account trades: {e}")
            return []
        finally:
            try:
                mt5.shutdown()
            except:
                pass


class TradeActionView(APIView):
    """
    Execute trade actions (close trades, modify SL/TP)
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Execute trade action"""
        try:
            data = request.data
            action = data.get('action')
            ticket = data.get('ticket')
            
            if not action or not ticket:
                return Response({
                    'success': False,
                    'error': 'Missing required fields: action, ticket'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                ticket = int(ticket)
            except ValueError:
                return Response({
                    'success': False,
                    'error': 'Ticket must be a valid integer'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if action == 'close':
                return self._close_trade(ticket)
            elif action == 'modify':
                return self._modify_trade(ticket, data)
            else:
                return Response({
                    'success': False,
                    'error': f'Unknown action: {action}'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error executing trade action: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _close_trade(self, ticket):
        """Close trade by ticket"""
        try:
            from trading.mt5_executor import close_trade_by_ticket
            
            success, message = close_trade_by_ticket(ticket)
            
            if success:
                return Response({
                    'success': True,
                    'message': message,
                    'ticket': ticket,
                    'action': 'closed',
                    'timestamp': datetime.now().isoformat()
                })
            else:
                return Response({
                    'success': False,
                    'error': message
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _modify_trade(self, ticket, data):
        """Modify trade SL/TP"""
        # Implementation for trade modification
        # This would require additional MT5 functions
        return Response({
            'success': False,
            'error': 'Trade modification not implemented yet'
        }, status=status.HTTP_501_NOT_IMPLEMENTED)


class LiveServiceControlView(APIView):
    """
    Control the live MT5 service (start/stop/status)
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get service status"""
        try:
            from core.live_mt5_service import start_live_mt5_service
            
            # Ensure service is started
            start_live_mt5_service()
            
            status_data = get_live_service_status()
            return Response({
                'success': True,
                'service': status_data,
                'message': 'Live MT5 service operational'
            })
            
        except Exception as e:
            logger.error(f"Error getting service status: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def post(self, request):
        """Start/stop live service"""
        try:
            action = request.data.get('action')
            
            if action == 'start':
                from core.live_mt5_service import start_live_mt5_service
                start_live_mt5_service()
                return Response({
                    'success': True,
                    'message': 'Live MT5 service started'
                })
            elif action == 'stop':
                from core.live_mt5_service import stop_live_mt5_service
                stop_live_mt5_service()
                return Response({
                    'success': True,
                    'message': 'Live MT5 service stopped'
                })
            else:
                return Response({
                    'success': False,
                    'error': 'Invalid action. Use "start" or "stop"'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error controlling service: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)