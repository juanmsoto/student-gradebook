"""
Servicio para manejo de inscripciones
"""
import logging
from backend.repositories.enrollment_repository import EnrollmentRepository
from backend.repositories.course_repository import CourseRepository
from backend.utils.validators import validate_grade
from backend.services.user_service import ServiceResult

logger = logging.getLogger(__name__)

class EnrollmentService:
    """Servicio para operaciones de inscripciones"""
    
    def __init__(self, enrollment_repository=None, course_repository=None):
        self.enrollment_repository = enrollment_repository or EnrollmentRepository()
        self.course_repository = course_repository or CourseRepository()
    
    def add_enrollment(self, user_id, course_id, grade):
        """Agrega una nueva inscripción"""
        if not validate_grade(grade):
            return ServiceResult(success=False, errors=["Invalid grade"])
        
        if not self.course_repository.exists(course_id):
            return ServiceResult(success=False, errors=["Course does not exist"])
        
        if self.enrollment_repository.exists(user_id, course_id):
            return ServiceResult(success=False, errors=["Enrollment already exists"])
        
        try:
            if self.enrollment_repository.create(user_id, course_id, grade):
                logger.info(f"Enrollment added: {user_id} - {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to add enrollment"])
        except Exception as e:
            logger.error(f"Error adding enrollment: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def update_enrollment(self, user_id, course_id, grade):
        """Actualiza una inscripción"""
        if not validate_grade(grade):
            return ServiceResult(success=False, errors=["Invalid grade"])
        
        if not self.enrollment_repository.exists(user_id, course_id):
            return ServiceResult(success=False, errors=["Enrollment does not exist"])
        
        try:
            if self.enrollment_repository.update(user_id, course_id, grade):
                logger.info(f"Enrollment updated: {user_id} - {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to update enrollment"])
        except Exception as e:
            logger.error(f"Error updating enrollment: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def delete_enrollment(self, user_id, course_id):
        """Elimina una inscripción"""
        if not self.enrollment_repository.exists(user_id, course_id):
            return ServiceResult(success=False, errors=["Enrollment does not exist"])
        
        try:
            if self.enrollment_repository.delete(user_id, course_id):
                logger.info(f"Enrollment deleted: {user_id} - {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to delete enrollment"])
        except Exception as e:
            logger.error(f"Error deleting enrollment: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def get_user_enrollments(self, user_id, semester='all'):
        """Obtiene las inscripciones de un usuario agrupadas por semestre"""
        try:
            enrollments = self.enrollment_repository.get_by_user_grouped_by_semester(
                user_id, semester
            )
            return ServiceResult(success=True, data=enrollments)
        except Exception as e:
            logger.error(f"Error getting enrollments: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def get_available_semesters(self, user_id):
        """Obtiene los semestres disponibles para un usuario"""
        try:
            semesters = self.enrollment_repository.get_available_semesters(user_id)
            return ServiceResult(success=True, data=semesters)
        except Exception as e:
            logger.error(f"Error getting semesters: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def enrollment_exists(self, user_id, course_id):
        """Verifica si existe una inscripción"""
        return self.enrollment_repository.exists(user_id, course_id)

