"""
Repositorio base con funcionalidades comunes
"""
import sqlite3
from contextlib import contextmanager
from config.settings import DB_PATH
from backend.utils.exceptions import DataAccessError

class BaseRepository:
    """Repositorio base con conexión a base de datos"""
    
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
    
    @contextmanager
    def _get_connection(self):
        """Context manager para obtener conexión a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise DataAccessError(f"Database error: {str(e)}")
        finally:
            conn.close()
    
    def _init_database(self):
        """Inicializa las tablas de la base de datos"""
        with self._get_connection() as conn:
            # Tabla de usuarios (credenciales)
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    password TEXT NOT NULL
                )
            ''')
            
            # Tabla de datos de usuarios
            conn.execute('''
                CREATE TABLE IF NOT EXISTS user_data (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    lastname TEXT NOT NULL,
                    major TEXT NOT NULL,
                    email TEXT NOT NULL,
                    FOREIGN KEY (id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            # Tabla de cursos
            conn.execute('''
                CREATE TABLE IF NOT EXISTS courses (
                    course_id TEXT PRIMARY KEY,
                    course_name TEXT NOT NULL,
                    instructor TEXT NOT NULL
                )
            ''')
            
            # Tabla de inscripciones
            conn.execute('''
                CREATE TABLE IF NOT EXISTS enrollments (
                    id TEXT NOT NULL,
                    course_id TEXT NOT NULL,
                    grade TEXT NOT NULL,
                    PRIMARY KEY (id, course_id),
                    FOREIGN KEY (id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
                )
            ''')
            
            # Índices para mejorar rendimiento
            conn.execute('CREATE INDEX IF NOT EXISTS idx_enrollments_id ON enrollments(id)')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_enrollments_course ON enrollments(course_id)')

