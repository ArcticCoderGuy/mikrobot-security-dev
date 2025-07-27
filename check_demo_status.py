#!/usr/bin/env python
"""
Quick MT5 Demo Status Check
Check current account status and find our BTCUSD demo trade
"""

import MetaTrader5 as mt5
import sys
from datetime import datetime, timedelta

def main():
    print('MT5 Demo Status Check...')
    
    # Initialize MT5
    if not mt5.initialize():
        print('MT5 initialization failed')
        print('Error:', mt5.last_error())
        return False
    
    print('MT5 Connected successfully')
    
    try:
        # Get account info
        account_info = mt5.account_info()
        if account_info is None:
            print('❌ Failed to get account info')
            return False
        
        print(f'\n=== ACCOUNT STATUS ===')
        print(f'Account: {account_info.login}')
        print(f'Balance: ${account_info.balance:,.2f}')
        print(f'Equity: ${account_info.equity:,.2f}')
        print(f'Margin: ${account_info.margin:,.2f}')
        print(f'Free Margin: ${account_info.margin_free:,.2f}')
        print(f'Current P&L: ${account_info.profit:,.2f}')
        
        # Calculate performance from initial $100,000
        initial_balance = 100000.0
        performance = ((account_info.equity - initial_balance) / initial_balance) * 100
        print(f'Performance: {performance:+.2f}%')
        
        # Get current positions
        positions = mt5.positions_get()
        print(f'\n=== OPEN POSITIONS: {len(positions)} ===')
        
        if positions:
            total_profit = 0
            for pos in positions:
                profit_status = 'PROFIT' if pos.profit >= 0 else 'LOSS'
                position_type = 'BUY' if pos.type == 0 else 'SELL'
                print(f'{profit_status} {pos.symbol}: {position_type} {pos.volume} lots')
                print(f'   Entry: {pos.price_open}, Current: {pos.price_current}')
                print(f'   P&L: ${pos.profit:,.2f}')
                total_profit += pos.profit
            print(f'Total Open P&L: ${total_profit:,.2f}')
        else:
            print('   No open positions')
        
        # Get recent deals (last 24 hours)
        today = datetime.now()
        yesterday = today - timedelta(days=1)
        
        deals = mt5.history_deals_get(yesterday, today)
        if deals:
            print(f'\n=== RECENT DEALS (last 24h): {len(deals)} ===')
            btc_deals = []
            for deal in deals:
                if 'BTC' in deal.symbol:
                    btc_deals.append(deal)
                    
            if btc_deals:
                print(f'BTCUSD Deals: {len(btc_deals)}')
                for deal in btc_deals[-3:]:  # Show last 3 BTC deals
                    deal_type = 'BUY' if deal.type == 0 else 'SELL'
                    deal_action = 'ENTRY' if deal.entry == 1 else 'EXIT'
                    print(f'   Order #{deal.order}: {deal.symbol} {deal_type} {deal_action}')
                    print(f'   Volume: {deal.volume}, Price: {deal.price}, P&L: ${deal.profit:,.2f}')
            else:
                print('   No BTCUSD deals found')
        
        # Check for our specific Session #14 trade
        print(f'\n=== SEARCHING SESSION #14 TRADE ===')
        print('Looking for BTCUSD Order #39531371...')
        
        # Get order history
        order_history = mt5.history_orders_get(yesterday, today)
        if order_history:
            session14_found = False
            for order in order_history:
                if order.ticket == 39531371 or ('BTC' in order.symbol and abs(order.price_open - 117910.72) < 1.0):
                    session14_found = True
                    print(f'FOUND SESSION #14 TRADE:')
                    print(f'   Order #{order.ticket}: {order.symbol}')
                    order_type = 'BUY' if order.type == 0 else 'SELL'
                    print(f'   Type: {order_type}')
                    print(f'   Volume: {order.volume_initial} lots')
                    print(f'   Entry Price: {order.price_open}')
                    print(f'   Status: {order.state}')
                    break
            
            if not session14_found:
                print('Session #14 trade not found in recent history')
                # Show any BTC orders
                btc_orders = [order for order in order_history if 'BTC' in order.symbol]
                if btc_orders:
                    print(f'Found {len(btc_orders)} other BTC orders:')
                    for order in btc_orders[-2:]:
                        print(f'   Order #{order.ticket}: {order.symbol} @ {order.price_open}')
        
        # Current market price for BTCUSD
        btc_tick = mt5.symbol_info_tick("BTCUSD")
        if btc_tick:
            print(f'\n=== CURRENT MARKET ===')
            print(f'BTCUSD: Bid {btc_tick.bid}, Ask {btc_tick.ask}')
            
            # If we had a trade at 117910.72, calculate theoretical P&L
            entry_price = 117910.72
            current_price = btc_tick.bid
            price_diff = current_price - entry_price
            print(f'From Session #14 entry ({entry_price}):')
            print(f'   Price movement: {price_diff:+.2f} points')
            print(f'   Theoretical P&L (0.01 lot): ${(price_diff * 0.01):+.2f}')
        
        return True
        
    except Exception as e:
        print(f'Error: {e}')
        return False
        
    finally:
        mt5.shutdown()
        print('\nMT5 connection closed')

if __name__ == "__main__":
    main()