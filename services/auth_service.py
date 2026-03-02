from database.connection import get_connection
from utils.security import hash_password, verify_password
import random
import datetime


# ======================================
# LOGIN POR EMAIL
# ======================================
def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Id, Username, Email, PasswordHash, Rol, Activo
        FROM Usuarios
        WHERE Email = ?
    """, email)

    row = cursor.fetchone()
    conn.close()

    if row:

        # Validar si está activo
        if row[5] == 0:
            return "INACTIVO"

        if verify_password(password, row[3]):
            return {
                "id": row[0],
                "username": row[1],
                "email": row[2],
                "rol": row[4]
            }

    return None


# ======================================
# REGISTRO DESDE LOGIN (USER por defecto)
# ======================================
def registrar_usuario(username, email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT Id FROM Usuarios WHERE Email = ?", email)
    if cursor.fetchone():
        conn.close()
        return "EMAIL_EXISTE"

    cursor.execute("SELECT Id FROM Usuarios WHERE Username = ?", username)
    if cursor.fetchone():
        conn.close()
        return "USERNAME_EXISTE"

    password_hash = hash_password(password)

    cursor.execute("""
        INSERT INTO Usuarios (Username, Email, PasswordHash, Rol, Activo)
        VALUES (?, ?, ?, 'USER', 1)
    """, username, email, password_hash)

    conn.commit()
    conn.close()

    return "OK"


# ======================================
# CREAR USUARIO DESDE PANEL ADMIN
# ======================================
def crear_usuario_admin(username, email, password, rol):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT Id FROM Usuarios WHERE Email = ?", email)
    if cursor.fetchone():
        conn.close()
        return "EMAIL_EXISTE"

    cursor.execute("SELECT Id FROM Usuarios WHERE Username = ?", username)
    if cursor.fetchone():
        conn.close()
        return "USERNAME_EXISTE"

    password_hash = hash_password(password)

    cursor.execute("""
        INSERT INTO Usuarios (Username, Email, PasswordHash, Rol, Activo)
        VALUES (?, ?, ?, ?, 1)
    """, username, email, password_hash, rol)

    conn.commit()
    conn.close()

    return "OK"


# ======================================
# GENERAR TOKEN DE RECUPERACIÓN
# ======================================
def generar_token_recuperacion(email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT Id FROM Usuarios WHERE Email = ?", email)
    row = cursor.fetchone()

    if not row:
        conn.close()
        return None

    token = str(random.randint(100000, 999999))
    expira = datetime.datetime.now() + datetime.timedelta(minutes=15)

    cursor.execute("""
        UPDATE Usuarios
        SET ResetToken = ?, ResetExpira = ?
        WHERE Email = ?
    """, token, expira, email)

    conn.commit()
    conn.close()

    return token


# ======================================
# CONFIRMAR TOKEN Y CAMBIAR CONTRASEÑA
# ======================================
def confirmar_reset_password(email, token, nueva_password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ResetToken, ResetExpira
        FROM Usuarios
        WHERE Email = ?
    """, email)

    row = cursor.fetchone()

    if not row:
        conn.close()
        return "NO_EXISTE"

    token_bd, expira = row

    if token_bd != token:
        conn.close()
        return "TOKEN_INVALIDO"

    if expira is None or datetime.datetime.now() > expira:
        conn.close()
        return "TOKEN_EXPIRADO"

    password_hash = hash_password(nueva_password)

    cursor.execute("""
        UPDATE Usuarios
        SET PasswordHash = ?, ResetToken = NULL, ResetExpira = NULL
        WHERE Email = ?
    """, password_hash, email)

    conn.commit()
    conn.close()

    return "OK"