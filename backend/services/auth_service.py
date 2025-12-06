"""
Servicio de autenticación
"""
import logging
from backend.repositories.user_repository import UserRepository
from backend.utils.password import check_password
from backend.utils.exceptions import AuthenticationError
from config.settings import ADMIN_USER_ID

logger = logging.getLogger(__name__)

class AuthResult:
    """Resultado de autenticación"""
    def __init__(self, success, user=None, error=None):
        self.success = success
        self.user = user
        self.error = error

class AuthService:
    """Servicio para autenticación de usuarios"""
    
    def __init__(self, user_repository=None, user_data_repository=None):
        self.user_repository = user_repository or UserRepository()
        self.user_data_repository = user_data_repository
    
    def authenticate(self, user_id, password):
        """Autentica un usuario"""
        logger.info(f"Authentication attempt for user: {user_id}")
        
        user = self.user_repository.find_by_id(user_id)
        if not user:
            logger.warning(f"Failed authentication: User {user_id} not found")
            return AuthResult(success=False, error="User does not exist")
        
        if not check_password(password, user['password']):
            logger.warning(f"Failed authentication: Incorrect password for user {user_id}")
            return AuthResult(success=False, error="Incorrect password")
        
        # Obtener datos adicionales del usuario
        user_data = None
        if self.user_data_repository:
            user_data = self.user_data_repository.find_by_id(user_id)
        
        logger.info(f"Successful authentication for user: {user_id}")
        return AuthResult(success=True, user={
            'id': user_id,
            'data': user_data
        })
    
    def is_admin(self, user_id):
        """Verifica si un usuario es administrador"""
        return str(user_id) == ADMIN_USER_ID

