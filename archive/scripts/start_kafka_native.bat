@echo off
echo Starting Native Kafka Infrastructure for MikroBot...
echo.

REM Check if Kafka is already running
netstat -an | findstr :9092 >nul
if %errorlevel%==0 (
    echo Kafka already running on port 9092!
    echo.
    goto :start_services
)

echo ERROR: Kafka not running!
echo.
echo To start Kafka manually:
echo 1. Download Kafka from https://kafka.apache.org/downloads
echo 2. Extract to C:\kafka
echo 3. Start Zookeeper: cd C:\kafka && .\bin\windows\zookeeper-server-start.bat .\config\zookeeper.properties
echo 4. Start Kafka: cd C:\kafka && .\bin\windows\kafka-server-start.bat .\config\server.properties
echo.
echo OR use Docker: docker-compose up -d kafka zookeeper
echo.
pause
exit /b 1

:start_services
echo Kafka detected - starting MikroBot services...
echo.

echo Step 1: Starting Kafka Bridge (U-Cell 2)...
start "U-Cell 2 Kafka Bridge" cmd /k "cd /d C:\Users\HP\Desktop\mikrobot-security-dev && python kafka_bridge.py"

echo Step 2: Waiting 5 seconds for Kafka Bridge to start...
timeout /t 5 /nobreak >nul

echo Step 3: Starting MCP Agent (U-Cell 3)...
start "U-Cell 3 MCP Agent" cmd /k "cd /d C:\Users\HP\Desktop\mikrobot-security-dev && python mcp_agent.py"

echo.
echo ========================================
echo MikroBot REAL System Started!
echo ========================================
echo.
echo Services running:
echo - Kafka Bridge:    http://localhost:5000/webhook/mt5
echo - MCP Agent:       Processing signals from Kafka
echo - Metrics:         http://localhost:5000/metrics
echo.
echo Next steps:
echo 1. Run: python test_full_pipeline.py
echo 2. Configure MT5 EA webhook: http://localhost:5000/webhook/mt5
echo 3. Start live trading!
echo.
echo Press any key to continue...
pause >nul