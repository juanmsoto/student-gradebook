"""
Servicio para manejo de usuarios
"""
import logging
from backend.repositories.user_repository import UserRepository
from backend.repositories.user_data_repository import UserDataRepository
from backend.utils.password import hash_password
from backend.utils.validators import (
    validate_student_id, validate_email, validate_major, validate_password
)
from backend.utils.exceptions import ValidationError

logger = logging.getLogger(__name__)

class ServiceResult:
    """Resultado de operación de servicio"""
    def __init__(self, success, errors=None, data=None):
        self.success = success
        self.errors = errors or []
        self.data = data

class UserService:
    """Servicio para operaciones de usuarios"""
    
    def __init__(self, user_repository=None, user_data_repository=None):
        self.user_repository = user_repository or UserRepository()
        self.user_data_repository = user_data_repository or UserDataRepository()
    
    def register_student(self, user_id, password, name, lastname, major, email):
        """Registra un nuevo estudiante"""
        errors = []
        
        # Validaciones
        if not validate_student_id(user_id):
            errors.append("Invalid student ID format")
        
        if not validate_password(password):
            errors.append("Password must be at least 4 characters and contain no spaces")
        
        if not validate_email(email):
            errors.append("Invalid email format")
        
        if not validate_major(major):
            errors.append(f"Major must be one of: {', '.join(['Electromechanical', 'Civil', 'Information', 'Industrial'])}")
        
        if errors:
            return ServiceResult(success=False, errors=errors)
        
        # Verificar si el usuario ya existe
        if self.user_repository.exists(user_id):
            return ServiceResult(success=False, errors=["Student already registered"])
        
        try:
            # Crear usuario con contraseña hasheada
            password_hash = hash_password(password)
            if not self.user_repository.create(user_id, password_hash):
                return ServiceResult(success=False, errors=["Failed to create user"])
            
            # Crear datos del usuario
            if not self.user_data_repository.create(
                user_id, name.lower().strip(), lastname.lower().strip(),
                major.lower(), email.lower()
            ):
                # Si falla, eliminar el usuario creado
                self.user_repository.delete(user_id)
                return ServiceResult(success=False, errors=["Failed to create user data"])
            
            logger.info(f"Student registered successfully: {user_id}")
            return ServiceResult(success=True)
        except Exception as e:
            logger.error(f"Error registering student: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def change_password(self, user_id, current_password, new_password):
        """Cambia la contraseña de un usuario"""
        if not validate_password(new_password):
            return ServiceResult(success=False, errors=["Invalid new password"])
        
        user = self.user_repository.find_by_id(user_id)
        if not user:
            return ServiceResult(success=False, errors=["User not found"])
        
        from backend.utils.password import check_password
        if not check_password(current_password, user['password']):
            return ServiceResult(success=False, errors=["Current password is incorrect"])
        
        try:
            new_password_hash = hash_password(new_password)
            if self.user_repository.update_password(user_id, new_password_hash):
                logger.info(f"Password changed for user: {user_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to update password"])
        except Exception as e:
            logger.error(f"Error changing password: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def get_user_data(self, user_id):
        """Obtiene los datos de un usuario"""
        user_data = self.user_data_repository.find_by_id(user_id)
        if not user_data:
            return ServiceResult(success=False, errors=["User data not found"])
        return ServiceResult(success=True, data=user_data)
    
    def update_user_data(self, user_id, name=None, lastname=None, major=None, email=None):
        """Actualiza los datos de un usuario"""
        errors = []
        
        if email and not validate_email(email):
            errors.append("Invalid email format")
        
        if major and not validate_major(major):
            errors.append("Invalid major")
        
        if errors:
            return ServiceResult(success=False, errors=errors)
        
        try:
            if self.user_data_repository.update(user_id, name, lastname, major, email):
                logger.info(f"User data updated for: {user_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["Failed to update user data"])
        except Exception as e:
            logger.error(f"Error updating user data: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def delete_user(self, user_id):
        """Elimina un usuario y todos sus datos"""
        try:
            if self.user_repository.delete(user_id):
                logger.info(f"User deleted: {user_id}")
                return ServiceResult(success=True)
            return ServiceResult(success=False, errors=["User not found"])
        except Exception as e:
            logger.error(f"Error deleting user: {str(e)}")
            return ServiceResult(success=False, errors=[str(e)])
    
    def user_exists(self, user_id):
        """Verifica si un usuario existe"""
        return self.user_repository.exists(user_id)

