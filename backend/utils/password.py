"""
Utilidades para manejo de contraseñas
"""
import bcrypt

def hash_password(password):
    """Genera hash de contraseña usando bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('latin1')

def check_password(password, hashed):
    """Verifica si la contraseña coincide con el hash"""
    try:
        hashed_bytes = hashed.encode('latin1')
        return bcrypt.checkpw(password.encode('utf-8'), hashed_bytes)
    except Exception:
        return False

