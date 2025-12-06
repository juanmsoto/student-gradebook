"""
Punto de entrada principal de la aplicación Student Gradebook
"""
import os
import sys
from pathlib import Path
from tkinter import Tk

# Agregar el directorio raíz al path
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from config.logging_config import setup_logging
from config.settings import DB_PATH, CSV_USERS
from backend.migration.csv_to_sqlite import migrate_csv_to_sqlite
from GUI import StudentGradebook
from config.settings import ICON_PATH, LOGO_PATH

def check_and_migrate():
    """Verifica si existe la base de datos, si no, migra desde CSV"""
    if not DB_PATH.exists() and CSV_USERS.exists():
        logger = setup_logging()
        logger.info("Database not found. Migrating from CSV files...")
        try:
            migrate_csv_to_sqlite()
            logger.info("Migration completed successfully!")
        except Exception as e:
            logger.error(f"Migration failed: {str(e)}")
            print(f"Error during migration: {str(e)}")
            print("The application will continue, but you may need to run the migration manually.")

def main():
    """Función principal"""
    # Configurar logging
    logger = setup_logging()
    logger.info("Starting Student Gradebook application...")
    
    # Verificar y migrar datos si es necesario
    check_and_migrate()
    
    # Crear y ejecutar la aplicación
    root = Tk()
    app = StudentGradebook(root, str(ICON_PATH), str(LOGO_PATH))
    root.mainloop()
    
    logger.info("Application closed.")

if __name__ == "__main__":
    main()

