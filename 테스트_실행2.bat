@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo 필수 프로그램을 확인하고 실행 준비 중입니다. 잠시만 기다려 주세요...
python -m pip install streamlit pandas openpyxl plotly --quiet
start /b python -m streamlit run app2.py --server.port 8510 --server.headless true
timeout /t 4 /nobreak > nul
start "" "http://127.0.0.1:8510"
pause
