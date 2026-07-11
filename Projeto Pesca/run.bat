@echo off
:: Checa se tem permissão de Administrador
net session >nul 2>&1
if %errorLevel% == 0 (
    goto run
) else (
    echo Solicitando privilegios de Administrador para o Bloqueio de Teclado funcionar...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:run
cd /d "%~dp0"
call venv312\Scripts\activate.bat
python main.py
pause
