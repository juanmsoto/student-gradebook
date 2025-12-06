#!/bin/bash
# Script para configurar el entorno virtual e instalar dependencias

echo "🚀 Configurando Student Gradebook..."

# Verificar si el venv existe
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
fi

# Activar el entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Actualizar pip
echo "Actualizando pip..."
pip install --upgrade pip

# Instalar dependencias
echo "Instalando dependencias desde requirements.txt..."
pip install -r requirements.txt

echo ""
echo "Configuración completada!"
echo ""
echo "Para activar el entorno virtual manualmente, ejecuta:"
echo "  source venv/bin/activate"
echo ""
echo "Para ejecutar la aplicación:"
echo "  python main.py"
echo ""

