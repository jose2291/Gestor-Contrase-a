from database.connection import get_connection


def registrar_auditoria(tabla, registro_id, accion, usuario_id, anteriores=None, nuevos=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Auditoria
        (TablaAfectada, RegistroId, Accion, UsuarioId, ValoresAnteriores, ValoresNuevos)
        VALUES (?, ?, ?, ?, ?, ?)
    """, tabla, registro_id, accion, usuario_id, str(anteriores), str(nuevos))

    conn.commit()
    conn.close()


def listar_auditoria():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT A.Id, U.Username, A.TablaAfectada, A.Accion, A.Fecha,
               A.ValoresAnteriores, A.ValoresNuevos
        FROM Auditoria A
        INNER JOIN Usuarios U ON A.UsuarioId = U.Id
        ORDER BY A.Fecha DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows