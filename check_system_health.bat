@echo off
:: MikroBot System Health Check
:: Above Robust™ Monitoring and Diagnostics

echo.
echo ========================================
echo  MikroBot System Health Check
echo  Above Robust™ Trading System
echo ========================================
echo.

echo [1/5] Docker Container Status:
echo ========================================
docker-compose -f docker-compose.unified.yml ps

echo.
echo [2/5] Service Health Checks:
echo ========================================

echo Testing Nginx (Main Proxy)...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost/health
if %errorlevel% neq 0 echo ❌ Nginx - FAILED

echo Testing Django Backend...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost:8000/api/v1/system/health/
if %errorlevel% neq 0 echo ❌ Django Backend - FAILED

echo Testing React Frontend...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost:3000/
if %errorlevel% neq 0 echo ❌ React Frontend - FAILED

echo Testing Kafka Bridge...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost:5000/health
if %errorlevel% neq 0 echo ❌ Kafka Bridge - FAILED

echo Testing Grafana...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost:3001/api/health
if %errorlevel% neq 0 echo ❌ Grafana - FAILED

echo Testing Prometheus...
curl -s -o nul -w "Status: %%{http_code} - Response Time: %%{time_total}s\n" http://localhost:9090/api/v1/query?query=up
if %errorlevel% neq 0 echo ❌ Prometheus - FAILED

echo.
echo [3/5] Resource Usage:
echo ========================================
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.PIDs}}"

echo.
echo [4/5] Log Summary (Last 10 lines):
echo ========================================
docker-compose -f docker-compose.unified.yml logs --tail=10 nginx
docker-compose -f docker-compose.unified.yml logs --tail=10 backend

echo.
echo [5/5] Trading System Status:
echo ========================================
echo Testing signal processing pipeline...
curl -s -X POST -H "Content-Type: application/json" -d "{\"symbol\":\"EURUSD\",\"action\":\"BUY\",\"confidence\":0.85,\"source\":\"health_check\"}" http://localhost:5000/webhook/mt5
if %errorlevel% equ 0 (
    echo ✅ Signal processing pipeline - OPERATIONAL
) else (
    echo ❌ Signal processing pipeline - FAILED
)

echo.
echo ========================================
echo  System Health Check Complete
echo ========================================
echo.
echo 📊 For detailed monitoring: http://localhost:3001
echo 📈 For metrics dashboard: http://localhost:9090
echo 🌐 Main application: http://localhost
echo.
pause