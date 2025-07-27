#!/usr/bin/env python
"""
Get detailed trade ticket and P&L information
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta

def main():
    print('=== LIVE TRADE DETAILS ===')

    if not mt5.initialize():
        print('MT5 initialization failed')
        return

    try:
        # Get current positions with detailed info
        positions = mt5.positions_get()
        if positions:
            for pos in positions:
                if 'BTC' in pos.symbol:
                    print(f'TRADE TICKET (LIPPU): {pos.ticket}')
                    print(f'Order ID: {pos.identifier}')
                    print(f'Symbol: {pos.symbol}')
                    print(f'Volume: {pos.volume} lots')
                    print(f'Entry Price: {pos.price_open}')
                    print(f'Current Price: {pos.price_current}')
                    print(f'LIVE P&L: ${pos.profit:.2f}')
                    print(f'Swap: ${pos.swap:.2f}')
                    
                    # Some MT5 versions don't have commission attribute for positions
                    commission = getattr(pos, 'commission', 0.0)
                    print(f'Commission: ${commission:.2f}')
                    
                    total_pnl = pos.profit + pos.swap + commission
                    print(f'TOTAL P&L: ${total_pnl:.2f}')
                    
                    # Calculate price movement
                    price_diff = pos.price_current - pos.price_open
                    print(f'Price Movement: {price_diff:+.2f} points')
                    
                    # Calculate percentage gain
                    pct_gain = (price_diff / pos.price_open) * 100
                    print(f'Percentage Gain: {pct_gain:+.4f}%')
                    
                    # Trade duration
                    print(f'Open Time: {datetime.fromtimestamp(pos.time)}')
        else:
            print('No open positions found')

        # Get account info for equity update
        account_info = mt5.account_info()
        print(f'\n=== ACCOUNT UPDATE ===')
        print(f'Current Equity: ${account_info.equity:.2f}')
        print(f'Total Account Profit: ${account_info.profit:.2f}')
        print(f'Balance: ${account_info.balance:.2f}')
        
        # Performance calculation
        initial_balance = 100000.0
        performance = ((account_info.equity - initial_balance) / initial_balance) * 100
        print(f'Account Performance: {performance:+.4f}%')

    finally:
        mt5.shutdown()

if __name__ == "__main__":
    main()