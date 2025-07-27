import MetaTrader5 as mt5
from datetime import datetime

print("=== SIMPLE MT5 DEMO TRADE ===")
print(f"Time: {datetime.now()}")

# Initialize MT5
if not mt5.initialize():
    print("MT5 initialization failed")
    quit()

# Get account info
account = mt5.account_info()
print(f"\nAccount: {account.login}")
print(f"Balance: ${account.balance}")

# Find crypto symbol
symbol = None
symbols = mt5.symbols_get()
for s in symbols:
    if 'BTC' in s.name and s.visible:
        symbol = s.name
        break

if not symbol:
    print("No BTC symbol found")
    mt5.shutdown()
    quit()

print(f"\nUsing symbol: {symbol}")

# Select symbol
mt5.symbol_select(symbol, True)

# Get price
tick = mt5.symbol_info_tick(symbol)
print(f"Ask price: {tick.ask}")

# Simple market order
request = {
    "action": mt5.TRADE_ACTION_DEAL,
    "symbol": symbol,
    "volume": 0.01,
    "type": mt5.ORDER_TYPE_BUY,
    "price": tick.ask,
    "deviation": 50,
    "magic": 123456,
    "comment": "Mikrobot test",
}

# Send order
print("\nSending order...")
result = mt5.order_send(request)

if result.retcode != mt5.TRADE_RETCODE_DONE:
    print(f"Order failed: {result.comment}")
    print(f"Error code: {result.retcode}")
    
    # Try without price for market order
    print("\nTrying market order without price...")
    del request["price"]
    result = mt5.order_send(request)
    
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"Still failed: {result.comment}")
    else:
        print("✅ TRADE SUCCESSFUL!")
        print(f"Order: {result.order}")
else:
    print("✅ TRADE SUCCESSFUL!")
    print(f"Order: {result.order}")
    print(f"Price: {result.price}")

# Check positions
positions = mt5.positions_get()
if positions:
    print(f"\nOpen positions: {len(positions)}")
    for p in positions:
        print(f"  {p.symbol}: {p.volume} @ {p.price_open}")

mt5.shutdown()
print("\n✅ Done!")