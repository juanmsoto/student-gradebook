"""
Excepciones personalizadas
"""

class DataAccessError(Exception):
    """Error al acceder a los datos"""
    pass

class ValidationError(Exception):
    """Error de validación"""
    pass

class AuthenticationError(Exception):
    """Error de autenticación"""
    pass

class NotFoundError(Exception):
    """Recurso no encontrado"""
    pass

