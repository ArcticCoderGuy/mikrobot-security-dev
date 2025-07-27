@echo off
REM MikroBot Production Shutdown - Clean Stop

echo =====================================
echo MikroBot Production Shutdown
echo Above Robust™ Trading System
echo =====================================

echo [INFO] Stopping production services gracefully...
docker-compose -f docker-compose.production.yml down

echo.
echo [INFO] Cleaning up volumes (optional)...
set /p cleanup="Remove data volumes? (y/N): "
if /i "%cleanup%"=="y" (
    docker-compose -f docker-compose.production.yml down -v
    echo [INFO] Data volumes removed
) else (
    echo [INFO] Data volumes preserved
)

echo.
echo [SUCCESS] MikroBot Production Environment Stopped
echo.

pause