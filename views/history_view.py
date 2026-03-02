import flet as ft
from services.password_service import obtener_historial


def history_view(page: ft.Page, password_id, volver):

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Sitio")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Contraseña")),
            ft.DataColumn(ft.Text("Fecha")),
        ],
        rows=[]
    )

    def cargar():
        tabla.rows.clear()
        data = obtener_historial(password_id)

        for item in data:
            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item["sitio"])),
                        ft.DataCell(ft.Text(item["email"])),
                        ft.DataCell(ft.Text(item["password"])),
                        ft.DataCell(ft.Text(str(item["fecha"]))),
                    ]
                )
            )

        page.update()

    cargar()

    return ft.Column(
        [
            ft.Text("Historial de Cambios", size=22, weight="bold"),
            ft.Divider(),
            tabla,
            ft.Divider(),
            ft.ElevatedButton("Volver", on_click=lambda e: volver())
        ],
        scroll=ft.ScrollMode.AUTO
    )