"""
Repositorio para manejo de usuarios
"""
import sqlite3
from backend.repositories.base_repository import BaseRepository

class UserRepository(BaseRepository):
    """Repositorio para operaciones de usuarios"""
    
    def __init__(self, db_path=None):
        super().__init__(db_path)
        self._init_database()
    
    def create(self, user_id, password_hash):
        """Crea un nuevo usuario"""
        with self._get_connection() as conn:
            try:
                conn.execute(
                    'INSERT INTO users (id, password) VALUES (?, ?)',
                    (user_id, password_hash)
                )
                return True
            except sqlite3.IntegrityError:
                return False
    
    def find_by_id(self, user_id):
        """Busca un usuario por ID"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                'SELECT * FROM users WHERE id = ?',
                (user_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_password(self, user_id, new_password_hash):
        """Actualiza la contraseña de un usuario"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                'UPDATE users SET password = ? WHERE id = ?',
                (new_password_hash, user_id)
            )
            return cursor.rowcount > 0
    
    def delete(self, user_id):
        """Elimina un usuario (CASCADE elimina también user_data y enrollments)"""
        with self._get_connection() as conn:
            cursor = conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
            return cursor.rowcount > 0
    
    def exists(self, user_id):
        """Verifica si un usuario existe"""
        return self.find_by_id(user_id) is not None

