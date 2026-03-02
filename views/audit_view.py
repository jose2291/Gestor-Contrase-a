import flet as ft
from services.audit_service import listar_auditoria


def audit_view(page: ft.Page, volver_dashboard):

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Usuario")),
            ft.DataColumn(ft.Text("Tabla")),
            ft.DataColumn(ft.Text("Acción")),
            ft.DataColumn(ft.Text("Fecha")),
            ft.DataColumn(ft.Text("Antes")),
            ft.DataColumn(ft.Text("Después")),
        ],
        rows=[]
    )

    filtro = ft.Dropdown(
        label="Filtrar por acción",
        options=[
            ft.dropdown.Option("TODOS"),
            ft.dropdown.Option("INSERT"),
            ft.dropdown.Option("DELETE"),
            ft.dropdown.Option("UPDATE"),
        ],
        value="TODOS"
    )

    def cargar():
        tabla.rows.clear()
        data = listar_auditoria()

        for row in data:

            if filtro.value != "TODOS" and row[3] != filtro.value:
                continue

            tabla.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(row[1]))),
                        ft.DataCell(ft.Text(str(row[2]))),
                        ft.DataCell(ft.Text(str(row[3]))),
                        ft.DataCell(ft.Text(str(row[4]))),
                        ft.DataCell(ft.Text(str(row[5]))),
                        ft.DataCell(ft.Text(str(row[6]))),
                    ]
                )
            )

        page.update()

    filtro.on_change = lambda e: cargar()

    cargar()

    return ft.Column(
        [
            ft.Text("Historial de Auditoría", size=24, weight="bold"),
            filtro,
            ft.Divider(),
            tabla,
            ft.Divider(),
            ft.ElevatedButton("Volver al Dashboard", on_click=lambda e: volver_dashboard()),
        ],
        scroll=ft.ScrollMode.AUTO
    )