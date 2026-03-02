import os
import bcrypt
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

# ======================================
# FERNET (para contraseñas del gestor)
# ======================================

SECRET_KEY = os.getenv("FERNET_KEY")

if not SECRET_KEY:
    raise ValueError("FERNET_KEY no está configurada en el archivo .env")

cipher = Fernet(SECRET_KEY.encode())


def encrypt_password(password: str) -> str:
    return cipher.encrypt(password.encode()).decode()


def decrypt_password(encrypted_password: str) -> str:
    return cipher.decrypt(encrypted_password.encode()).decode()


# ======================================
# BCRYPT (para usuarios)
# ======================================

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode(), salt).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())