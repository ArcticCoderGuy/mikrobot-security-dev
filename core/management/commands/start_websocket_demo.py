"""
Management command to demonstrate WebSocket functionality
Session #10 - Real-time updates simulation for testing
"""

from django.core.management.base import BaseCommand
from core.websocket_signals import EnterpriseUpdater, UCellUpdater, TradingUpdater, AccountUpdater
import time
import random
from datetime import datetime, timezone, timedelta
import uuid

class Command(BaseCommand):
    help = 'Start WebSocket demo with simulated real-time updates'

    def add_arguments(self, parser):
        parser.add_argument(
            '--duration',
            type=int,
            default=60,
            help='Demo duration in seconds (default: 60)'
        )
        parser.add_argument(
            '--interval',
            type=float,
            default=2.0,
            help='Update interval in seconds (default: 2.0)'
        )

    def handle(self, *args, **options):
        duration = options['duration']
        interval = options['interval']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting WebSocket demo for {duration} seconds (interval: {interval}s)')
        )
        
        start_time = time.time()
        end_time = start_time + duration
        
        # Demo data
        forex_pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD', 'EURGBP']
        signal_sources = ['MikroBot_BOS', 'TradingView', 'Telegram Bot', 'PURE_EA']
        
        # Initial account state
        account_balance = 99810.26
        account_equity = account_balance
        daily_trades = 0
        daily_profit = 0.0
        
        iteration = 0
        
        try:
            while time.time() < end_time:
                iteration += 1
                
                self.stdout.write(f'\n--- Demo Iteration {iteration} ---')
                
                # 1. Enterprise Strategy Updates (every 3rd iteration)
                if iteration % 3 == 0:
                    pair = random.choice(forex_pairs)
                    current_profit = random.uniform(0, 500)
                    target_profit = random.uniform(400, 600)
                    week_start = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 6))
                    
                    EnterpriseUpdater.broadcast_weekly_goal_progress(
                        pair, current_profit, target_profit, week_start
                    )
                    self.stdout.write(f'  📊 Enterprise: {pair} weekly progress')
                    
                    # Occasionally trigger phase transitions
                    if random.random() < 0.2:
                        EnterpriseUpdater.broadcast_phase_transition(
                            pair, 
                            'Phase 1: Weekly Goal', 
                            'Phase 2: Added Profit',
                            'Weekly goal achieved'
                        )
                        self.stdout.write(f'  🚀 Enterprise: {pair} phase transition')
                
                # 2. U-Cell Performance Updates (every 2nd iteration)
                if iteration % 2 == 0:
                    cell_id = random.randint(1, 5)
                    cell_names = {
                        1: 'Signal Detection',
                        2: 'Signal Reception', 
                        3: 'Processing & Analysis',
                        4: 'Execution',
                        5: 'Monitoring & Control'
                    }
                    
                    cpk_value = random.uniform(2.8, 3.5)
                    processing_time = random.uniform(150, 450)
                    throughput = random.uniform(3.0, 8.0)
                    
                    UCellUpdater.broadcast_performance_metrics(
                        cell_id, cell_names[cell_id], cpk_value, processing_time, throughput
                    )
                    self.stdout.write(f'  🏭 U-Cell {cell_id}: Cp/Cpk {cpk_value:.2f}')
                
                # 3. Trading Signal Updates (every iteration)
                if random.random() < 0.7:  # 70% chance of signal activity
                    pair = random.choice(forex_pairs)
                    direction = random.choice(['BUY', 'SELL'])
                    strength = random.choice(['weak', 'medium', 'strong'])
                    source = random.choice(signal_sources)
                    signal_id = uuid.uuid4()
                    
                    TradingUpdater.broadcast_signal_received(
                        signal_id, pair, direction, strength, source
                    )
                    self.stdout.write(f'  📡 Signal: {direction} {pair} ({strength})')
                    
                    # Sometimes approve and execute signals
                    if random.random() < 0.6:  # 60% approval rate
                        entry_price = random.uniform(1.0, 1.5) if 'USD' in pair else random.uniform(100, 150)
                        stop_loss = entry_price * (0.99 if direction == 'BUY' else 1.01)
                        take_profit = entry_price * (1.02 if direction == 'BUY' else 0.98)
                        
                        TradingUpdater.broadcast_signal_approved(
                            signal_id, pair, direction, entry_price, stop_loss, take_profit
                        )
                        self.stdout.write(f'  ✅ Approved: {pair} @ {entry_price:.5f}')
                        
                        # Execute trade
                        if random.random() < 0.8:  # 80% execution success
                            trade_id = uuid.uuid4()
                            volume = random.uniform(0.01, 0.1)
                            ticket = random.randint(100000, 999999)
                            
                            TradingUpdater.broadcast_trade_executed(
                                trade_id, signal_id, pair, direction, entry_price, volume, ticket
                            )
                            self.stdout.write(f'  🎯 Executed: {volume:.2f} {pair}')
                            
                            daily_trades += 1
                            
                            # Sometimes close trades
                            if random.random() < 0.3:  # 30% chance of immediate close
                                close_price = entry_price * random.uniform(0.998, 1.002)
                                profit_loss = (close_price - entry_price) * volume * 100000
                                if direction == 'SELL':
                                    profit_loss *= -1
                                
                                TradingUpdater.broadcast_trade_closed(
                                    trade_id, pair, direction, close_price, profit_loss, 'manual_close'
                                )
                                daily_profit += profit_loss
                                account_equity += profit_loss
                                self.stdout.write(f'  💰 Closed: {profit_loss:+.2f} USD')
                
                # 4. Account Updates (every 4th iteration)
                if iteration % 4 == 0:
                    # Simulate small account changes
                    account_equity += random.uniform(-10, 15)
                    margin = random.uniform(0, 1000)
                    free_margin = account_equity - margin
                    margin_level = (account_equity / margin * 100) if margin > 0 else 0
                    
                    AccountUpdater.broadcast_balance_update(
                        account_balance, account_equity, margin, free_margin, margin_level
                    )
                    self.stdout.write(f'  💳 Account: {account_equity:.2f} USD')
                    
                    # Daily summary occasionally
                    if iteration % 8 == 0:
                        win_rate = random.uniform(60, 85)
                        total_pips = random.uniform(-5, 25)
                        
                        AccountUpdater.broadcast_daily_pnl(
                            daily_profit, daily_trades, win_rate, total_pips
                        )
                        self.stdout.write(f'  📈 Daily: {daily_profit:+.2f} USD, {win_rate:.1f}% win rate')
                
                # 5. U-Cell Factory Status (every 5th iteration)
                if iteration % 5 == 0:
                    overall_cpk = random.uniform(3.0, 3.5)
                    total_throughput = random.uniform(15, 25)
                    error_rate = random.uniform(0.001, 0.01)
                    defect_prevention = random.uniform(98.5, 99.9)
                    
                    UCellUpdater.broadcast_factory_status(
                        overall_cpk, total_throughput, error_rate, defect_prevention
                    )
                    self.stdout.write(f'  🏭 Factory: Cp/Cpk {overall_cpk:.2f} (Above Robust™)')
                
                # ATR Validation (occasionally)
                if random.random() < 0.3:
                    pair = random.choice(forex_pairs)
                    atr_value = random.uniform(2, 15)
                    is_safe = 4 <= atr_value <= 12
                    
                    EnterpriseUpdater.broadcast_atr_validation(pair, atr_value, is_safe)
                    status = "✅ Safe" if is_safe else "⚠️ Unsafe"
                    self.stdout.write(f'  📏 ATR: {pair} {atr_value:.1f} pips {status}')
                
                # Wait for next iteration
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.stdout.write('\nDemo interrupted by user')
        
        self.stdout.write(
            self.style.SUCCESS(f'\nWebSocket demo completed! Ran {iteration} iterations.')
        )
        self.stdout.write(
            self.style.SUCCESS(f'Final stats: {daily_trades} trades, {daily_profit:+.2f} USD P&L')
        )