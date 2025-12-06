@echo off
REM Script para configurar el entorno virtual e instalar dependencias (Windows)

echo Configurando Student Gradebook...

REM Verificar si el venv existe
if not exist "venv" (
    echo Creando entorno virtual...
    python -m venv venv
)

REM Activar el entorno virtual
echo Activando entorno virtual...
call venv\Scripts\activate.bat

REM Actualizar pip
echo Actualizando pip...
python -m pip install --upgrade pip

REM Instalar dependencias
echo Instalando dependencias desde requirements.txt...
pip install -r requirements.txt

echo.
echo Configuración completada!
echo.
echo Para activar el entorno virtual manualmente, ejecuta:
echo   venv\Scripts\activate
echo.
echo Para ejecutar la aplicación:
echo   python main.py
echo.

pause

