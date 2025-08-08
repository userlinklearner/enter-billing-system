@echo off
echo ========================================
echo    ENTER BILLING - FINANCE TOOL
echo ========================================
echo.
echo Iniciando aplicacao...
echo.
echo Aguarde alguns segundos...
echo.
echo Quando abrir no navegador, voce pode:
echo 1. Arrastar o arquivo Excel
echo 2. Selecionar o mes
echo 3. Clicar em PROCESSAR BILLING
echo.
echo ========================================

streamlit run simple_web.py --server.port 8501 --server.headless true

pause
