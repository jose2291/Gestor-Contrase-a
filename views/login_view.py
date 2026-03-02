import flet as ft
from services.auth_service import (
    login_user,
    registrar_usuario,
    reset_password_por_email
)


def login_view(page: ft.Page, ir_dashboard):

    page.bgcolor = "#F1F5F9"
    modo_registro = False

    mensaje = ft.Text("", color="red")

    # =====================================================
    # ACCIÓN PRINCIPAL (LOGIN / REGISTRO)
    # =====================================================
    def accion_principal(e=None):
        nonlocal modo_registro

        if not email.value or not password.value:
            mensaje.value = "Todos los campos son obligatorios"
            mensaje.color = "red"
            page.update()
            return

        # ================= REGISTRO =================
        if modo_registro:

            if not username.value:
                mensaje.value = "Debe ingresar un nombre de usuario"
                mensaje.color = "red"
                page.update()
                return

            if password.value != confirmar_password.value:
                mensaje.value = "Las contraseñas no coinciden"
                mensaje.color = "red"
                page.update()
                return

            resultado = registrar_usuario(
                username.value,
                email.value,
                password.value
            )

            if resultado == "EMAIL_EXISTE":
                mensaje.value = "El correo ya está registrado"
                mensaje.color = "red"

            elif resultado == "USERNAME_EXISTE":
                mensaje.value = "El nombre de usuario ya existe"
                mensaje.color = "red"

            else:
                mensaje.value = "Registro exitoso. Ahora inicia sesión."
                mensaje.color = "green"
                cambiar_modo(None)

        # ================= LOGIN =================
        else:
            user = login_user(email.value, password.value)

            if user == "INACTIVO":
                mensaje.value = "Usuario inactivo. Contacte al administrador."
                mensaje.color = "red"

            elif user:
                ir_dashboard(user)
                return

            else:
                mensaje.value = "Credenciales incorrectas"
                mensaje.color = "red"

        page.update()

    # =====================================================
    # RECUPERAR CONTRASEÑA
    # =====================================================
    def abrir_modal_recuperacion(e):

        correo = ft.TextField(label="Ingrese su correo")
        mensaje_modal = ft.Text()

        def recuperar(ev):

            if not correo.value:
                mensaje_modal.value = "Debe ingresar un correo"
                mensaje_modal.color = "red"
                page.update()
                return

            nueva = reset_password_por_email(correo.value)

            if not nueva:
                mensaje_modal.value = "Correo no encontrado"
                mensaje_modal.color = "red"
            else:
                mensaje_modal.value = (
                    f"Nueva contraseña temporal: {nueva}"
                )
                mensaje_modal.color = "green"

            page.update()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Recuperar Contraseña"),
            content=ft.Column(
                [correo, mensaje_modal],
                tight=True
            ),
            actions=[
                ft.TextButton(
                    "Cerrar",
                    on_click=lambda e: cerrar()
                ),
                ft.ElevatedButton(
                    "Recuperar",
                    on_click=recuperar
                ),
            ],
        )

        def cerrar():
            dialog.open = False
            page.update()

        page.dialog = dialog
        dialog.open = True
        page.update()

    # =====================================================
    # CAMBIAR MODO LOGIN / REGISTRO
    # =====================================================
    def cambiar_modo(e):
        nonlocal modo_registro
        modo_registro = not modo_registro

        username.visible = modo_registro
        confirmar_password.visible = modo_registro

        boton_text.value = (
            "Registrarse" if modo_registro else "Iniciar Sesión"
        )

        toggle_text.value = (
            "¿Ya tienes cuenta? Inicia sesión"
            if modo_registro
            else "¿No tienes cuenta? Regístrate"
        )

        mensaje.value = ""
        mensaje.color = "red"
        page.update()

    # =====================================================
    # CAMPOS
    # =====================================================
    username = ft.TextField(
        label="Nombre de usuario",
        prefix_icon=ft.Icons.PERSON,
        border_radius=10,
        height=55,
        visible=False
    )

    email = ft.TextField(
        label="Correo electrónico",
        prefix_icon=ft.Icons.EMAIL_OUTLINED,
        border_radius=10,
        height=55,
        on_submit=lambda e: password.focus()
    )

    password = ft.TextField(
        label="Contraseña",
        prefix_icon=ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
        border_radius=10,
        height=55,
        on_submit=accion_principal
    )

    confirmar_password = ft.TextField(
        label="Confirmar contraseña",
        prefix_icon=ft.Icons.LOCK,
        password=True,
        can_reveal_password=True,
        border_radius=10,
        height=55,
        visible=False,
        on_submit=accion_principal
    )

    boton_text = ft.Text(
        "Iniciar Sesión",
        color="white",
        weight="bold"
    )

    toggle_text = ft.TextButton(
        "¿No tienes cuenta? Regístrate",
        on_click=cambiar_modo
    )

    # =====================================================
    # PANEL IZQUIERDO
    # =====================================================
    left_panel = ft.Container(
        expand=True,
        padding=40,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=["#0E7490", "#1E3A8A"]
        ),
        content=ft.Column(
            [
                ft.Container(height=60),
                ft.Image(
                    src="assets/logo_tsc.png",
                    width=120
                ),
                ft.Container(height=20),
                ft.Text(
                    "SecureVault",
                    size=32,
                    weight="bold",
                    color="white"
                ),
                ft.Text(
                    "Tribunal Superior de Cuentas",
                    size=18,
                    color="white70"
                ),
                ft.Container(height=20),
                ft.Text(
                    "Sistema de gestión de contraseñas con cifrado AES-256.\n"
                    "Protege tus credenciales con máxima seguridad.",
                    size=14,
                    color="white70"
                )
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )
    )

    # =====================================================
    # PANEL DERECHO
    # =====================================================
    login_card = ft.Container(
        width=420,
        padding=35,
        border_radius=20,
        bgcolor="white",
        shadow=ft.BoxShadow(
            blur_radius=25,
            color="black12",
            offset=ft.Offset(0, 10)
        ),
        content=ft.Column(
            [
                ft.Text(
                    "Bienvenido",
                    size=24,
                    weight="bold"
                ),
                ft.Text(
                    "Ingresa tus credenciales para continuar",
                    size=13,
                    color="grey"
                ),
                ft.Container(height=20),

                username,
                email,
                password,
                confirmar_password,
                mensaje,

                ft.Container(height=10),

                ft.Container(
                    width=float("inf"),
                    height=50,
                    border_radius=12,
                    gradient=ft.LinearGradient(
                        colors=["#2C9AB7", "#0E7490"]
                    ),
                    content=ft.TextButton(
                        content=ft.Row(
                            [
                                ft.Icon(
                                    ft.Icons.ARROW_FORWARD,
                                    color="white"
                                ),
                                boton_text
                            ],
                            alignment=ft.MainAxisAlignment.CENTER
                        ),
                        on_click=accion_principal
                    )
                ),

                ft.TextButton(
                    "¿Olvidaste tu contraseña?",
                    on_click=abrir_modal_recuperacion
                ),

                ft.Container(height=10),
                toggle_text
            ],
            spacing=15
        )
    )

    right_panel = ft.Container(
        expand=True,
        alignment=ft.Alignment(0, 0),
        content=login_card
    )

    # =====================================================
    # LAYOUT FINAL
    # =====================================================
    return ft.Row(
        [
            left_panel,
            right_panel
        ],
        expand=True
    )