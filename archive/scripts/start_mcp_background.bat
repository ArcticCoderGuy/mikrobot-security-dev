@echo off
echo Starting U-Cell 3 MCP Agent in background...
cd /d "C:\Users\HP\Desktop\mikrobot-security-dev"
start /MIN "MCP-Agent" python mcp_agent.py
echo U-Cell 3 started in minimized window
timeout /t 2 >nul