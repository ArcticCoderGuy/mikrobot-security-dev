"""
MT5 Demo Connection API
Live demo trading integration for MikroBot factory system
Created: 2025-01-25 - Session #8 MT5 Demo Integration
"""

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from trading.mt5_executor import MT5Executor, MT5ConnectionConfig
from decimal import Decimal
import json
import logging

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([AllowAny])
def mt5_demo_status(request):
    """
    Get MT5 demo account status and connection info
    """
    try:
        # Create MT5 executor with demo config
        config = MT5ConnectionConfig(
            login=107033449,  # Ava-Demo 1-MT5
            password='demo_password',
            server='Ava-Demo 1-MT5'
        )
        
        executor = MT5Executor(config)
        
        # Test connection
        connection_success = executor.connect()
        
        if connection_success:
            # Get account info
            account_info = executor.get_account_info()
            
            if account_info:
                return JsonResponse({
                    'success': True,
                    'connected': True,
                    'data': {
                        'login': account_info['login'],
                        'server': account_info['server'],
                        'currency': account_info['currency'],
                        'company': account_info['company'],
                        'balance': float(account_info['balance']),
                        'equity': float(account_info['equity']),
                        'margin': float(account_info['margin']),
                        'free_margin': float(account_info['free_margin']),
                        'margin_level': float(account_info['margin_level']),
                        'profit': float(account_info['profit'])
                    },
                    'message': 'MT5 demo connection successful'
                })
            else:
                return JsonResponse({
                    'success': False,
                    'connected': False,
                    'message': 'Connected but failed to get account info'
                })
        else:
            return JsonResponse({
                'success': False,
                'connected': False,
                'message': 'Failed to connect to MT5 demo account'
            })
            
    except Exception as e:
        logger.error(f"MT5 demo status error: {e}")
        return JsonResponse({
            'success': False,
            'connected': False,
            'error': str(e),
            'message': 'MT5 demo connection test failed'
        })
    finally:
        try:
            executor.disconnect()
        except:
            pass


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def test_demo_trade(request):
    """
    Test demo trade execution with minimal risk
    """
    try:
        data = json.loads(request.body)
        
        # Default test parameters
        symbol = data.get('symbol', 'EURUSD')
        direction = data.get('direction', 'BUY')
        volume = Decimal(str(data.get('volume', 0.01)))  # Minimal volume
        
        # Get current price for SL/TP calculation
        config = MT5ConnectionConfig(
            login=107033449,
            password='demo_password', 
            server='Ava-Demo 1-MT5'
        )
        
        with MT5Executor(config) as executor:
            # Get symbol info for price calculation
            import MetaTrader5 as mt5
            tick = mt5.symbol_info_tick(symbol)
            
            if not tick:
                return JsonResponse({
                    'success': False,
                    'message': f'Failed to get price for {symbol}'
                })
            
            # Calculate SL/TP (minimal risk - 10 pips)
            current_price = tick.ask if direction == 'BUY' else tick.bid
            pip_value = 0.0001 if 'JPY' not in symbol else 0.01
            
            if direction == 'BUY':
                stop_loss = current_price - (10 * pip_value)
                take_profit = current_price + (20 * pip_value)
            else:
                stop_loss = current_price + (10 * pip_value)  
                take_profit = current_price - (20 * pip_value)
            
            # Create test signal
            from signals.models import MQL5Signal
            from django.utils import timezone
            
            test_signal = MQL5Signal.objects.create(
                ea_name='MikroBot_Demo_Test',
                ea_version='1.04',
                signal_type='DEMO_TEST',
                symbol=symbol,
                direction=direction,
                trigger_price=Decimal(str(current_price)),
                stop_loss=Decimal(str(stop_loss)),
                take_profit=Decimal(str(take_profit)),
                timeframe='M1',
                account=107033449,
                status='approved',
                timestamp=timezone.now()
            )
            
            # Execute trade
            result = executor.execute_trade_from_signal(test_signal, volume)
            
            if result.success:
                # Update signal status
                test_signal.status = 'executed'
                test_signal.save()
                
                return JsonResponse({
                    'success': True,
                    'trade_executed': True,
                    'data': {
                        'ticket': result.ticket,
                        'symbol': symbol,
                        'direction': direction,
                        'volume': float(volume),
                        'entry_price': float(result.actual_entry_price),
                        'stop_loss': float(stop_loss),
                        'take_profit': float(take_profit),
                        'execution_time': result.execution_time.isoformat()
                    },
                    'message': f'Demo trade executed successfully. Ticket: {result.ticket}'
                })
            else:
                return JsonResponse({
                    'success': False,
                    'trade_executed': False,
                    'error': result.error_message,
                    'message': 'Demo trade execution failed'
                })
                
    except Exception as e:
        logger.error(f"Demo trade test error: {e}")
        return JsonResponse({
            'success': False,
            'trade_executed': False,
            'error': str(e),
            'message': 'Demo trade test failed'
        })


@api_view(['GET'])
@permission_classes([AllowAny])
def demo_account_positions(request):
    """
    Get current demo account positions
    """
    try:
        config = MT5ConnectionConfig(
            login=107033449,
            password='demo_password',
            server='Ava-Demo 1-MT5'
        )
        
        with MT5Executor(config) as executor:
            import MetaTrader5 as mt5
            
            # Get all positions
            positions = mt5.positions_get()
            
            if positions is None:
                return JsonResponse({
                    'success': True,
                    'positions': [],
                    'message': 'No open positions'
                })
            
            positions_data = []
            for pos in positions:
                positions_data.append({
                    'ticket': pos.ticket,
                    'symbol': pos.symbol,
                    'type': 'BUY' if pos.type == mt5.POSITION_TYPE_BUY else 'SELL',
                    'volume': pos.volume,
                    'open_price': pos.price_open,
                    'current_price': pos.price_current,
                    'sl': pos.sl,
                    'tp': pos.tp,
                    'profit': pos.profit,
                    'swap': pos.swap,
                    'commission': pos.commission,
                    'open_time': pos.time
                })
            
            return JsonResponse({
                'success': True,
                'positions': positions_data,
                'count': len(positions_data),
                'message': f'Retrieved {len(positions_data)} positions'
            })
            
    except Exception as e:
        logger.error(f"Get positions error: {e}")
        return JsonResponse({
            'success': False,
            'positions': [],
            'error': str(e),
            'message': 'Failed to get positions'
        })


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def close_demo_position(request):
    """
    Close a specific demo position
    """
    try:
        data = json.loads(request.body)
        ticket = data.get('ticket')
        
        if not ticket:
            return JsonResponse({
                'success': False,
                'message': 'Ticket number required'
            })
        
        config = MT5ConnectionConfig(
            login=107033449,
            password='demo_password',
            server='Ava-Demo 1-MT5'
        )
        
        with MT5Executor(config) as executor:
            result = executor.close_trade(int(ticket))
            
            if result.success:
                return JsonResponse({
                    'success': True,
                    'closed': True,
                    'data': {
                        'ticket': ticket,
                        'close_price': float(result.actual_entry_price),
                        'close_time': result.execution_time.isoformat()
                    },
                    'message': f'Position {ticket} closed successfully'
                })
            else:
                return JsonResponse({
                    'success': False,
                    'closed': False,
                    'error': result.error_message,
                    'message': f'Failed to close position {ticket}'
                })
                
    except Exception as e:
        logger.error(f"Close position error: {e}")
        return JsonResponse({
            'success': False,
            'closed': False,
            'error': str(e),
            'message': 'Failed to close position'
        })


@api_view(['GET'])
@permission_classes([AllowAny])
def demo_trading_dashboard(request):
    """
    Comprehensive demo trading dashboard data
    """
    try:
        config = MT5ConnectionConfig(
            login=107033449,
            password='demo_password',
            server='Ava-Demo 1-MT5'
        )
        
        executor = MT5Executor(config)
        connected = executor.connect()
        
        dashboard_data = {
            'connection': {
                'status': 'connected' if connected else 'disconnected',
                'account': 107033449,
                'server': 'Ava-Demo 1-MT5'
            },
            'account': {},
            'positions': [],
            'recent_signals': [],
            'performance': {}
        }
        
        if connected:
            # Get account info
            account_info = executor.get_account_info()
            if account_info:
                dashboard_data['account'] = {
                    'balance': account_info['balance'],
                    'equity': account_info['equity'],
                    'margin': account_info['margin'],
                    'free_margin': account_info['free_margin'],
                    'margin_level': account_info['margin_level'],
                    'profit': account_info['profit'],
                    'currency': account_info['currency']
                }
            
            # Get positions
            import MetaTrader5 as mt5
            positions = mt5.positions_get()
            if positions:
                for pos in positions:
                    dashboard_data['positions'].append({
                        'ticket': pos.ticket,
                        'symbol': pos.symbol,
                        'type': 'BUY' if pos.type == mt5.POSITION_TYPE_BUY else 'SELL',
                        'volume': pos.volume,
                        'profit': pos.profit
                    })
        
        # Get recent signals
        from signals.models import MQL5Signal
        recent_signals = MQL5Signal.objects.filter(
            account=107033449
        ).order_by('-timestamp')[:5]
        
        for signal in recent_signals:
            dashboard_data['recent_signals'].append({
                'id': str(signal.id),
                'symbol': signal.symbol,
                'direction': signal.direction,
                'status': signal.status,
                'timestamp': signal.timestamp.isoformat()
            })
        
        # Performance metrics
        dashboard_data['performance'] = {
            'total_positions': len(dashboard_data['positions']),
            'total_profit': sum(pos['profit'] for pos in dashboard_data['positions']),
            'recent_signals': len(dashboard_data['recent_signals'])
        }
        
        executor.disconnect()
        
        return JsonResponse({
            'success': True,
            'data': dashboard_data,
            'message': 'Demo trading dashboard loaded successfully'
        })
        
    except Exception as e:
        logger.error(f"Demo dashboard error: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'message': 'Failed to load demo trading dashboard'
        })