"""
Django management command to start the Live MT5 service
Background service for continuous real-time data polling
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import logging
import time
import signal
import sys

from core.live_mt5_service import start_live_mt5_service, stop_live_mt5_service, get_live_service_status

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Start the Live MT5 service for real-time trading data'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--poll-interval',
            type=int,
            default=2,
            help='Polling interval in seconds (default: 2)'
        )
        parser.add_argument(
            '--daemon',
            action='store_true',
            help='Run as background daemon'
        )
    
    def handle(self, *args, **options):
        poll_interval = options['poll_interval']
        daemon_mode = options['daemon']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting Live MT5 Service with {poll_interval}s polling interval')
        )
        
        # Setup signal handlers for graceful shutdown
        def signal_handler(sig, frame):
            self.stdout.write(self.style.WARNING('Received shutdown signal, stopping service...'))
            stop_live_mt5_service()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Start the live service
            start_live_mt5_service()
            
            self.stdout.write(
                self.style.SUCCESS('Live MT5 Service started successfully')
            )
            
            # Display status
            status = get_live_service_status()
            self.stdout.write(f"Service status: {status}")
            
            if daemon_mode:
                self.stdout.write(
                    self.style.SUCCESS('Running in daemon mode. Press Ctrl+C to stop.')
                )
                # Keep the service running
                try:
                    while True:
                        time.sleep(10)
                        # Periodic status check
                        status = get_live_service_status()
                        if not status['running']:
                            self.stdout.write(
                                self.style.ERROR('Service stopped unexpectedly, restarting...')
                            )
                            start_live_mt5_service()
                except KeyboardInterrupt:
                    self.stdout.write(self.style.WARNING('Stopping service...'))
            else:
                self.stdout.write(
                    self.style.SUCCESS('Service started. Use --daemon to run in background.')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to start Live MT5 Service: {e}')
            )
            logger.error(f'Error starting Live MT5 Service: {e}')
            sys.exit(1)
        finally:
            stop_live_mt5_service()
            self.stdout.write(self.style.SUCCESS('Live MT5 Service stopped'))