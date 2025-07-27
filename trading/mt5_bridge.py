# MT5 Bridge for Linux Railway.app deployment
# Handles MT5 integration without direct MetaTrader5 library

import os
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class MT5Bridge:
    """
    MT5 integration bridge for Linux deployment.
    Handles trading signals without direct MT5 library dependency.
    """
    
    def __init__(self):
        self.is_demo = os.environ.get('DEMO_MODE', 'True').lower() == 'true'
        self.mt5_enabled = os.environ.get('MT5_ENABLED', 'False').lower() == 'true'
        self.bridge_url = os.environ.get('MT5_BRIDGE_URL', None)
        
    def connect(self) -> bool:
        """
        Connect to MT5 through bridge or return mock connection.
        """
        if not self.mt5_enabled:
            logger.info("MT5 disabled - using mock connection")
            return True
            
        if self.bridge_url:
            # TODO: Implement HTTP bridge to Windows MT5 server
            logger.info(f"Connecting to MT5 bridge at {self.bridge_url}")
            return True
        else:
            logger.info("MT5 bridge URL not configured - using mock mode")
            return True
    
    def account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        """
        if self.is_demo:
            return {
                'login': 107033449,
                'server': 'Ava-Demo',
                'balance': 100000.0,
                'equity': 100022.83,
                'margin': 0.0,
                'free_margin': 100022.83,
                'profit': 22.83,
                'currency': 'USD',
                'company': 'Railway Demo',
                'name': 'MikroBot Demo Account'
            }
        else:
            # Return basic structure for live accounts
            return {
                'login': 0,
                'server': 'Not Connected',
                'balance': 0.0,
                'equity': 0.0,
                'margin': 0.0,
                'free_margin': 0.0,
                'profit': 0.0,
                'currency': 'USD',
                'company': 'Railway Production',
                'name': 'MikroBot Production Account'
            }
    
    def symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get symbol information.
        """
        # Mock symbol info for major pairs
        symbol_data = {
            'EURUSD': {'point': 0.00001, 'digits': 5, 'spread': 1.2},
            'GBPUSD': {'point': 0.00001, 'digits': 5, 'spread': 1.5},
            'USDJPY': {'point': 0.001, 'digits': 3, 'spread': 1.0},
            'BTCUSD': {'point': 0.01, 'digits': 2, 'spread': 10.0},
        }
        
        return symbol_data.get(symbol, {
            'point': 0.00001,
            'digits': 5,
            'spread': 2.0
        })
    
    def order_send(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send trading order through bridge or return mock result.
        """
        if not self.mt5_enabled or self.is_demo:
            # Return mock successful order for demo
            order_id = int(datetime.now().timestamp())
            
            return {
                'retcode': 10009,  # TRADE_RETCODE_DONE
                'deal': order_id,
                'order': order_id,
                'volume': request.get('volume', 0.01),
                'price': request.get('price', 1.0),
                'bid': request.get('price', 1.0) - 0.0001,
                'ask': request.get('price', 1.0) + 0.0001,
                'comment': f"Railway Demo Order",
                'request_id': order_id,
                'retcode_external': 0
            }
        else:
            # TODO: Implement HTTP request to MT5 bridge server
            logger.warning("Live trading not implemented yet - using demo mode")
            return self.order_send(request)
    
    def positions_get(self, symbol: str = None) -> list:
        """
        Get open positions.
        """
        if self.is_demo:
            # Return mock positions for demo
            return [
                {
                    'ticket': 39531371,
                    'symbol': 'BTCUSD',
                    'type': 0,  # BUY
                    'volume': 0.01,
                    'price_open': 117910.72,
                    'price_current': 117932.29,
                    'profit': 21.57,
                    'swap': 0.0,
                    'commission': 0.0,
                    'comment': 'Session #14 Demo Trade',
                    'time': int(datetime.now().timestamp())
                }
            ]
        else:
            return []
    
    def history_deals_get(self, date_from: datetime, date_to: datetime) -> list:
        """
        Get trading history.
        """
        if self.is_demo:
            return [
                {
                    'ticket': 39531371,
                    'symbol': 'BTCUSD',
                    'type': 0,
                    'entry': 0,
                    'volume': 0.01,
                    'price': 117910.72,
                    'profit': 21.57,
                    'time': int(datetime.now().timestamp()),
                    'comment': 'Session #14 Success'
                }
            ]
        else:
            return []
    
    def shutdown(self):
        """
        Close MT5 connection.
        """
        logger.info("MT5Bridge connection closed")

# Global instance
mt5_bridge = MT5Bridge()