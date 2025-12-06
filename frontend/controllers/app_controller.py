"""
Controlador principal de la aplicación
"""
from backend.services.auth_service import AuthService
from backend.services.user_service import UserService
from backend.services.course_service import CourseService
from backend.services.enrollment_service import EnrollmentService
from backend.repositories.user_repository import UserRepository
from backend.repositories.user_data_repository import UserDataRepository
from backend.repositories.course_repository import CourseRepository
from backend.repositories.enrollment_repository import EnrollmentRepository

class AppController:
    """Controlador principal que coordina todos los servicios"""
    
    def __init__(self):
        # Inicializar repositorios
        self.user_repo = UserRepository()
        self.user_data_repo = UserDataRepository()
        self.course_repo = CourseRepository()
        self.enrollment_repo = EnrollmentRepository()
        
        # Inicializar servicios
        self.auth_service = AuthService(self.user_repo, self.user_data_repo)
        self.user_service = UserService(self.user_repo, self.user_data_repo)
        self.course_service = CourseService(self.course_repo)
        self.enrollment_service = EnrollmentService(self.enrollment_repo, self.course_repo)
        
        # Usuario actual
        self.current_user = None

