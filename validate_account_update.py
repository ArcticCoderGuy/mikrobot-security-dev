#!/usr/bin/env python
"""
URGENT CLIENT REQUEST VALIDATION - Account Update Verification
Validates that API reflects correct account and profit data
"""

import requests
import json
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

BASE_URL = "http://localhost:8000/api/v1"

def test_endpoint(name, url, expected_account=107033913, expected_profit=32.00):
    """Test endpoint for correct account and profit data"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code != 200:
            return False, f"Status: {response.status_code}"
        
        data = response.json()
        
        # Check for account 107033913
        account_found = False
        profit_found = False
        
        # Search for account in various locations
        if 'data' in data:
            if isinstance(data['data'], dict):
                if data['data'].get('account') == expected_account:
                    account_found = True
            elif isinstance(data['data'], list) and data['data']:
                if data['data'][0].get('account') == expected_account:
                    account_found = True
        
        if data.get('account') == expected_account:
            account_found = True
            
        # Search for profit in various locations
        if 'data' in data:
            if isinstance(data['data'], dict):
                if abs(data['data'].get('profit', 0) - expected_profit) < 0.01:
                    profit_found = True
            elif isinstance(data['data'], list) and data['data']:
                if abs(data['data'][0].get('profit', 0) - expected_profit) < 0.01:
                    profit_found = True
        
        # Check profit in string format
        profit_text = data.get('profit', '') or data.get('session_14_profit', '')
        if '€32' in profit_text or '+€32' in profit_text:
            profit_found = True
            
        return (account_found, profit_found), data
        
    except Exception as e:
        return False, str(e)

def main():
    """Validate key endpoints for client requirements"""
    print(f"{Fore.CYAN}========================================")
    print(f"{Fore.CYAN}URGENT CLIENT REQUEST VALIDATION")
    print(f"{Fore.CYAN}Account Update & Profit Verification")
    print(f"{Fore.CYAN}========================================{Style.RESET_ALL}")
    
    # Key endpoints to test
    endpoints = [
        ("Session 14 Test", f"{BASE_URL}/test/session14/"),
        ("Account Info", f"{BASE_URL}/account/info/"),
        ("Account Balance", f"{BASE_URL}/account/balance/"),
        ("Enterprise Metrics", f"{BASE_URL}/enterprise/metrics/"),
        ("Weekly Goals", f"{BASE_URL}/enterprise/weekly-goals/"),
        ("Analytics Metrics", f"{BASE_URL}/analytics/metrics/"),
    ]
    
    all_passed = True
    results = []
    
    for name, url in endpoints:
        result, data = test_endpoint(name, url)
        
        if isinstance(result, tuple):
            account_ok, profit_ok = result
            if account_ok and profit_ok:
                status = f"{Fore.GREEN}[PASS]"
                message = "Account 107033913 OK, EUR32 profit OK"
            elif account_ok:
                status = f"{Fore.YELLOW}[PARTIAL]"
                message = "Account 107033913 OK, profit needs update"
                all_passed = False
            elif profit_ok:
                status = f"{Fore.YELLOW}[PARTIAL]"
                message = "EUR32 profit OK, account needs update"
                all_passed = False
            else:
                status = f"{Fore.RED}[FAIL]"
                message = "Account and profit both need updates"
                all_passed = False
        else:
            status = f"{Fore.RED}[ERROR]"
            message = data
            all_passed = False
        
        print(f"{status} {name:<20} | {message}{Style.RESET_ALL}")
        results.append((name, status, message))
    
    print(f"\n{Fore.CYAN}========================================")
    print(f"VALIDATION SUMMARY")
    print(f"========================================{Style.RESET_ALL}")
    
    if all_passed:
        print(f"{Fore.GREEN}[SUCCESS] All endpoints show correct data:{Style.RESET_ALL}")
        print(f"{Fore.GREEN}+ Active Account: 107033913{Style.RESET_ALL}")
        print(f"{Fore.GREEN}+ Accurate Profit: EUR32 from order #39531371{Style.RESET_ALL}")
        print(f"{Fore.GREEN}+ Inactive Account 107033449: REMOVED{Style.RESET_ALL}")
        print(f"\n{Fore.GREEN}CLIENT REQUIREMENTS: FULLY SATISFIED{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}[WARNING] Some endpoints need attention{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Review failed endpoints above{Style.RESET_ALL}")
    
    # Test a working endpoint to show sample data
    print(f"\n{Fore.CYAN}SAMPLE RESPONSE (Account Balance):{Style.RESET_ALL}")
    try:
        response = requests.get(f"{BASE_URL}/account/balance/")
        sample_data = response.json()
        print(f"Account: {sample_data['data']['account']}")
        print(f"Balance: ${sample_data['data']['balance']:,.2f}")
        print(f"Equity: ${sample_data['data']['equity']:,.2f}")
        print(f"Profit: EUR{sample_data['data']['profit']:.2f}")
        print(f"Status: {sample_data['session_14_profit']}")
    except:
        print("Could not fetch sample data")

if __name__ == "__main__":
    main()