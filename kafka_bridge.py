#!/usr/bin/env python
"""
U-Cell 2: KAFKA BRIDGE - Signal Reception
Above Robust™ Quality (Cp/Cpk Target: 3.1)
Simple, robust webhook to Kafka bridge
"""

from flask import Flask, request, jsonify
from confluent_kafka import Producer
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('U-Cell-2-KafkaBridge')

app = Flask(__name__)

# Kafka producer configuration
producer = Producer({
    'bootstrap.servers': 'localhost:9092',
    'acks': 'all',  # Wait for all replicas
    'retries': 3,
    'max.in.flight.requests.per.connection': 1
})

# U-Cell 2 Metrics for Cp/Cpk calculation
metrics = {
    'signals_received': 0,
    'validation_failures': 0,
    'kafka_errors': 0,
    'latencies': [],  # Store last 100 latencies
    'start_time': datetime.now().isoformat()
}

# Poka-Yoke validation rules
REQUIRED_FIELDS = ['symbol', 'action', 'confidence']
VALID_ACTIONS = ['BUY', 'SELL']
VALID_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD', 'EURGBP', 'BTCUSD', 'BTCUSDT']

@app.route('/webhook/mt5', methods=['POST'])
def receive_signal():
    """Main webhook endpoint for MT5 signals"""
    start_time = time.time()
    
    try:
        # Get JSON data
        if not request.is_json:
            metrics['validation_failures'] += 1
            return jsonify({'error': 'Content-Type must be application/json'}), 400
            
        signal = request.json
        logger.info(f"Received signal: {signal.get('symbol', 'unknown')}")
        
        # Poka-Yoke validation
        validation_errors = validate_signal(signal)
        if validation_errors:
            metrics['validation_failures'] += 1
            logger.warning(f"Validation failed: {validation_errors}")
            return jsonify({'error': 'Validation failed', 'details': validation_errors}), 400
        
        # Enrich signal with metadata
        signal['ucell_2_received_at'] = datetime.now().isoformat()
        signal['ucell_2_version'] = '1.0.0'
        
        # Send to Kafka
        try:
            producer.produce('mikrobot.signals.raw', json.dumps(signal))
            producer.flush(timeout=10)
            logger.info(f"Signal sent to Kafka: topic=mikrobot.signals.raw")
        except Exception as kafka_error:
            metrics['kafka_errors'] += 1
            logger.error(f"Kafka send failed: {kafka_error}")
            return jsonify({'error': 'Failed to queue signal'}), 500
        
        # Calculate and store latency
        latency_ms = (time.time() - start_time) * 1000
        metrics['latencies'].append(latency_ms)
        if len(metrics['latencies']) > 100:
            metrics['latencies'].pop(0)  # Keep only last 100
        
        # Update success metrics
        metrics['signals_received'] += 1
        
        # Return success response
        return jsonify({
            'status': 'accepted',
            'signal_id': signal.get('signal_id', f"mt5_{int(time.time())}"),
            'latency_ms': round(latency_ms, 2),
            'kafka_topic': 'mikrobot.signals.raw'
        }), 200
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def validate_signal(signal: Dict[str, Any]) -> list:
    """Poka-Yoke validation for incoming signals"""
    errors = []
    
    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in signal:
            errors.append(f"Missing required field: {field}")
    
    # Validate action
    if 'action' in signal and signal['action'] not in VALID_ACTIONS:
        errors.append(f"Invalid action: {signal['action']}. Must be one of {VALID_ACTIONS}")
    
    # Validate symbol
    if 'symbol' in signal and signal['symbol'] not in VALID_SYMBOLS:
        errors.append(f"Invalid symbol: {signal['symbol']}. Must be one of {VALID_SYMBOLS}")
    
    # Validate confidence
    if 'confidence' in signal:
        try:
            conf = float(signal['confidence'])
            if not 0 <= conf <= 1:
                errors.append(f"Confidence must be between 0 and 1, got {conf}")
        except (TypeError, ValueError):
            errors.append(f"Confidence must be a number, got {signal['confidence']}")
    
    # Validate numeric fields if present
    numeric_fields = ['entry_price', 'stop_loss', 'take_profit', 'stop_loss_pips', 'take_profit_pips']
    for field in numeric_fields:
        if field in signal:
            try:
                float(signal[field])
            except (TypeError, ValueError):
                errors.append(f"{field} must be a number, got {signal[field]}")
    
    return errors

@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Endpoint for monitoring U-Cell 2 performance"""
    
    # Calculate Cp/Cpk
    if len(metrics['latencies']) > 10:
        import numpy as np
        latencies = np.array(metrics['latencies'])
        
        # Target: 10ms, USL: 15ms, LSL: 0ms
        target = 10.0
        usl = 15.0
        lsl = 0.0
        
        mean = np.mean(latencies)
        std = np.std(latencies) if np.std(latencies) > 0 else 0.1
        
        # Calculate Cp and Cpk
        cp = (usl - lsl) / (6 * std)
        cpu = (usl - mean) / (3 * std)
        cpl = (mean - lsl) / (3 * std)
        cpk = min(cpu, cpl)
        
        # Cap at reasonable values
        cpk = min(cpk, 5.0)
        cp = min(cp, 5.0)
    else:
        cp = cpk = 0.0
        mean = 0.0
        std = 0.0
    
    success_rate = (
        metrics['signals_received'] / 
        (metrics['signals_received'] + metrics['validation_failures'] + metrics['kafka_errors'])
        if (metrics['signals_received'] + metrics['validation_failures'] + metrics['kafka_errors']) > 0
        else 0
    )
    
    return jsonify({
        'ucell': 'U-Cell 2 - Kafka Bridge',
        'status': 'operational',
        'metrics': {
            'signals_received': metrics['signals_received'],
            'validation_failures': metrics['validation_failures'],
            'kafka_errors': metrics['kafka_errors'],
            'success_rate': round(success_rate, 4),
            'latency_mean_ms': round(mean, 2),
            'latency_std_ms': round(std, 2),
            'cp': round(cp, 2),
            'cpk': round(cpk, 2)
        },
        'health': 'ABOVE_ROBUST' if cpk >= 3.1 else 'NEEDS_IMPROVEMENT',
        'uptime_since': metrics['start_time']
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint"""
    try:
        # Check Kafka connection with proper message format
        test_message = json.dumps({'health_check': True, 'timestamp': datetime.now().isoformat()})
        producer.produce('mikrobot.signals.raw', test_message)
        producer.flush(timeout=5)
        return jsonify({'status': 'healthy', 'kafka': 'connected'}), 200
    except Exception as e:
        logger.error(f"Kafka health check failed: {e}")
        return jsonify({'status': 'unhealthy', 'kafka': 'disconnected', 'error': str(e)}), 503

if __name__ == '__main__':
    logger.info("Starting U-Cell 2 - Kafka Bridge on port 5000...")
    logger.info("Webhook endpoint: http://localhost:5000/webhook/mt5")
    logger.info("Metrics endpoint: http://localhost:5000/metrics")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)