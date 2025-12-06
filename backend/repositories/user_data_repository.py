"""
Repositorio para datos de usuarios
"""
import sqlite3
from backend.repositories.base_repository import BaseRepository

class UserDataRepository(BaseRepository):
    """Repositorio para datos adicionales de usuarios"""
    
    def create(self, user_id, name, lastname, major, email):
        """Crea datos de usuario"""
        with self._get_connection() as conn:
            try:
                conn.execute('''
                    INSERT INTO user_data (id, name, lastname, major, email)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, name, lastname, major, email))
                return True
            except sqlite3.IntegrityError:
                return False
    
    def find_by_id(self, user_id):
        """Busca datos de usuario por ID"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                'SELECT * FROM user_data WHERE id = ?',
                (user_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update(self, user_id, name=None, lastname=None, major=None, email=None):
        """Actualiza datos de usuario (solo campos proporcionados)"""
        updates = []
        values = []
        
        if name is not None:
            updates.append('name = ?')
            values.append(name)
        if lastname is not None:
            updates.append('lastname = ?')
            values.append(lastname)
        if major is not None:
            updates.append('major = ?')
            values.append(major)
        if email is not None:
            updates.append('email = ?')
            values.append(email)
        
        if not updates:
            return False
        
        values.append(user_id)
        query = f'UPDATE user_data SET {", ".join(updates)} WHERE id = ?'
        
        with self._get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.rowcount > 0
    
    def get_all(self):
        """Obtiene todos los usuarios"""
        with self._get_connection() as conn:
            cursor = conn.execute('SELECT * FROM user_data')
            return [dict(row) for row in cursor.fetchall()]

