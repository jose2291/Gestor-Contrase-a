import flet as ft
from services.user_service import (
    listar_usuarios,
    crear_usuario,
    cambiar_estado,
    resetear_password
)


def users_view(page: ft.Page, volver_dashboard):

    page.bgcolor = "#F1F5F9"

    # =====================================
    # BUSCADOR
    # =====================================
    search = ft.TextField(
        label="Buscar usuario...",
        prefix_icon=ft.Icons.SEARCH,
        width=300
    )

    # =====================================
    # ESTADÍSTICAS
    # =====================================
    stat_total = ft.Text(size=24, weight="bold", color="white")
    stat_activos = ft.Text(size=24, weight="bold", color="white")
    stat_inactivos = ft.Text(size=24, weight="bold", color="white")
    stat_admins = ft.Text(size=24, weight="bold", color="white")

    def stat_card(title, control, color):
        return ft.Container(
            expand=True,
            padding=20,
            border_radius=15,
            bgcolor=color,
            content=ft.Column(
                [
                    ft.Text(title, color="white"),
                    control
                ]
            )
        )

    cards = ft.Row(
        [
            stat_card("Total", stat_total, "#334155"),
            stat_card("Activos", stat_activos, "#16A34A"),
            stat_card("Inactivos", stat_inactivos, "#DC2626"),
            stat_card("Admins", stat_admins, "#0E7490"),
        ],
        spacing=15
    )

    # =====================================
    # TABLA
    # =====================================
    tabla = ft.DataTable(
        expand=True,
        columns=[
            ft.DataColumn(ft.Text("Usuario")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Rol")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[]
    )

    # =====================================
    # CARGAR USUARIOS
    # =====================================
    def cargar():
        tabla.rows.clear()
        usuarios = listar_usuarios()

        # Estadísticas
        total = len(usuarios)
        activos = len([u for u in usuarios if u[4]])
        inactivos = total - activos
        admins = len([u for u in usuarios if u[3] == "ADMIN"])

        stat_total.value = str(total)
        stat_activos.value = str(activos)
        stat_inactivos.value = str(inactivos)
        stat_admins.value = str(admins)

        # Filtro búsqueda
        filtrado = [
            u for u in usuarios
            if search.value.lower() in u[1].lower()
            or search.value.lower() in u[2].lower()
        ]

        for u in filtrado:
            uid = u[0]
            activo = u[4]

            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(u[1], weight="bold")),
                        ft.DataCell(ft.Text(u[2])),
                        ft.DataCell(
                            ft.Container(
                                padding=5,
                                border_radius=10,
                                bgcolor="#0E7490" if u[3] == "ADMIN" else "#64748B",
                                content=ft.Text(u[3], color="white", size=12)
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                "Activo" if activo else "Inactivo",
                                color="green" if activo else "red",
                                weight="bold"
                            )
                        ),
                        ft.DataCell(
                            ft.Row(
                                [
                                    ft.IconButton(
                                        icon=ft.Icons.TOGGLE_ON if activo else ft.Icons.TOGGLE_OFF,
                                        icon_color="green" if activo else "red",
                                        tooltip="Cambiar estado",
                                        on_click=lambda e, id=uid, est=activo: toggle(id, est)
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.LOCK_RESET,
                                        tooltip="Resetear contraseña",
                                        on_click=lambda e, id=uid: abrir_reset(id)
                                    )
                                ],
                                spacing=5
                            )
                        )
                    ]
                )
            )

        page.update()

    search.on_change = lambda e: cargar()

    # =====================================
    # CAMBIAR ESTADO
    # =====================================
    def toggle(uid, estado):
        cambiar_estado(uid, 0 if estado else 1)
        cargar()

    # =====================================
    # RESET PASSWORD
    # =====================================
    def abrir_reset(uid):

        nueva = ft.TextField(label="Nueva contraseña", password=True)
        mensaje = ft.Text()

        def guardar(e):
            if not nueva.value:
                mensaje.value = "Ingrese contraseña"
                mensaje.color = "red"
                page.update()
                return

            resetear_password(uid, nueva.value)
            dialog.open = False

            page.snack_bar = ft.SnackBar(ft.Text("Contraseña actualizada"))
            page.snack_bar.open = True
            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Resetear contraseña"),
            content=ft.Column([nueva, mensaje], tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: cerrar()),
                ft.ElevatedButton("Guardar", on_click=guardar),
            ]
        )

        def cerrar():
            dialog.open = False
            page.update()

        page.dialog = dialog
        dialog.open = True
        page.update()

    # =====================================
    # MODAL CREAR USUARIO
    # =====================================
    def abrir_modal(e):

        username = ft.TextField(label="Usuario")
        email = ft.TextField(label="Email")
        password = ft.TextField(label="Contraseña", password=True)
        rol = ft.Dropdown(
            label="Rol",
            options=[
                ft.dropdown.Option("ADMIN"),
                ft.dropdown.Option("USER"),
            ],
            value="USER"
        )

        mensaje = ft.Text()

        def guardar(ev):

            if not username.value or not email.value or not password.value:
                mensaje.value = "Todos los campos son obligatorios"
                mensaje.color = "red"
                page.update()
                return

            resultado = crear_usuario(
                username.value,
                email.value,
                password.value,
                rol.value
            )

            if resultado != "OK":
                mensaje.value = "Usuario o email ya existe"
                mensaje.color = "red"
            else:
                dialog.open = False
                cargar()
                page.snack_bar = ft.SnackBar(ft.Text("Usuario creado correctamente"))
                page.snack_bar.open = True
                page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Crear Nuevo Usuario"),
            content=ft.Column(
                [username, email, password, rol, mensaje],
                tight=True
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: cerrar()),
                ft.ElevatedButton("Guardar", on_click=guardar),
            ],
        )

        def cerrar():
            dialog.open = False
            page.update()

        page.dialog = dialog
        dialog.open = True
        page.update()

    # =====================================
    # HEADER
    # =====================================
    header = ft.Row(
        [
            ft.Text("Gestión de Usuarios", size=26, weight="bold"),
            ft.Row(
                [
                    ft.ElevatedButton(
                        "Crear Usuario",
                        icon=ft.Icons.PERSON_ADD,
                        bgcolor="#0E7490",
                        color="white",
                        on_click=abrir_modal
                    ),
                    ft.OutlinedButton(
                        "Volver",
                        icon=ft.Icons.ARROW_BACK,
                        on_click=lambda e: volver_dashboard()
                    )
                ],
                spacing=10
            )
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    cargar()

    return ft.Container(
        expand=True,
        padding=40,
        content=ft.Column(
            [
                header,
                cards,
                search,
                tabla
            ],
            spacing=25
        )
    )