#!/usr/bin/env python
"""
System Integration Test Suite
Session #10 - Complete pipeline testing: U-Cells -> MT5 -> MCP -> WebSocket -> UI
"""

import os
import sys
import django
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
django.setup()

def test_ucells():
    """Test U-Cell 1-5 functionality"""
    print("=== U-CELL SYSTEM TEST ===")
    results = {}
    
    # U-Cell 1: Signal Detection
    print("\n--- U-Cell 1: Signal Detection ---")
    try:
        from signals.models import MQL5Signal
        signal_count = MQL5Signal.objects.count()
        print(f"Signals in database: {signal_count}")
        results['ucell1'] = 'PASS'
    except Exception as e:
        print(f"ERROR: {e}")
        results['ucell1'] = 'FAIL'
    
    # U-Cell 2: Signal Reception
    print("\n--- U-Cell 2: Signal Reception ---")
    try:
        from signals.views import process_pure_ea_signal
        print("Signal reception endpoint available")
        results['ucell2'] = 'PASS'
    except Exception as e:
        print(f"ERROR: {e}")
        results['ucell2'] = 'FAIL'
    
    # U-Cell 3: Processing & Analysis
    print("\n--- U-Cell 3: Processing & Analysis ---")
    try:
        from signals import mcp_signal_processor
        print("MCP Signal Processor module available")
        results['ucell3'] = 'PASS'
    except Exception as e:
        print(f"WARNING: {e}")
        results['ucell3'] = 'PARTIAL'
    
    # U-Cell 4: Execution
    print("\n--- U-Cell 4: Execution ---")
    try:
        from trading import mt5_executor
        print("MT5 Executor module available")
        results['ucell4'] = 'PASS'
    except Exception as e:
        print(f"ERROR: {e}")
        results['ucell4'] = 'FAIL'
    
    # U-Cell 5: Monitoring & Control
    print("\n--- U-Cell 5: Monitoring & Control ---")
    try:
        from core.websocket_signals import UCellUpdater
        print("U-Cell WebSocket monitoring available")
        results['ucell5'] = 'PASS'
    except Exception as e:
        print(f"ERROR: {e}")
        results['ucell5'] = 'FAIL'
    
    return results

def test_mt5_connection():
    """Test MT5 demo account connection"""
    print("\n=== MT5 CONNECTION TEST ===")
    
    try:
        import MetaTrader5 as mt5
        print("MetaTrader5 library available")
        
        # Initialize MT5
        if not mt5.initialize():
            print("ERROR: MT5 initialization failed")
            return 'FAIL'
        
        # Get account info
        account_info = mt5.account_info()
        if account_info is None:
            print("ERROR: Could not get account info")
            mt5.shutdown()
            return 'FAIL'
        
        print(f"Account: {account_info.login}")
        print(f"Balance: {account_info.balance}")
        print(f"Currency: {account_info.currency}")
        print(f"Server: {account_info.server}")
        print(f"Leverage: 1:{account_info.leverage}")
        
        # Test symbol info
        symbol = "EURUSD"
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is not None:
            print(f"Symbol {symbol} available - Spread: {symbol_info.spread}")
        else:
            print(f"WARNING: Symbol {symbol} not available")
        
        mt5.shutdown()
        return 'PASS'
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 'FAIL'

def test_mcp_integration():
    """Test MCP integration functionality"""
    print("\n=== MCP INTEGRATION TEST ===")
    
    try:
        # Test MCP signal processing
        from signals.models import MQL5Signal
        from datetime import datetime, timezone
        import uuid
        
        # Create test signal
        test_signal = MQL5Signal.objects.create(
            source_name='TEST_MCP',
            ea_name='TestBot',
            ea_version='1.0',
            signal_type='TEST_SIGNAL',
            symbol='EURUSD',
            direction='BUY',
            entry_price=1.08500,
            stop_loss=1.08000,
            take_profit=1.09000,
            signal_strength='medium',
            signal_timestamp=datetime.now(timezone.utc),
            timeframe_combination='H1/M15'
        )
        
        print(f"Test signal created: {test_signal.id}")
        print(f"Risk/Reward ratio: {test_signal.calculate_risk_reward_ratio()}")
        print(f"Valid signal: {test_signal.is_valid_signal()}")
        
        # Test WebSocket broadcasting
        from core.websocket_signals import TradingUpdater
        TradingUpdater.broadcast_signal_received(
            test_signal.id, 
            test_signal.symbol, 
            test_signal.direction,
            test_signal.signal_strength,
            test_signal.source_name
        )
        print("WebSocket signal broadcast test completed")
        
        # Clean up
        test_signal.delete()
        
        return 'PASS'
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 'FAIL'

def test_websocket_system():
    """Test WebSocket system functionality"""
    print("\n=== WEBSOCKET SYSTEM TEST ===")
    
    try:
        from core.websocket_signals import (
            EnterpriseUpdater, UCellUpdater, 
            TradingUpdater, AccountUpdater
        )
        
        # Test Enterprise updates
        print("Testing Enterprise updates...")
        EnterpriseUpdater.broadcast_weekly_goal_progress(
            'EURUSD', 250.50, 500.00, datetime.now()
        )
        
        # Test U-Cell updates  
        print("Testing U-Cell updates...")
        UCellUpdater.broadcast_performance_metrics(
            1, 'Signal Detection', 3.2, 180.5, 6.8
        )
        
        # Test Trading updates
        print("Testing Trading updates...")
        TradingUpdater.broadcast_signal_received(
            uuid.uuid4(), 'GBPUSD', 'SELL', 'strong', 'TEST_SYSTEM'
        )
        
        # Test Account updates
        print("Testing Account updates...")
        AccountUpdater.broadcast_balance_update(
            99810.26, 99810.26, 0.0, 99810.26, 0.0
        )
        
        print("All WebSocket broadcasts completed successfully")
        return 'PASS'
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 'FAIL'

def test_database_connectivity():
    """Test database operations"""
    print("\n=== DATABASE CONNECTIVITY TEST ===")
    
    try:
        from django.db import connection
        from signals.models import MQL5Signal
        from trading.models import Trade
        
        # Test database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
        print("Database connection: PASS")
        
        # Test model operations
        signal_count = MQL5Signal.objects.count()
        print(f"Total signals in database: {signal_count}")
        
        try:
            trade_count = Trade.objects.count()
            print(f"Total trades in database: {trade_count}")
        except Exception:
            print("Trade model not accessible (expected in test environment)")
        
        return 'PASS'
        
    except Exception as e:
        print(f"ERROR: {e}")
        return 'FAIL'

def main():
    """Run complete system integration test"""
    print("MikroBot System Integration Test Suite")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 50)
    
    results = {}
    
    # Run all tests
    results['ucells'] = test_ucells()
    results['mt5'] = test_mt5_connection()
    results['mcp'] = test_mcp_integration()
    results['websocket'] = test_websocket_system()
    results['database'] = test_database_connectivity()
    
    # Summary
    print("\n" + "=" * 50)
    print("INTEGRATION TEST SUMMARY")
    print("=" * 50)
    
    for test_name, result in results.items():
        status_icon = {
            'PASS': '[PASS]',
            'FAIL': '[FAIL]', 
            'PARTIAL': '[WARN]'
        }.get(result, '[UNKN]')
        print(f"{status_icon} {test_name.upper()}: {result}")
    
    # Overall status
    passed = sum(1 for r in results.values() if r == 'PASS')
    total = len(results)
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("STATUS: All systems operational - Above Robust™ certification maintained")
    elif passed >= total * 0.8:
        print("STATUS: System functional with minor issues")
    else:
        print("STATUS: System requires attention")

if __name__ == "__main__":
    main()