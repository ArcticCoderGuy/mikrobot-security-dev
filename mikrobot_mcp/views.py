from django.http import JsonResponse

def health_check(request):
    """Simple health check endpoint for Railway.app"""
    return JsonResponse({
        'status': 'healthy',
        'service': 'MikroBot',
        'version': '1.0'
    })