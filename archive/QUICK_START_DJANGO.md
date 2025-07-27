# 🚀 Quick Django Server Startup Guide

## Method 1: Double-click the batch file
```
Double-click: start_django.bat
```

## Method 2: VS Code Terminal
```powershell
# 1. Open VS Code terminal in the project folder
# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Install missing dependency
pip install python-dotenv

# 4. Start WebSocket server
daphne -p 8000 mikrobot_mcp.asgi:application
```

## Method 3: Command Prompt
```cmd
# Navigate to project folder
cd C:\Users\HP\Desktop\mikrobot-security-dev

# Activate virtual environment
venv\Scripts\activate

# Install dependency
pip install python-dotenv

# Start server
daphne -p 8000 mikrobot_mcp.asgi:application
```

## What you'll see when working:
```
Daphne server running on port 8000
Django Channels: WebSocket server active
Ready for connections: ws://127.0.0.1:8000/ws/
```

## Open in browser:
- **Django Admin**: http://127.0.0.1:8000/admin/
- **API Endpoints**: http://127.0.0.1:8000/api/v1/
- **WebSocket Test**: Use browser dev tools to connect to ws://127.0.0.1:8000/ws/dashboard/

## If still having issues:
The error you got means your virtual environment isn't properly activated in VS Code. Try Method 1 (batch file) first - it will handle everything automatically!