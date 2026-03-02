from database.connection import get_connection
from utils.security import hash_password


# ======================================
# LISTAR USUARIOS
# ======================================
def listar_usuarios():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Id, Username, Email, Rol, Activo, FechaCreacion
        FROM Usuarios
        ORDER BY Id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# ======================================
# CREAR USUARIO
# ======================================
def crear_usuario(username, email, password, rol):

    conn = get_connection()
    cursor = conn.cursor()

    # Validar email
    cursor.execute("SELECT Id FROM Usuarios WHERE Email = ?", email)
    if cursor.fetchone():
        conn.close()
        return "EMAIL_EXISTE"

    # Validar username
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
# CAMBIAR ESTADO
# ======================================
def cambiar_estado(usuario_id, nuevo_estado):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Usuarios
        SET Activo = ?
        WHERE Id = ?
    """, nuevo_estado, usuario_id)

    conn.commit()
    conn.close()


# ======================================
# RESETEAR PASSWORD
# ======================================
def resetear_password(usuario_id, nueva_password):

    conn = get_connection()
    cursor = conn.cursor()

    password_hash = hash_password(nueva_password)

    cursor.execute("""
        UPDATE Usuarios
        SET PasswordHash = ?
        WHERE Id = ?
    """, password_hash, usuario_id)

    conn.commit()
    conn.close()