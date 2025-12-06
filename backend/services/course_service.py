"""
Servicio para manejo de cursos
"""
import logging
from backend.repositories.course_repository import CourseRepository
from backend.utils.validators import sanitize_input
from backend.services.user_service import ServiceResult

logger = logging.getLogger(__name__)

class CourseService:
    """Servicio para operaciones de cursos"""
    
    def __init__(self, course_repository=None):
        self.course_repository = course_repository or CourseRepository()
    
    def add_course(self, course_id, course_name, instructor):
        """Agrega un nuevo curso"""
        if not course_id or not course_name or not instructor:
            return ServiceResult(success=False, errors=["All fields are required"])
        
        course_id = sanitize_input(course_id).upper()
        course_name = sanitize_input(course_name).title()
        instructor = sanitize_input(instructor).title()
        
        if self.course_repository.exists(course_id):
            return ServiceResult(success=False, errors=["Course already exists"])
        
        try:
            if self.course_repository.create(course_id, course_name, instructor):
                logger.info(f"Course added: {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to add course"])
        except Exception as e:
            logger.error(f"Error adding course: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def get_course(self, course_id):
        """Obtiene un curso por ID"""
        course = self.course_repository.find_by_id(course_id)
        if not course:
            return ServiceResult(success=False, errors=["Course not found"])
        return ServiceResult(success=True, data=course)
    
    def get_all_courses(self):
        """Obtiene todos los cursos"""
        courses = self.course_repository.get_all()
        return ServiceResult(success=True, data=courses)
    
    def get_all_courses_dict(self):
        """Obtiene todos los cursos como diccionario"""
        courses_dict = self.course_repository.get_all_dict()
        return ServiceResult(success=True, data=courses_dict)
    
    def update_course(self, course_id, course_name=None, instructor=None):
        """Actualiza un curso"""
        if not course_id:
            return ServiceResult(success=False, errors=["Course ID is required"])
        
        if not self.course_repository.exists(course_id):
            return ServiceResult(success=False, errors=["Course not found"])
        
        course_name = sanitize_input(course_name).title() if course_name else None
        instructor = sanitize_input(instructor).title() if instructor else None
        
        try:
            if self.course_repository.update(course_id, course_name, instructor):
                logger.info(f"Course updated: {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["No changes to update"])
        except Exception as e:
            logger.error(f"Error updating course: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def delete_course(self, course_id):
        """Elimina un curso"""
        if not self.course_repository.exists(course_id):
            return ServiceResult(success=False, errors=["Course not found"])
        
        try:
            if self.course_repository.delete(course_id):
                logger.info(f"Course deleted: {course_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to delete course"])
        except Exception as e:
            logger.error(f"Error deleting course: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def course_exists(self, course_id):
        """Verifica si un curso existe"""
        return self.course_repository.exists(course_id)

