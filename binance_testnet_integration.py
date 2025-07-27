#!/usr/bin/env python
"""
Binance Testnet Integration for Real Bitcoin Trading
Weekend testing with real crypto data
"""

import requests
import hmac
import hashlib
import time
from datetime import datetime
import json

class BinanceTestnetTrader:
    """Binance Testnet API integration for MikroBot"""
    
    def __init__(self, api_key="", api_secret=""):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = "https://testnet.binance.vision"
        
    def get_account_info(self):
        """Get testnet account balance"""
        endpoint = "/api/v3/account"
        params = {"timestamp": int(time.time() * 1000)}
        
        # Create signature
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        params["signature"] = signature
        
        headers = {"X-MBX-APIKEY": self.api_key}
        
        response = requests.get(f"{self.base_url}{endpoint}", params=params, headers=headers)
        return response.json()
        
    def get_btc_price(self):
        """Get current Bitcoin price"""
        response = requests.get(f"{self.base_url}/api/v3/ticker/price?symbol=BTCUSDT")
        return float(response.json()["price"])
        
    def place_test_order(self, symbol="BTCUSDT", side="BUY", quantity=0.001):
        """Place test order on Binance Testnet"""
        endpoint = "/api/v3/order/test"
        
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
            "timestamp": int(time.time() * 1000)
        }
        
        # Create signature
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        params["signature"] = signature
        headers = {"X-MBX-APIKEY": self.api_key}
        
        response = requests.post(f"{self.base_url}{endpoint}", data=params, headers=headers)
        return response.status_code == 200

def setup_binance_testnet():
    """Setup instructions for Binance Testnet"""
    print("🔑 Binance Testnet Setup Instructions:")
    print("1. Go to: https://testnet.binance.vision")
    print("2. Login with GitHub account")
    print("3. Generate API Key & Secret")
    print("4. Copy credentials to this script")
    print("5. Test with $10,000 fake USDT")
    print()
    print("Benefits:")
    print("✅ Real Bitcoin price data")
    print("✅ Real API responses")
    print("✅ $10,000 demo balance")
    print("✅ 24/7 crypto markets")

if __name__ == '__main__':
    setup_binance_testnet()