"""
Live MT5 Data Service - Real-time polling and WebSocket broadcasting
Handles multiple MT5 accounts with automatic data synchronization
"""

import threading
import time
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from decimal import Decimal
import MetaTrader5 as mt5

from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from trading.mt5_executor import MT5Executor, MT5ConnectionConfig
from .websocket_signals import WebSocketBroadcaster

logger = logging.getLogger(__name__)


@dataclass
class MT5AccountData:
    """Real-time MT5 account data"""
    login: int
    server: str
    balance: float
    equity: float
    margin: float
    free_margin: float
    margin_level: float
    profit: float
    currency: str
    company: str
    last_update: datetime
    connection_status: str
    

@dataclass
class MT5TradeData:
    """Real-time MT5 trade data"""
    ticket: int
    symbol: str
    type: str
    volume: float
    open_price: float
    current_price: float
    stop_loss: float
    take_profit: float
    profit: float
    profit_pips: float
    swap: float
    commission: float
    open_time: datetime
    comment: str
    magic: int


class LiveMT5Service:
    """
    Real-time MT5 data service for multiple accounts
    Polls MT5 data every few seconds and broadcasts via WebSocket
    """
    
    def __init__(self, poll_interval: int = 2):
        self.poll_interval = poll_interval
        self.accounts: Dict[int, MT5ConnectionConfig] = {}
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.broadcaster = WebSocketBroadcaster()
        self.channel_layer = get_channel_layer()
        
        # Initialize default account from settings
        self._load_default_account()
        
    def _load_default_account(self):
        """Load default MT5 account from settings"""
        try:
            mt5_config = getattr(settings, 'MT5_CONFIG', {})
            if all([mt5_config.get('login'), mt5_config.get('password'), mt5_config.get('server')]):
                self.add_account(
                    login=mt5_config['login'],
                    password=mt5_config['password'],
                    server=mt5_config['server']
                )
                logger.info(f"Loaded default MT5 account: {mt5_config['login']}")
        except Exception as e:
            logger.warning(f"Could not load default MT5 account: {e}")
    
    def add_account(self, login: int, password: str, server: str) -> bool:
        """Add a new MT5 account for monitoring"""
        try:
            config = MT5ConnectionConfig(
                login=login,
                password=password,
                server=server
            )
            
            # Test connection
            executor = MT5Executor(config)
            if executor.connect():
                self.accounts[login] = config
                logger.info(f"Added MT5 account {login} to monitoring")
                executor.disconnect()
                return True
            else:
                logger.error(f"Failed to connect to MT5 account {login}")
                return False
                
        except Exception as e:
            logger.error(f"Error adding MT5 account {login}: {e}")
            return False
    
    def remove_account(self, login: int) -> bool:
        """Remove an MT5 account from monitoring"""
        if login in self.accounts:
            del self.accounts[login]
            logger.info(f"Removed MT5 account {login} from monitoring")
            return True
        return False
    
    def start(self):
        """Start the live data polling service"""
        if self.running:
            logger.warning("Live MT5 service is already running")
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._polling_loop, daemon=True)
        self.thread.start()
        logger.info("Live MT5 service started")
    
    def stop(self):
        """Stop the live data polling service"""
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5)
        logger.info("Live MT5 service stopped")
    
    def _polling_loop(self):
        """Main polling loop - runs in background thread"""
        while self.running:
            try:
                # Poll data for all accounts
                for login in list(self.accounts.keys()):
                    try:
                        self._poll_account_data(login)
                    except Exception as e:
                        logger.error(f"Error polling account {login}: {e}")
                
                # Wait before next poll
                time.sleep(self.poll_interval)
                
            except Exception as e:
                logger.error(f"Error in polling loop: {e}")
                time.sleep(self.poll_interval)
    
    def _poll_account_data(self, login: int):
        """Poll data for a specific MT5 account"""
        config = self.accounts.get(login)
        if not config:
            return
            
        executor = MT5Executor(config)
        
        try:
            if not executor.connect():
                logger.warning(f"Could not connect to account {login}")
                self._broadcast_connection_error(login)
                return
            
            # Get account info
            account_info = executor.get_account_info()
            if account_info:
                account_data = MT5AccountData(
                    login=account_info['login'],
                    server=account_info['server'],
                    balance=account_info['balance'],
                    equity=account_info['equity'],
                    margin=account_info['margin'],
                    free_margin=account_info['free_margin'],
                    margin_level=account_info['margin_level'],
                    profit=account_info['profit'],
                    currency=account_info['currency'],
                    company=account_info['company'],
                    last_update=datetime.now(),
                    connection_status='connected'
                )
                
                # Broadcast account data
                self._broadcast_account_data(account_data)
            
            # Get open positions
            positions = self._get_open_positions(executor)
            if positions:
                self._broadcast_trades_data(login, positions)
            
            # Get closed trades (last hour)
            closed_trades = self._get_recent_closed_trades(executor)
            if closed_trades:
                self._broadcast_closed_trades(login, closed_trades)
                
        except Exception as e:
            logger.error(f"Error polling account {login}: {e}")
            self._broadcast_connection_error(login)
        finally:
            executor.disconnect()
    
    def _get_open_positions(self, executor: MT5Executor) -> List[MT5TradeData]:
        """Get current open positions"""
        try:
            if not mt5.initialize():
                return []
            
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
                
                trade_data = MT5TradeData(
                    ticket=pos.ticket,
                    symbol=pos.symbol,
                    type='BUY' if pos.type == 0 else 'SELL',
                    volume=pos.volume,
                    open_price=pos.price_open,
                    current_price=current_price,
                    stop_loss=pos.sl,
                    take_profit=pos.tp,
                    profit=pos.profit,
                    profit_pips=round(pips, 1),
                    swap=pos.swap,
                    commission=pos.commission,
                    open_time=datetime.fromtimestamp(pos.time),
                    comment=pos.comment,
                    magic=pos.magic
                )
                trades.append(trade_data)
            
            return trades
            
        except Exception as e:
            logger.error(f"Error getting open positions: {e}")
            return []
        finally:
            mt5.shutdown()
    
    def _get_recent_closed_trades(self, executor: MT5Executor, hours: int = 1) -> List[Dict]:
        """Get recently closed trades"""
        try:
            if not mt5.initialize():
                return []
            
            # Get deals from last hour
            date_from = datetime.now() - timedelta(hours=hours)
            date_to = datetime.now()
            
            deals = mt5.history_deals_get(date_from, date_to)
            if not deals:
                return []
            
            # Group deals by position
            position_deals = {}
            for deal in deals:
                if deal.position_id not in position_deals:
                    position_deals[deal.position_id] = []
                position_deals[deal.position_id].append(deal)
            
            closed_trades = []
            for position_id, deal_list in position_deals.items():
                if len(deal_list) >= 2:  # Open + Close
                    open_deal = min(deal_list, key=lambda x: x.time)
                    close_deal = max(deal_list, key=lambda x: x.time)
                    
                    closed_trades.append({
                        'position_id': position_id,
                        'symbol': open_deal.symbol,
                        'type': 'BUY' if open_deal.type == 0 else 'SELL',
                        'volume': open_deal.volume,
                        'open_price': open_deal.price,
                        'close_price': close_deal.price,
                        'profit': close_deal.profit,
                        'open_time': datetime.fromtimestamp(open_deal.time),
                        'close_time': datetime.fromtimestamp(close_deal.time),
                        'comment': close_deal.comment
                    })
            
            return closed_trades
            
        except Exception as e:
            logger.error(f"Error getting closed trades: {e}")
            return []
        finally:
            mt5.shutdown()
    
    def _broadcast_account_data(self, account_data: MT5AccountData):
        """Broadcast account data via WebSocket"""
        try:
            data = {
                'type': 'account_update',
                'data': asdict(account_data),
                'timestamp': datetime.now().isoformat()
            }
            
            # Convert datetime to string for JSON serialization
            data['data']['last_update'] = account_data.last_update.isoformat()
            
            # Broadcast to all dashboard connections
            if self.channel_layer:
                async_to_sync(self.channel_layer.group_send)(
                    'dashboard_updates',
                    {
                        'type': 'send_update',
                        'data': data
                    }
                )
            
            logger.debug(f"Broadcasted account data for {account_data.login}")
            
        except Exception as e:
            logger.error(f"Error broadcasting account data: {e}")
    
    def _broadcast_trades_data(self, login: int, trades: List[MT5TradeData]):
        """Broadcast trades data via WebSocket"""
        try:
            trades_data = []
            for trade in trades:
                trade_dict = asdict(trade)
                trade_dict['open_time'] = trade.open_time.isoformat()
                trades_data.append(trade_dict)
            
            data = {
                'type': 'trades_update',
                'account': login,
                'data': trades_data,
                'timestamp': datetime.now().isoformat()
            }
            
            # Broadcast to trading connections
            if self.channel_layer:
                async_to_sync(self.channel_layer.group_send)(
                    'trading_updates',
                    {
                        'type': 'send_update',
                        'data': data
                    }
                )
            
            logger.debug(f"Broadcasted {len(trades)} trades for account {login}")
            
        except Exception as e:
            logger.error(f"Error broadcasting trades data: {e}")
    
    def _broadcast_closed_trades(self, login: int, closed_trades: List[Dict]):
        """Broadcast closed trades data"""
        try:
            for trade in closed_trades:
                # Convert datetime to string
                trade['open_time'] = trade['open_time'].isoformat()
                trade['close_time'] = trade['close_time'].isoformat()
            
            data = {
                'type': 'closed_trades_update',
                'account': login,
                'data': closed_trades,
                'timestamp': datetime.now().isoformat()
            }
            
            # Broadcast to trading connections
            if self.channel_layer:
                async_to_sync(self.channel_layer.group_send)(
                    'trading_updates',
                    {
                        'type': 'send_update',
                        'data': data
                    }
                )
            
            logger.debug(f"Broadcasted {len(closed_trades)} closed trades for account {login}")
            
        except Exception as e:
            logger.error(f"Error broadcasting closed trades: {e}")
    
    def _broadcast_connection_error(self, login: int):
        """Broadcast connection error"""
        try:
            data = {
                'type': 'connection_error',
                'account': login,
                'message': f"Lost connection to MT5 account {login}",
                'timestamp': datetime.now().isoformat()
            }
            
            if self.channel_layer:
                async_to_sync(self.channel_layer.group_send)(
                    'notifications_updates',
                    {
                        'type': 'send_update',
                        'data': data
                    }
                )
            
        except Exception as e:
            logger.error(f"Error broadcasting connection error: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get service status"""
        return {
            'running': self.running,
            'accounts_count': len(self.accounts),
            'accounts': list(self.accounts.keys()),
            'poll_interval': self.poll_interval,
            'thread_alive': self.thread.is_alive() if self.thread else False
        }


# Global service instance
live_mt5_service = LiveMT5Service()


def start_live_mt5_service():
    """Start the global live MT5 service"""
    live_mt5_service.start()


def stop_live_mt5_service():
    """Stop the global live MT5 service"""
    live_mt5_service.stop()


def add_mt5_account(login: int, password: str, server: str) -> bool:
    """Add MT5 account to live monitoring"""
    return live_mt5_service.add_account(login, password, server)


def remove_mt5_account(login: int) -> bool:
    """Remove MT5 account from live monitoring"""
    return live_mt5_service.remove_account(login)


def get_live_service_status() -> Dict[str, Any]:
    """Get live service status"""
    return live_mt5_service.get_status()