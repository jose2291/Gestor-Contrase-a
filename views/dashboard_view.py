import flet as ft
import random
import string
import asyncio
import datetime
from services.password_service import (
    agregar_password,
    listar_passwords,
    eliminar_password,
    exportar_passwords_excel,
    obtener_estadisticas
)


def dashboard_view(
    page: ft.Page,
    user,
    ir_auditoria,
    ir_papelera,
    ir_historial,
    toggle_theme,
    ir_login,
    ir_usuarios
):

    # ==========================================
    # FECHA Y HORA EN TIEMPO REAL
    # ==========================================
    fecha_text = ft.Text(size=13, color="grey")
    hora_text = ft.Text(size=14, weight="bold")

    async def reloj():
        while True:
            ahora = datetime.datetime.now()
            fecha_text.value = ahora.strftime("%d/%m/%Y")
            hora_text.value = ahora.strftime("%H:%M:%S")
            page.update()
            await asyncio.sleep(1)

    page.run_task(reloj)

    # ==========================================
    # CERRAR SESIÓN
    # ==========================================
    def cerrar_sesion(e):
        page.controls.clear()
        ir_login()
        page.update()

    # ==========================================
    # ESTADÍSTICAS
    # ==========================================
    stats = obtener_estadisticas(user["id"])

    def card(title, value, color):
        return ft.Container(
            padding=25,
            border_radius=18,
            bgcolor=color,
            expand=True,
            shadow=ft.BoxShadow(
                blur_radius=20,
                color="black12",
                offset=ft.Offset(0, 6)
            ),
            content=ft.Column(
                [
                    ft.Text(title, color="white70", size=14),
                    ft.Text(str(value), size=32, weight="bold", color="white"),
                ]
            )
        )

    card_activas = card("Contraseñas Activas", stats["activas"], "#2C9AB7")
    card_eliminadas = card("En Papelera", stats["eliminadas"], "#B22222")

    # ==========================================
    # FORMULARIO
    # ==========================================
    sitio = ft.TextField(label="Sitio", expand=True)
    email = ft.TextField(label="Email", expand=True)
    password = ft.TextField(
        label="Contraseña",
        password=True,
        can_reveal_password=True,
        expand=True
    )

    def generar_password(e):
        caracteres = string.ascii_letters + string.digits + "!@#$%&*"
        password.value = ''.join(random.choice(caracteres) for _ in range(12))
        page.update()

    def guardar(e):
        if sitio.value and password.value:
            agregar_password(user["id"], sitio.value, email.value, password.value)
            sitio.value = ""
            email.value = ""
            password.value = ""
            cargar_tabla()

    # ==========================================
    # TABLA
    # ==========================================
    tabla = ft.DataTable(
        expand=True,
        columns=[
            ft.DataColumn(ft.Text("Sitio")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[]
    )

    def cargar_tabla():
        tabla.rows.clear()
        data = listar_passwords(user["id"])

        for item in data:
            pid = item["id"]

            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item["sitio"])),
                        ft.DataCell(ft.Text(item["email"])),
                        ft.DataCell(
                            ft.Row(
                                [
                                    ft.IconButton(
                                        icon=ft.Icons.HISTORY,
                                        tooltip="Historial",
                                        on_click=lambda e, id=pid: ir_historial(id)
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE,
                                        icon_color="red",
                                        tooltip="Eliminar",
                                        on_click=lambda e, id=pid: eliminar(id)
                                    ),
                                ],
                                spacing=5
                            )
                        )
                    ]
                )
            )

        page.update()

    def eliminar(id_password):
        eliminar_password(id_password, user["id"])
        cargar_tabla()

    cargar_tabla()

    # ==========================================
    # BOTONES HEADER
    # ==========================================
    botones_header = [
        ft.IconButton(
            icon=ft.Icons.ASSESSMENT,
            tooltip="Auditoría",
            on_click=lambda e: ir_auditoria()
        ),
        ft.IconButton(
            icon=ft.Icons.DELETE_SWEEP,
            tooltip="Papelera",
            on_click=lambda e: ir_papelera()
        ),
        ft.IconButton(
            icon=ft.Icons.FILE_DOWNLOAD,
            tooltip="Exportar Excel",
            on_click=lambda e: exportar_passwords_excel(user["id"])
        ),
        ft.IconButton(
            icon=ft.Icons.DARK_MODE,
            tooltip="Cambiar tema",
            on_click=toggle_theme
        )
    ]

    # Solo ADMIN ve gestión usuarios
    if user.get("rol") == "ADMIN":
        botones_header.append(
            ft.IconButton(
                icon=ft.Icons.GROUP,
                tooltip="Gestión Usuarios",
                on_click=lambda e: ir_usuarios()
            )
        )

    botones_header.extend([
        ft.Column(
            [
                fecha_text,
                hora_text
            ],
            horizontal_alignment=ft.CrossAxisAlignment.END
        ),
        ft.IconButton(
            icon=ft.Icons.LOGOUT,
            icon_color="red",
            tooltip="Cerrar sesión",
            on_click=cerrar_sesion
        )
    ])

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text("Panel Administrativo", size=26, weight="bold"),
                    ft.Text(f"Usuario: {user['username']}", size=14, color="grey"),
                ]
            ),
            ft.Row(botones_header, spacing=15)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # ==========================================
    # CONTENIDO PRINCIPAL
    # ==========================================
    return ft.Container(
        expand=True,
        padding=40,
        content=ft.Column(
            [
                header,
                ft.Divider(),
                ft.Row([card_activas, card_eliminadas], spacing=20),
                ft.Divider(),
                ft.Row([sitio, email, password], spacing=15),
                ft.Row(
                    [
                        ft.ElevatedButton("Guardar", on_click=guardar),
                        ft.OutlinedButton("Generar Password 🔐", on_click=generar_password),
                    ],
                    spacing=10
                ),
                ft.Divider(),
                tabla
            ],
            spacing=25,
            scroll=ft.ScrollMode.AUTO
        )
    )