import flet as ft
from views.login_view import login_view
from views.dashboard_view import dashboard_view
from views.audit_view import audit_view
from views.trash_view import trash_view
from views.history_view import history_view
from views.users_view import users_view


def main(page: ft.Page):

    page.title = "Gestor de Contraseñas"
    page.window_width = 1200
    page.window_height = 800
    page.theme_mode = ft.ThemeMode.LIGHT
    page.assets_dir = "assets"

    user_actual = None

    # ==========================================
    # CAMBIAR TEMA
    # ==========================================
    def toggle_theme(e=None):
        page.theme_mode = (
            ft.ThemeMode.DARK
            if page.theme_mode == ft.ThemeMode.LIGHT
            else ft.ThemeMode.LIGHT
        )
        page.update()

    # ==========================================
    # NAVEGACIÓN
    # ==========================================
    def ir_login():
        page.controls.clear()
        page.add(
            login_view(
                page,
                ir_dashboard
            )
        )
        page.update()

    def ir_dashboard(user):
        nonlocal user_actual
        user_actual = user

        page.controls.clear()
        page.add(
            dashboard_view(
                page,
                user,
                ir_auditoria,
                ir_papelera,
                ir_historial,
                toggle_theme,
                ir_login,
                ir_usuarios
            )
        )
        page.update()

    def ir_auditoria():
        page.controls.clear()
        page.add(
            audit_view(
                page,
                volver_dashboard,
                toggle_theme
            )
        )
        page.update()

    def ir_papelera():
        page.controls.clear()
        page.add(
            trash_view(
                page,
                user_actual,
                volver_dashboard
            )
        )
        page.update()

    def ir_historial(password_id):
        page.controls.clear()
        page.add(
            history_view(
                page,
                password_id,
                volver_dashboard
            )
        )
        page.update()

    def ir_usuarios():
        page.controls.clear()
        page.add(
            users_view(
                page,
                volver_dashboard
            )
        )
        page.update()

    def volver_dashboard():
        ir_dashboard(user_actual)

    # ==========================================
    # INICIO
    # ==========================================
    ir_login()


# Ejecutar app
ft.run(main)