import flet as ft
from services.password_service import (
    listar_eliminadas,
    restaurar_password,
    eliminar_definitivo
)


def trash_view(page: ft.Page, user, volver_dashboard):

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Sitio")),
            ft.DataColumn(ft.Text("Email")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[]
    )

    def cargar():
        tabla.rows.clear()
        data = listar_eliminadas(user["id"])

        for row in data:
            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(row[1])),
                        ft.DataCell(ft.Text(row[2])),
                        ft.DataCell(
                            ft.Row([
                                ft.IconButton(
                                    icon=ft.Icons.RESTORE,
                                    tooltip="Restaurar",
                                    on_click=lambda e, id=row[0]: restaurar(id)
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_FOREVER,
                                    icon_color="red",
                                    tooltip="Eliminar Definitivo",
                                    on_click=lambda e, id=row[0]: eliminar(id)
                                )
                            ])
                        )
                    ]
                )
            )

        page.update()

    def restaurar(id_password):
        restaurar_password(id_password, user["id"])
        cargar()

    def eliminar(id_password):
        eliminar_definitivo(id_password, user["id"])
        cargar()

    cargar()

    return ft.Column(
        [
            ft.Text("Papelera", size=22, weight="bold"),
            ft.Divider(),
            tabla,
            ft.Divider(),
            ft.ElevatedButton("Volver", on_click=lambda e: volver_dashboard())
        ],
        scroll=ft.ScrollMode.AUTO
    )