#!/usr/bin/env python
"""
Django-Kafka Bridge - Connect existing Django API to Kafka pipeline
Listens to Django signal saves and forwards to Kafka
"""

import django
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mikrobot_mcp.settings')
django.setup()

from django.db.models.signals import post_save
from django.dispatch import receiver
from signals.models import MQL5Signal
from confluent_kafka import Producer
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('Django-Kafka-Bridge')

class DjangoKafkaBridge:
    """Bridge between Django API and Kafka pipeline"""
    
    def __init__(self):
        self.producer = Producer({
            'bootstrap.servers': 'localhost:9092',
            'acks': 'all'
        })
        logger.info("Django-Kafka Bridge initialized")
        
    def send_to_kafka(self, signal_instance):
        """Convert Django signal to Kafka message"""
        try:
            # Convert Django model to dict
            signal_data = {
                'signal_id': f'django_{signal_instance.id}',
                'symbol': signal_instance.symbol,
                'action': signal_instance.direction,
                'confidence': float(signal_instance.signal_strength) / 100.0,  # Convert to 0-1
                'ea_name': signal_instance.ea_name or 'MikroBot_BOS',
                'ea_version': signal_instance.ea_version or '1.04',
                'trigger_price': float(signal_instance.trigger_price or 0),
                'timestamp': signal_instance.signal_timestamp.isoformat(),
                'source': 'django_api',
                'django_signal_id': signal_instance.id
            }
            
            # Add optional fields if available
            if hasattr(signal_instance, 'h1_bos_level') and signal_instance.h1_bos_level:
                signal_data['h1_bos_level'] = float(signal_instance.h1_bos_level)
            if hasattr(signal_instance, 'm15_break_high') and signal_instance.m15_break_high:
                signal_data['m15_break_high'] = float(signal_instance.m15_break_high)
            if hasattr(signal_instance, 'm15_break_low') and signal_instance.m15_break_low:
                signal_data['m15_break_low'] = float(signal_instance.m15_break_low)
                
            # Send to Kafka
            signal_json = json.dumps(signal_data).encode('utf-8')
            self.producer.produce('mikrobot.signals.raw', signal_json)
            self.producer.flush()
            
            logger.info(f"Sent Django signal {signal_instance.id} to Kafka: {signal_instance.symbol} {signal_instance.direction}")
            
        except Exception as e:
            logger.error(f"Failed to send signal to Kafka: {e}")

# Global bridge instance
kafka_bridge = DjangoKafkaBridge()

@receiver(post_save, sender=MQL5Signal)
def forward_signal_to_kafka(sender, instance, created, **kwargs):
    """Django signal handler - forwards new signals to Kafka"""
    if created:  # Only for new signals
        logger.info(f"New Django signal received: {instance.symbol} {instance.direction}")
        kafka_bridge.send_to_kafka(instance)

if __name__ == '__main__':
    logger.info("Django-Kafka Bridge started")
    logger.info("Listening for Django signal saves...")
    
    # Keep alive
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Django-Kafka Bridge shutting down...")