@echo off
REM MikroBot Production Health Check
REM Essential monitoring for Above Robust™ standards

echo =====================================
echo MikroBot Health Check
echo Above Robust™ System Validation
echo =====================================

echo [INFO] Checking service health...
echo.

echo ---- System Health ----
curl -s http://localhost/health 2>nul
if %errorlevel% neq 0 echo [ERROR] Nginx proxy not responding

echo.
echo ---- Backend API Health ----
curl -s http://localhost:8000/api/v1/system/health/ 2>nul
if %errorlevel% neq 0 echo [ERROR] Django backend not responding

echo.
echo ---- Kafka Bridge Health ----
curl -s http://localhost:5000/health 2>nul
if %errorlevel% neq 0 echo [ERROR] Kafka bridge not responding

echo.
echo ---- Container Status ----
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" --filter "name=mikrobot-"

echo.
echo ---- Resource Usage ----
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" mikrobot-backend mikrobot-kafka mikrobot-redis 2>nul

echo.
echo =====================================
echo Health Check Complete
echo =====================================

pause