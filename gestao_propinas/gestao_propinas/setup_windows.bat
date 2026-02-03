@echo off
title Sistema de Gestão de Propinas - Setup Windows
color 0A
cls

echo ========================================
echo    SISTEMA DE GESTÃO DE PROPINAS
echo         SETUP PARA WINDOWS
echo ========================================
echo.

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo.
    echo Baixe e instale o Python 3.8+:
    echo https://www.python.org/downloads/
    echo.
    echo Marque a opção "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

python --version
echo ✅ Python encontrado
echo.

echo Verificando XAMPP/MySQL...
timeout /t 2 /nobreak >nul

echo Executando setup...
python setup_database_fastapi.py

if errorlevel 1 (
    echo.
    echo ❌ Erro no setup!
    echo.
    echo Soluqoes manuais:
    echo 1. Verifique se XAMPP esta aberto
    echo 2. MySQL deve estar em execuqao (icone verde)
    echo 3. Tente: mysql -u root -p
    echo    (pressione Enter se nao tiver senha)
    echo.
    pause
    exit /b 1
)

echo.
echo ✅ Setup concluido!
echo.
echo Execute o sistema:
echo   python start.py
echo.
echo Acesse: http://localhost:8000
echo Login: admin / admin123
echo.
pause