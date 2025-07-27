@echo off
echo === MikroBot WebSocket Services Startup ===
echo.

echo 1. Starting Django with Channels support...
start "Django WebSocket Server" cmd /k "cd /d C:\Users\HP\Desktop\mikrobot-security-dev && python manage.py runserver 0.0.0.0:8000"

echo 2. Waiting 5 seconds for Django to start...
timeout /t 5 /nobreak > nul

echo 3. Starting WebSocket real-time broadcaster...
start "WebSocket Broadcaster" cmd /k "cd /d C:\Users\HP\Desktop\mikrobot-security-dev && python -c \"import asyncio; from core.websocket_broadcaster import start_realtime_broadcasting; asyncio.run(start_realtime_broadcasting())\""

echo 4. Testing WebSocket connection...
timeout /t 3 /nobreak > nul
curl -s http://localhost:8000/api/v1/pure-signal/status/ | findstr "online"
if %errorlevel%==0 (
    echo ✅ Backend WebSocket ready
) else (
    echo ❌ Backend WebSocket not responding
)

echo.
echo === WebSocket Services Status ===
echo Django Backend: http://localhost:8000
echo React Frontend: http://localhost:3001  
echo WebSocket Endpoint: ws://localhost:8000/ws/dashboard/
echo.
echo Services are starting in separate windows...
echo Close this window when testing is complete.
pause