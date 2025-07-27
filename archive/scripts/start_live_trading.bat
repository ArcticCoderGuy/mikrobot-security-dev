@echo off
echo ========================================
echo  MikroBot Live Trading Startup
echo  Session #13 - Kafka Trading Factory
echo ========================================

echo.
echo [1/4] Checking Kafka Infrastructure...
netstat -an | findstr :9092 >nul
if %errorlevel%==0 (
    echo ✓ Kafka Server running on port 9092
) else (
    echo ✗ Kafka Server NOT running! Start Kafka first.
    pause
    exit /b 1
)

netstat -an | findstr :5000 >nul
if %errorlevel%==0 (
    echo ✓ U-Cell 2 (Kafka Bridge) running on port 5000
) else (
    echo ✗ U-Cell 2 NOT running! Start kafka_bridge.py first.
    pause
    exit /b 1
)

echo.
echo [2/4] Starting U-Cell 3 (MCP Agent)...
start "U-Cell 3 MCP Agent" cmd /c "python mcp_agent.py"
timeout /t 3 >nul

echo.
echo [3/4] Starting U-Cell 4 (MT5 Executor)...
start "U-Cell 4 MT5 Executor" cmd /c "python mt5_executor.py"
timeout /t 3 >nul

echo.
echo [4/4] Live Trading Factory Status:
echo ========================================
echo ✓ Kafka Infrastructure: OPERATIONAL
echo ✓ U-Cell 2 (Bridge): http://localhost:5000
echo ✓ U-Cell 3 (MCP Agent): BACKGROUND
echo ✓ U-Cell 4 (MT5 Executor): BACKGROUND
echo.
echo READY FOR LIVE TRADING!
echo.
echo Next Steps:
echo 1. Open MT5 Terminal
echo 2. Enable WebRequest for localhost:5000
echo 3. Attach MikroBot_BOS.mq5 to EURUSD chart
echo 4. Wait for BOS signals...
echo.
pause