import requests
import json

# Test signal data - COMPLETE BOS SIGNAL
signal_data = {
    'symbol': 'BTCUSD',
    'direction': 'BUY',  # Added missing field
    'action': 'BUY',
    'confidence': 0.85,
    'trigger_price': 67500.00,
    'account': 107033913,
    'ea_name': 'MikroBot_BOS',
    'signal_type': 'BOS_RETEST',
    'h1_bos_level': 67450.00,
    'h1_bos_direction': 'BULLISH',
    'timeframe': 'M15'
}

print("Sending test signal to Mikrobot API...")

try:
    # Send POST request to API
    r = requests.post('http://127.0.0.1:8000/api/v1/pure-signal/', json=signal_data)
    
    print(f'API Status: {r.status_code}')
    
    if r.status_code == 200:
        print(f'Response: {json.dumps(r.json(), indent=2)}')
    else:
        print(f'Error response: {r.text}')
        
except Exception as e:
    print(f'Connection error: {e}')