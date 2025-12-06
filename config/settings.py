"""
Configuración centralizada de la aplicación
"""
import os
from pathlib import Path

# Directorios base
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
IMAGES_DIR = BASE_DIR / 'images'
LOGS_DIR = BASE_DIR / 'logs'

# Crear directorios si no existen
DATA_DIR.mkdir(exist_ok=True)
IMAGES_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Base de datos
DB_PATH = DATA_DIR / 'gradebook.db'

# Archivos CSV (para migración)
CSV_USERS = DATA_DIR / 'users.csv'
CSV_USERS_DATA = DATA_DIR / 'users_data.csv'
CSV_COURSES = DATA_DIR / 'courses.csv'
CSV_ENROLLMENTS = DATA_DIR / 'enrollments.csv'

# Configuración de la aplicación
ADMIN_USER_ID = os.getenv('ADMIN_USER_ID', '01010100')
VALID_MAJORS = ('Electromechanical', 'Civil', 'Information', 'Industrial')
VALID_GRADES = ('1', '2', '2.7', '3', '3.7', '4', '5')

# Configuración de UI
WINDOW_SIZE = (1280, 720)
FONT_FAMILY = "Microsoft JhengHei UI"
COLORS = {
    'background': '#d8d8d8',
    'header': '#bfbfbf',
    'error': 'red',
    'success': 'green'
}

# Rutas de imágenes
LOGO_PATH = IMAGES_DIR / 'uptplogo.png'
ICON_PATH = IMAGES_DIR / 'logo.ico'
HOMEPAGE_LOGO_PATH = IMAGES_DIR / 'logo_homepage.png'
GPA_PLOT_PATH = IMAGES_DIR / 'gpa_by_semester.png'

