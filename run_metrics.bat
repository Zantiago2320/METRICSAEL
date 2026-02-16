@echo off
REM Script para ejecutar GitHub Copilot Metrics Collector en Windows

setlocal enabledelayedexpansion

REM Colores para consola
cls
color 0A

echo.
echo ========================================================
echo  GitHub Copilot Metrics Collector
echo ========================================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo ERROR: Python no está instalado o no está en el PATH
    echo.
    echo Installa Python desde: https://www.python.org/downloads/
    echo Asegúrate de marcar "Add Python to PATH" durante la instalación
    echo.
    pause
    exit /b 1
)

echo ✓ Python detectado
echo.

REM Verificar si el archivo .env existe
if not exist .env (
    echo WARNING: Archivo .env no encontrado
    echo.
    if exist .env.example (
        echo Creando .env desde .env.example...
        copy .env.example .env
        echo ⚠️  IMPORTANTE: Edita .env y completa los valores antes de ejecutar
        echo.
    ) else (
        echo ERROR: No se encontró .env.example
        pause
        exit /b 1
    )
)

echo Instalando/Actualizando dependencias...
pip install -q -r requirements.txt
if errorlevel 1 (
    color 0C
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)
echo ✓ Dependencias instaladas
echo.

REM Configurar variables de entorno desde .env
echo Cargando configuración desde .env...
for /f "tokens=1,2 delims==" %%A in (.env) do (
    if not "%%A"=="" (
        if not "%%A:~0,1%"=="#" (
            set "%%A=%%B"
            echo ✓ %%A configurada
        )
    )
)
echo.

REM Validar variables requeridas
if not defined GITHUB_TOKEN (
    color 0C
    echo ERROR: GITHUB_TOKEN no está configurada
    pause
    exit /b 1
)

if not defined GITHUB_ORG (
    color 0C
    echo ERROR: GITHUB_ORG no está configurada
    pause
    exit /b 1
)

color 0A
echo ========================================================
echo  Iniciando recopilación de métricas...
echo ========================================================
echo Organización: !GITHUB_ORG!
echo Timestamp: %date% %time%
echo.

REM Ejecutar el script principal
python copilot_metrics.py

REM Verificar resultado
if errorlevel 1 (
    color 0C
    echo.
    echo ERROR: La recopilación de métricas falló
    echo Revisa metrics_script.log para más detalles
) else (
    color 0A
    echo.
    echo ========================================================
    echo  ✓ Proceso completado exitosamente
    echo ========================================================
    if exist copilot_metrics.csv (
        echo.
        for /f %%A in ('python -c "import csv; print(sum(1 for row in csv.reader(open('copilot_metrics.csv'))))"') do set "LINES=%%A"
        echo Archivo generado: copilot_metrics.csv
        echo Total de registros: !LINES!
        echo.
    )
)

echo.
echo Presiona cualquier tecla para salir...
pause >nul

endlocal
