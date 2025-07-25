"""
Discord webhook integration for receiving trading signals
"""
import re
import logging
from decimal import Decimal
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json

from .models import MQL5Signal

logger = logging.getLogger(__name__)

@csrf_exempt
@require_POST
def discord_webhook(request):
    """
    Webhook endpoint for receiving Discord trading signals
    
    Expected format from Discord:
    🔥 EURUSD BUY 
    Entry: 1.0850
    SL: 1.0800
    TP: 1.0900
    """
    try:
        # Parse JSON payload from Discord
        if request.content_type == 'application/json':
            data = json.loads(request.body.decode('utf-8'))
            message_content = data.get('content', '')
        else:
            # Fallback for direct text
            message_content = request.body.decode('utf-8')
        
        logger.info(f"Discord webhook received: {message_content}")
        
        # Parse the signal from message
        signal_data = parse_discord_signal(message_content)
        
        if not signal_data:
            return JsonResponse({
                'success': False,
                'error': 'Could not parse signal from message'
            }, status=400)
        
        # Determine source name based on message content or use default
        source_name = 'STS_SIGNALS'  # Default for Simple Trading Solutions signals
        
        # Create signal in database
        signal = MQL5Signal.objects.create(
            source_name=source_name,
            symbol=signal_data['symbol'],
            direction=signal_data['direction'],
            entry_price=signal_data['entry'],
            stop_loss=signal_data['sl'],
            take_profit=signal_data['tp'],
            signal_strength='high',  # Discord signals assumed high quality
            signal_timestamp=datetime.now(),  # Add required timestamp
            status='approved',  # Auto-approve STS signals
            raw_signal_data=json.dumps({
                'original_message': message_content,
                'parsed_at': datetime.now().isoformat()
            })
        )
        
        logger.info(f"Discord signal created: {signal.id}")
        
        return JsonResponse({
            'success': True,
            'signal_id': str(signal.id),
            'message': 'Signal received and created'
        })
        
    except Exception as e:
        logger.error(f"Discord webhook error: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

def parse_discord_signal(message):
    """
    Parse trading signal from Discord message
    
    Supports multiple formats:
    - 🔥 EURUSD BUY Entry: 1.0850 SL: 1.0800 TP: 1.0900
    - EURUSD BUY 1.0850 SL:1.0800 TP:1.0900  
    - Symbol: EURUSD Direction: BUY Entry: 1.0850 Stop: 1.0800 Target: 1.0900
    """
    try:
        message = message.upper().strip()
        logger.info(f"Parsing message: {message[:200]}...")
        
        # Simple fallback for Simple Trading Solutions
        if 'RECOMMENDED ACTION: BUY' in message:
            # Extract AUDUSD BUY from Buy Trade Parameters
            symbol_match = re.search(r'TRADE READY ON ([A-Z]{6})', message)
            entry_match = re.search(r'BUY TRADE PARAMETERS:.*?ENTRY: ([\d.]+)', message, re.DOTALL)
            sl_match = re.search(r'BUY TRADE PARAMETERS:.*?SL:.*?- ([\d.]+)', message, re.DOTALL)
            tp_match = re.search(r'BUY TRADE PARAMETERS:.*?TP1:.*?- ([\d.]+)', message, re.DOTALL)
            
            if symbol_match and entry_match and sl_match and tp_match:
                return {
                    'symbol': symbol_match.group(1),
                    'direction': 'BUY',
                    'entry': Decimal(entry_match.group(1)),
                    'sl': Decimal(sl_match.group(1)),
                    'tp': Decimal(tp_match.group(1))
                }
        
        if 'RECOMMENDED ACTION: SELL' in message:
            # Extract AUDUSD SELL from Sell Trade Parameters
            symbol_match = re.search(r'TRADE READY ON ([A-Z]{6})', message)
            entry_match = re.search(r'SELL TRADE PARAMETERS:.*?ENTRY: ([\d.]+)', message, re.DOTALL)
            sl_match = re.search(r'SELL TRADE PARAMETERS:.*?SL:.*?- ([\d.]+)', message, re.DOTALL)
            tp_match = re.search(r'SELL TRADE PARAMETERS:.*?TP1:.*?- ([\d.]+)', message, re.DOTALL)
            
            if symbol_match and entry_match and sl_match and tp_match:
                return {
                    'symbol': symbol_match.group(1),
                    'direction': 'SELL',
                    'entry': Decimal(entry_match.group(1)),
                    'sl': Decimal(sl_match.group(1)),
                    'tp': Decimal(tp_match.group(1))
                }

        # Common patterns for signal parsing
        patterns = [
            # Pattern 1: Simple Trading Solutions format
            r'TRADE\s+READY\s+ON\s+([A-Z]{6}).*?RECOMMENDED ACTION:\s*(BUY|SELL).*?(?:BUY|SELL)\s+TRADE PARAMETERS:.*?ENTRY:\s*(\d+\.\d+).*?SL:.*?-\s*(\d+\.\d+).*?TP1:.*?-\s*(\d+\.\d+)',
            
            # Pattern 2: Simple BUY @ price format
            r'(BUY|SELL)\s*@\s*(\d+\.\d+).*?ENTRY:\s*(\d+\.\d+).*?SL:.*?(\d+\.\d+).*?TP1?:.*?(\d+\.\d+)',
            
            # Pattern 3: Standard format - EURUSD BUY Entry: 1.0850 SL: 1.0800 TP: 1.0900
            r'(?:🔥\s*)?([A-Z]{6})\s+(BUY|SELL).*?ENTRY?\s*:?\s*(\d+\.\d+).*?SL\s*:?\s*(\d+\.\d+).*?TP1?\s*:?\s*(\d+\.\d+)',
            
            # Pattern 4: Compact format - EURUSD BUY 1.0850 SL:1.0800 TP:1.0900
            r'([A-Z]{6})\s+(BUY|SELL)\s+(\d+\.\d+).*?SL:?\s*(\d+\.\d+).*?TP:?\s*(\d+\.\d+)',
            
            # Pattern 5: Verbose format - Symbol: EURUSD Direction: BUY Entry: 1.0850 Stop: 1.0800 Target: 1.0900
            r'SYMBOL:?\s*([A-Z]{6}).*?(?:DIRECTION|DIR):?\s*(BUY|SELL).*?ENTRY:?\s*(\d+\.\d+).*?(?:STOP|SL):?\s*(\d+\.\d+).*?(?:TARGET|TP):?\s*(\d+\.\d+)',
        ]
        
        for i, pattern in enumerate(patterns):
            match = re.search(pattern, message, re.IGNORECASE | re.DOTALL)
            if match:
                groups = match.groups()
                
                if i == 0:  # Simple Trading Solutions format: Trade READY on AUDUSD! Recommended Action: BUY
                    symbol = groups[0]
                    direction = groups[1].upper() 
                    entry = Decimal(groups[2])  # Entry price
                    sl = Decimal(groups[3])     # SL price
                    tp = Decimal(groups[4])     # TP price
                elif i == 1:  # Simple BUY @ format
                    direction = groups[0].upper()
                    entry = Decimal(groups[2])
                    # Extract symbol from message
                    symbol_match = re.search(r'(USD[A-Z]{3}|[A-Z]{3}USD|EUR[A-Z]{3}|GBP[A-Z]{3}|[A-Z]{6})', message)
                    symbol = symbol_match.group(1) if symbol_match else 'USDJPY'
                    sl = Decimal(groups[3])
                    tp = Decimal(groups[4])
                else:  # Standard formats
                    symbol = groups[0]
                    direction = groups[1].upper()
                    entry = Decimal(groups[2])
                    sl = Decimal(groups[3])
                    tp = Decimal(groups[4])
                
                # Basic validation
                if validate_signal_prices(symbol, direction, entry, sl, tp):
                    return {
                        'symbol': symbol,
                        'direction': direction,
                        'entry': entry,
                        'sl': sl,
                        'tp': tp
                    }
        
        return None
        
    except Exception as e:
        logger.error(f"Error parsing Discord signal: {e}")
        return None

def validate_signal_prices(symbol, direction, entry, sl, tp):
    """
    Validate that signal prices make sense
    """
    try:
        if direction == 'BUY':
            # For BUY: SL should be below entry, TP should be above entry
            if sl >= entry:
                logger.warning(f"Invalid BUY signal: SL {sl} >= Entry {entry}")
                return False
            if tp <= entry:
                logger.warning(f"Invalid BUY signal: TP {tp} <= Entry {entry}")
                return False
        else:  # SELL
            # For SELL: SL should be above entry, TP should be below entry
            if sl <= entry:
                logger.warning(f"Invalid SELL signal: SL {sl} <= Entry {entry}")
                return False
            if tp >= entry:
                logger.warning(f"Invalid SELL signal: TP {tp} >= Entry {entry}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"Error validating signal: {e}")
        return False