@echo off
echo Starting MikroBot Django Server...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install missing dependencies
echo Installing python-dotenv...
pip install python-dotenv

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file...
    echo SECRET_KEY=your-secret-key-here > .env
    echo DEBUG=True >> .env
    echo ALLOWED_HOSTS=localhost,127.0.0.1,testserver >> .env
)

REM Start Django server with WebSocket support
echo.
echo Starting Django WebSocket server on port 8000...
echo Open browser to: http://127.0.0.1:8000
echo.

daphne -p 8000 mikrobot_mcp.asgi:application

pause
