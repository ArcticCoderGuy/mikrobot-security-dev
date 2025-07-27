@echo off
echo Stopping any existing Kafka Bridge...
taskkill /F /IM python.exe 2>nul
timeout /t 2 >nul

echo Starting U-Cell 2 Kafka Bridge with Bitcoin support...
cd /d "C:\Users\HP\Desktop\mikrobot-security-dev"
start /MIN "Kafka-Bridge" python kafka_bridge.py

echo Waiting for bridge to start...
timeout /t 5 >nul

echo Testing bridge...
python quick_bitcoin_test.py