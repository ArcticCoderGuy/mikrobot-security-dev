@echo off
echo ========================================
echo  MikroBot Live Trading Dashboard
echo  Real-time MT5 Integration System
echo ========================================
echo.

echo Starting Live MT5 Services...
echo.

REM Start Django development server with WebSocket support
echo [1/3] Starting Django + WebSocket server...
start /B python manage.py runserver 8000
timeout /t 3 >nul

REM Start Live MT5 background service
echo [2/3] Starting Live MT5 data polling service...
start /B python manage.py start_live_mt5 --daemon
timeout /t 2 >nul

REM Start React frontend
echo [3/3] Starting React frontend...
cd frontend
start /B npm run dev
cd ..

echo.
echo ========================================
echo  Live Trading System Started!
echo ========================================
echo.
echo Access Points:
echo  🌐 Django Backend:  http://localhost:8000
echo  ⚡ React Frontend:  http://localhost:3000
echo  📊 Live Dashboard:  http://localhost:3000/live
echo  🔗 API Endpoints:   http://localhost:8000/api/live/
echo.
echo WebSocket Connections:
echo  📈 Dashboard:       ws://localhost:8000/ws/dashboard/
echo  📊 Trading:         ws://localhost:8000/ws/trading/
echo  💰 Account:         ws://localhost:8000/ws/account/
echo.
echo To stop all services, close this window or press Ctrl+C
echo.
pause