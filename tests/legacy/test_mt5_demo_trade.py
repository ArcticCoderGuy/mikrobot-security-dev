import MetaTrader5 as mt5
import time
from datetime import datetime

print("=== MT5 DEMO TRADE TEST ===")
print(f"Time: {datetime.now()}")

# 1. Initialize MT5
print("\n1. Connecting to MT5...")
if not mt5.initialize():
    print("❌ MT5 initialization failed")
    quit()

print("✅ MT5 connected")

# 2. Check account
account_info = mt5.account_info()
if account_info is None:
    print("❌ Failed to get account info")
    mt5.shutdown()
    quit()

print(f"✅ Account: {account_info.login}")
print(f"✅ Balance: ${account_info.balance:.2f}")
print(f"✅ Server: {account_info.server}")

# 3. Check BTCUSD
print("\n2. Checking BTCUSD...")
symbol = "BTCUSD"
symbol_info = mt5.symbol_info(symbol)

if symbol_info is None:
    print(f"❌ {symbol} not found, searching for crypto symbols...")
    # Search for available crypto symbols
    symbols = mt5.symbols_get()
    crypto_symbols = [s.name for s in symbols if 'BTC' in s.name or 'Bitcoin' in s.name]
    print(f"Available crypto symbols: {crypto_symbols[:5]}")
    
    if crypto_symbols:
        symbol = crypto_symbols[0]
        symbol_info = mt5.symbol_info(symbol)
        print(f"Using {symbol} instead")
    else:
        print("❌ No crypto symbols found")
        mt5.shutdown()
        quit()

if not symbol_info.visible:
    print(f"Symbol {symbol} is not visible, trying to add...")
    if not mt5.symbol_select(symbol, True):
        print(f"❌ Failed to select {symbol}")
        mt5.shutdown()
        quit()

# 4. Get current price
tick = mt5.symbol_info_tick(symbol)
if tick is None:
    print(f"❌ Failed to get tick for {symbol}")
    mt5.shutdown()
    quit()

print(f"✅ {symbol} Ask: {tick.ask}, Bid: {tick.bid}")

# 5. Prepare trade request
print("\n3. Preparing demo trade...")
lot_size = 0.01  # Minimum lot size

# Get correct filling mode for this symbol
filling_mode = symbol_info.filling_mode
if filling_mode & mt5.SYMBOL_FILLING_FOK:
    filling_type = mt5.ORDER_FILLING_FOK
elif filling_mode & mt5.SYMBOL_FILLING_IOC:
    filling_type = mt5.ORDER_FILLING_IOC
else:
    filling_type = mt5.ORDER_FILLING_RETURN

trade_request = {
    "action": mt5.TRADE_ACTION_DEAL,
    "symbol": symbol,
    "volume": lot_size,
    "type": mt5.ORDER_TYPE_BUY,
    "price": tick.ask,
    "sl": tick.ask - 100,  # 100 pips SL
    "tp": tick.ask + 200,  # 200 pips TP
    "deviation": 20,
    "magic": 234000,
    "comment": "MikroBot Demo Trade",
    "type_time": mt5.ORDER_TIME_GTC,
    "type_filling": filling_type,  # Auto-detected filling type
}

print(f"Trade parameters:")
print(f"  Symbol: {symbol}")
print(f"  Volume: {lot_size}")
print(f"  Price: {tick.ask}")
print(f"  SL: {trade_request['sl']}")
print(f"  TP: {trade_request['tp']}")

# 6. Send trade
print("\n4. Sending trade order...")
result = mt5.order_send(trade_request)

if result.retcode != mt5.TRADE_RETCODE_DONE:
    print(f"❌ Trade failed: {result.comment}")
    print(f"Error code: {result.retcode}")
else:
    print("✅ TRADE EXECUTED SUCCESSFULLY!")
    print(f"  Order ID: {result.order}")
    print(f"  Volume: {result.volume}")
    print(f"  Price: {result.price}")
    print(f"  Deal ID: {result.deal}")

# 7. Check positions
print("\n5. Current positions:")
positions = mt5.positions_get()
if positions:
    for pos in positions:
        print(f"  {pos.symbol}: {pos.volume} lots @ {pos.price_open}")
else:
    print("  No open positions")

# 8. Cleanup
mt5.shutdown()
print("\n✅ Test completed! Check MT5 for the trade.")