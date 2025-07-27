@echo off
:: MikroBot Deployment Validation
:: Above Robust™ Quality Assurance

echo.
echo ========================================
echo  MikroBot Deployment Validation
echo  Above Robust™ Quality Assurance
echo ========================================
echo.

:: Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️ Python not found, running basic validation...
    goto basic_validation
)

:: Run comprehensive Python validation
echo 🔍 Running comprehensive validation with Python...
python scripts\production\validate_deployment.py
if %errorlevel% equ 0 (
    echo.
    echo ✅ Comprehensive validation PASSED
    echo 🚀 System ready for deployment!
    echo.
    echo Next steps:
    echo   1. Run: deploy_production.bat
    echo   2. Wait for services to start (60-90 seconds)
    echo   3. Access: http://localhost
    goto end
) else (
    echo.
    echo ❌ Comprehensive validation FAILED
    echo 🛠️ Fix critical errors before deployment
    goto end
)

:basic_validation
echo.
echo [1/5] Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker not found - Install Docker Desktop
    goto failed
)
echo ✅ Docker installed

echo.
echo [2/5] Checking Docker daemon...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker daemon not running - Start Docker Desktop
    goto failed
)
echo ✅ Docker running

echo.
echo [3/5] Checking required files...
if not exist "docker-compose.unified.yml" (
    echo ❌ docker-compose.unified.yml not found
    goto failed
)
if not exist "Dockerfile.backend" (
    echo ❌ Dockerfile.backend not found
    goto failed
)
if not exist ".env.production" (
    echo ❌ .env.production not found
    goto failed
)
echo ✅ Required files present

echo.
echo [4/5] Checking configuration...
if not exist "nginx\nginx.conf" (
    echo ❌ Nginx configuration missing
    goto failed
)
if not exist "monitoring\prometheus.yml" (
    echo ❌ Monitoring configuration missing
    goto failed
)
echo ✅ Configuration files present

echo.
echo [5/5] Testing Docker Compose...
docker-compose -f docker-compose.unified.yml config >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose configuration invalid
    goto failed
)
echo ✅ Docker Compose configuration valid

echo.
echo ========================================
echo  ✅ BASIC VALIDATION PASSED
echo ========================================
echo.
echo 🚀 System appears ready for deployment!
echo.
echo Recommended next steps:
echo   1. Run: deploy_production.bat
echo   2. Monitor: check_system_health.bat
echo   3. Access: http://localhost
echo.
echo For comprehensive validation, install Python and re-run this script.
goto end

:failed
echo.
echo ========================================
echo  ❌ VALIDATION FAILED
echo ========================================
echo.
echo 🛠️ Fix the above errors before deployment
echo.
echo Common solutions:
echo   - Install Docker Desktop: https://www.docker.com/products/docker-desktop
echo   - Start Docker Desktop application
echo   - Ensure all project files are present
echo.

:end
pause