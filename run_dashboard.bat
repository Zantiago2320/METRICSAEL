@echo off
REM Script para ejecutar el Dashboard de Métricas de GitHub Copilot
REM Requiere que el entorno virtual esté activado

setlocal enabledelayedexpansion

cls
color 0A

echo.
echo ========================================================
echo  Dashboard - GitHub Copilot Metrics
echo ========================================================
echo.

REM Verificar si Python está disponible
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo ERROR: Python no está instalado o no está en el PATH
    pause
    exit /b 1
)

echo ✓ Entorno detectado
echo.

REM Verificar si el archivo data/copilot_metrics.csv existe
if not exist "data\copilot_metrics.csv" (
    color 0C
    echo ERROR: Archivo de datos no encontrado
    echo.
    echo Por favor ejecuta primero:
    echo   python copilot_metrics.py
    echo.
    pause
    exit /b 1
)

echo ✓ Datos encontrados
echo.

color 0A
echo ========================================================
echo  Iniciando Dashboard...
echo ========================================================
echo.
echo 🌐 Abriendo en navegador (generalmente http://localhost:8501)
echo.
echo Presiona CTRL+C para detener el servidor
echo.

REM Ejecutar Streamlit
python -m streamlit run app.py

endlocal
