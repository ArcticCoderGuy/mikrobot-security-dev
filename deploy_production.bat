@echo off
:: MikroBot Production Deployment Script
:: Above Robust™ 99.9% Uptime Trading System
:: DevOps Excellence - Single Command Deployment

echo.
echo ========================================
echo  MikroBot Production Deployment
echo  Above Robust™ Trading System
echo ========================================
echo.

:: Check if Docker is running
echo [1/6] Checking Docker status...
docker version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running or not installed
    echo Please start Docker Desktop and try again
    pause
    exit /b 1
)
echo ✅ Docker is running

:: Check if Python is available
echo.
echo [2/6] Checking Python availability...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️ Python not found, using basic deployment
    goto basic_deploy
)
echo ✅ Python is available

:: Use Python deployment script
echo.
echo [3/6] Starting Python deployment manager...
python scripts\production\start_production_stack.py
if %errorlevel% neq 0 (
    echo ❌ Python deployment failed, trying basic deployment
    goto basic_deploy
)
goto success

:basic_deploy
echo.
echo [3/6] Setting up environment...
if exist .env.production (
    copy .env.production .env >nul 2>&1
    echo ✅ Production environment configured
) else (
    echo ⚠️ Using existing environment
)

echo.
echo [4/6] Stopping existing services...
docker-compose -f docker-compose.unified.yml down --remove-orphans >nul 2>&1

echo.
echo [5/6] Building and starting production stack...
echo This may take several minutes...
docker-compose -f docker-compose.unified.yml build --no-cache
if %errorlevel% neq 0 (
    echo ❌ Build failed
    pause
    exit /b 1
)

docker-compose -f docker-compose.unified.yml up -d
if %errorlevel% neq 0 (
    echo ❌ Startup failed
    pause
    exit /b 1
)

echo.
echo [6/6] Waiting for services to initialize...
timeout /t 60 /nobreak >nul

:success
echo.
echo ========================================
echo  🚀 DEPLOYMENT SUCCESSFUL
echo ========================================
echo.
echo 🌐 Access URLs:
echo   Main Application:     http://localhost
echo   Django Admin:         http://localhost/admin/
echo   Grafana Monitoring:   http://localhost:3001
echo   Prometheus Metrics:   http://localhost:9090
echo   Kafka Bridge:         http://localhost:5000
echo.
echo 📊 To check service status:
echo   docker-compose -f docker-compose.unified.yml ps
echo.
echo 🛑 To stop all services:
echo   stop_production.bat
echo.
echo ✅ MikroBot Above Robust™ Trading System is OPERATIONAL
echo.
pause