"""
Utilidades de validación
"""
import re
from config.settings import VALID_MAJORS, VALID_GRADES

def validate_email(email):
    """Valida formato de email"""
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_student_id(student_id):
    """Valida formato de ID de estudiante (solo números)"""
    if not student_id:
        return False
    return student_id.isdigit()

def validate_major(major):
    """Valida que el major sea válido"""
    return major in VALID_MAJORS

def validate_grade(grade):
    """Valida que la calificación sea válida"""
    return grade in VALID_GRADES

def validate_password(password):
    """Valida contraseña (mínimo 4 caracteres, sin espacios)"""
    if not password:
        return False
    if len(password) < 4:
        return False
    return ' ' not in password

def sanitize_input(text):
    """Sanitiza input del usuario"""
    if not text:
        return ''
    return text.strip()

