"""
Repositorio para manejo de cursos
"""
import sqlite3
from backend.repositories.base_repository import BaseRepository

class CourseRepository(BaseRepository):
    """Repositorio para operaciones de cursos"""
    
    def create(self, course_id, course_name, instructor):
        """Crea un nuevo curso"""
        with self._get_connection() as conn:
            try:
                conn.execute('''
                    INSERT INTO courses (course_id, course_name, instructor)
                    VALUES (?, ?, ?)
                ''', (course_id.upper(), course_name, instructor))
                return True
            except sqlite3.IntegrityError:
                return False
    
    def find_by_id(self, course_id):
        """Busca un curso por ID"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                'SELECT * FROM courses WHERE course_id = ?',
                (course_id.upper(),)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all(self):
        """Obtiene todos los cursos ordenados por semestre"""
        with self._get_connection() as conn:
            cursor = conn.execute('''
                SELECT * FROM courses 
                ORDER BY CAST(SUBSTR(course_id, -1) AS INTEGER)
            ''')
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_dict(self):
        """Obtiene todos los cursos como diccionario {course_id: course_name}"""
        courses = self.get_all()
        return {course['course_id']: course['course_name'] for course in courses}
    
    def update(self, course_id, course_name=None, instructor=None):
        """Actualiza un curso"""
        updates = []
        values = []
        
        if course_name:
            updates.append('course_name = ?')
            values.append(course_name)
        if instructor:
            updates.append('instructor = ?')
            values.append(instructor)
        
        if not updates:
            return False
        
        values.append(course_id.upper())
        query = f'UPDATE courses SET {", ".join(updates)} WHERE course_id = ?'
        
        with self._get_connection() as conn:
            cursor = conn.execute(query, values)
            return cursor.rowcount > 0
    
    def delete(self, course_id):
        """Elimina un curso (CASCADE elimina enrollments)"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                'DELETE FROM courses WHERE course_id = ?',
                (course_id.upper(),)
            )
            return cursor.rowcount > 0
    
    def exists(self, course_id):
        """Verifica si un curso existe"""
        return self.find_by_id(course_id) is not None

