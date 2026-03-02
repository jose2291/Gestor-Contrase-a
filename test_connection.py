from database.connection import get_connection

try:
    conn = get_connection()
    print("✅ Conexión exitosa con Windows Authentication")
    conn.close()
except Exception as e:
    print("Error:", e)