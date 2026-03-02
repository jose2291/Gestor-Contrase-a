from database.connection import get_connection
from utils.security import encrypt_password, decrypt_password
from services.audit_service import registrar_auditoria

import os
from openpyxl import Workbook
from datetime import datetime


# =========================
# AGREGAR PASSWORD
# =========================
def agregar_password(usuario_id, sitio, email, password):
    conn = get_connection()
    cursor = conn.cursor()

    password_encriptado = encrypt_password(password)

    cursor.execute("""
        INSERT INTO Passwords (UsuarioId, Sitio, Email, PasswordEncriptado)
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?)
    """, usuario_id, sitio, email, password_encriptado)

    registro_id = cursor.fetchone()[0]
    conn.commit()

    registrar_auditoria(
        tabla="Passwords",
        registro_id=registro_id,
        accion="INSERT",
        usuario_id=usuario_id,
        nuevos={"Sitio": sitio, "Email": email}
    )

    conn.close()


# =========================
# LISTAR ACTIVAS
# =========================
def listar_passwords(usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Id, Sitio, Email, PasswordEncriptado
        FROM Passwords
        WHERE UsuarioId = ? AND Eliminado = 0
    """, usuario_id)

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row[0],
            "sitio": row[1],
            "email": row[2],
            "password": decrypt_password(row[3])
        }
        for row in rows
    ]


# =========================
# ACTUALIZAR PASSWORD (CON HISTORIAL)
# =========================
def actualizar_password(id_password, usuario_id, sitio, email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Sitio, Email, PasswordEncriptado
        FROM Passwords
        WHERE Id = ?
    """, id_password)

    actual = cursor.fetchone()

    if not actual:
        conn.close()
        return

    # Guardar versión anterior
    cursor.execute("""
        INSERT INTO PasswordHistorial
        (PasswordId, Sitio, Email, PasswordEncriptado, ModificadoPor)
        VALUES (?, ?, ?, ?, ?)
    """, id_password, actual[0], actual[1], actual[2], usuario_id)

    nueva_password = encrypt_password(password)

    cursor.execute("""
        UPDATE Passwords
        SET Sitio = ?, Email = ?, PasswordEncriptado = ?
        WHERE Id = ?
    """, sitio, email, nueva_password, id_password)

    conn.commit()

    registrar_auditoria(
        tabla="Passwords",
        registro_id=id_password,
        accion="UPDATE",
        usuario_id=usuario_id,
        anteriores={"Sitio": actual[0], "Email": actual[1]},
        nuevos={"Sitio": sitio, "Email": email}
    )

    conn.close()


# =========================
# OBTENER HISTORIAL
# =========================
def obtener_historial(id_password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Sitio, Email, PasswordEncriptado, FechaModificacion
        FROM PasswordHistorial
        WHERE PasswordId = ?
        ORDER BY FechaModificacion DESC
    """, id_password)

    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "sitio": row[0],
            "email": row[1],
            "password": decrypt_password(row[2]),
            "fecha": row[3]
        }
        for row in rows
    ]


# =========================
# LISTAR ELIMINADAS
# =========================
def listar_eliminadas(usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Id, Sitio, Email
        FROM Passwords
        WHERE UsuarioId = ? AND Eliminado = 1
    """, usuario_id)

    rows = cursor.fetchall()
    conn.close()

    return rows


# =========================
# SOFT DELETE
# =========================
def eliminar_password(id_password, usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Passwords
        SET Eliminado = 1
        WHERE Id = ?
    """, id_password)

    conn.commit()

    registrar_auditoria(
        tabla="Passwords",
        registro_id=id_password,
        accion="SOFT_DELETE",
        usuario_id=usuario_id
    )

    conn.close()


# =========================
# RESTAURAR
# =========================
def restaurar_password(id_password, usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE Passwords
        SET Eliminado = 0
        WHERE Id = ?
    """, id_password)

    conn.commit()

    registrar_auditoria(
        tabla="Passwords",
        registro_id=id_password,
        accion="RESTORE",
        usuario_id=usuario_id
    )

    conn.close()


# =========================
# DELETE DEFINITIVO
# =========================
def eliminar_definitivo(id_password, usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM Passwords WHERE Id = ?", id_password)
    conn.commit()

    registrar_auditoria(
        tabla="Passwords",
        registro_id=id_password,
        accion="HARD_DELETE",
        usuario_id=usuario_id
    )

    conn.close()


# =========================
# EXPORTAR A EXCEL
# =========================
def exportar_passwords_excel(usuario_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Sitio, Email, PasswordEncriptado
        FROM Passwords
        WHERE UsuarioId = ? AND Eliminado = 0
    """, usuario_id)

    rows = cursor.fetchall()
    conn.close()

    if not os.path.exists("exports"):
        os.makedirs("exports")

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"exports/passwords_{fecha}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Contraseñas"

    ws.append(["Sitio", "Email", "Contraseña"])

    for row in rows:
        ws.append([
            row[0],
            row[1],
            decrypt_password(row[2])
        ])

    wb.save(nombre_archivo)

    return nombre_archivo

# =========================
# ESTADÍSTICAS DASHBOARD
# =========================
def obtener_estadisticas(usuario_id):
    conn = get_connection()
    cursor = conn.cursor()

    # Activas
    cursor.execute("""
        SELECT COUNT(*)
        FROM Passwords
        WHERE UsuarioId = ? AND Eliminado = 0
    """, usuario_id)
    activas = cursor.fetchone()[0]

    # Eliminadas
    cursor.execute("""
        SELECT COUNT(*)
        FROM Passwords
        WHERE UsuarioId = ? AND Eliminado = 1
    """, usuario_id)
    eliminadas = cursor.fetchone()[0]

    conn.close()

    return {
        "activas": activas,
        "eliminadas": eliminadas
    }