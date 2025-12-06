"""
Configuración de logging
"""
import logging
import sys
from pathlib import Path
from config.settings import LOGS_DIR

def setup_logging():
    """Configura el sistema de logging"""
    # Crear directorio de logs si no existe
    LOGS_DIR.mkdir(exist_ok=True)
    
    # Configurar formato
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configurar logging básico
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(LOGS_DIR / 'app.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Logger específico para seguridad
    security_logger = logging.getLogger('security')
    security_handler = logging.FileHandler(LOGS_DIR / 'security.log')
    security_handler.setFormatter(logging.Formatter(log_format, date_format))
    security_logger.addHandler(security_handler)
    security_logger.setLevel(logging.WARNING)
    
    return logging.getLogger(__name__)

