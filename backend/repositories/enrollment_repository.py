"""
Repositorio para manejo de inscripciones
"""
import sqlite3
from collections import defaultdict
from backend.repositories.base_repository import BaseRepository

class EnrollmentRepository(BaseRepository):
    """Repositorio para operaciones de inscripciones"""
    
    def create(self, user_id, course_id, grade):
        """Crea una nueva inscripción"""
        with self._get_connection() as conn:
            try:
                conn.execute('''
                    INSERT INTO enrollments (id, course_id, grade)
                    VALUES (?, ?, ?)
                ''', (user_id, course_id.upper(), grade))
                return True
            except sqlite3.IntegrityError:
                return False
    
    def find_by_user_and_course(self, user_id, course_id):
        """Busca una inscripción específica"""
        with self._get_connection() as conn:
            cursor = conn.execute('''
                SELECT * FROM enrollments 
                WHERE id = ? AND course_id = ?
            ''', (user_id, course_id.upper()))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_by_user(self, user_id):
        """Obtiene todas las inscripciones de un usuario"""
        with self._get_connection() as conn:
            cursor = conn.execute('''
                SELECT * FROM enrollments 
                WHERE id = ?
                ORDER BY CAST(SUBSTR(course_id, -1) AS INTEGER)
            ''', (user_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_by_user_grouped_by_semester(self, user_id, semester='all'):
        """Obtiene inscripciones agrupadas por semestre"""
        enrollments = self.get_by_user(user_id)
        result = defaultdict(dict)
        
        for enrollment in enrollments:
            course_id = enrollment['course_id']
            semester_number = int(course_id[-1])
            
            if semester.lower() == 'all' or semester_number == int(semester):
                result[semester_number][course_id] = enrollment['grade']
        
        return dict(result)
    
    def get_available_semesters(self, user_id):
        """Obtiene los semestres disponibles para un usuario"""
        enrollments = self.get_by_user(user_id)
        semesters = set()
        for enrollment in enrollments:
            course_id = enrollment['course_id']
            semester_number = int(course_id[-1])
            semesters.add(semester_number)
        return sorted(list(semesters))
    
    def update(self, user_id, course_id, grade):
        """Actualiza la calificación de una inscripción"""
        with self._get_connection() as conn:
            cursor = conn.execute('''
                UPDATE enrollments 
                SET grade = ? 
                WHERE id = ? AND course_id = ?
            ''', (grade, user_id, course_id.upper()))
            return cursor.rowcount > 0
    
    def delete(self, user_id, course_id):
        """Elimina una inscripción"""
        with self._get_connection() as conn:
            cursor = conn.execute('''
                DELETE FROM enrollments 
                WHERE id = ? AND course_id = ?
            ''', (user_id, course_id.upper()))
            return cursor.rowcount > 0
    
    def exists(self, user_id, course_id):
        """Verifica si existe una inscripción"""
        return self.find_by_user_and_course(user_id, course_id) is not None
    
    def delete_by_user(self, user_id):
        """Elimina todas las inscripciones de un usuario"""
        with self._get_connection() as conn:
            cursor = conn.execute('DELETE FROM enrollments WHERE id = ?', (user_id,))
            return cursor.rowcount > 0

