import flet as ft

class WitnessTable(ft.Column):
    def __init__(self, witnesses, on_change=None):
        super().__init__()
        self.witnesses = witnesses
        self.on_change = on_change
        
        # We build the UI in __init__ for simple components now
        self.table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Shorthand")),
                ft.DataColumn(ft.Text("TEI ID")),
                ft.DataColumn(ft.Text("")),
            ],
            border=ft.border.all(1, ft.Colors.GREY_300),
            vertical_lines=ft.border.BorderSide(1, ft.Colors.GREY_300),
            horizontal_lines=ft.border.BorderSide(1, ft.Colors.GREY_300),
            width=800
        )
        
        self.controls = [
            ft.Row([
                ft.Text("Witness Definitions", size=20, weight=ft.FontWeight.BOLD),
                ft.IconButton(ft.Icons.ADD, on_click=self.add_row, tooltip="Add Witness")
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            self.table
        ]
        
        # Initial render
        self.update_rows()

    def _create_row(self, index, wit):
        return ft.DataRow(
            cells=[
                ft.DataCell(
                    ft.TextField(
                        value=wit['shorthand'], 
                        border=ft.InputBorder.NONE,
                        on_change=lambda e, idx=index: self._update_val(idx, 'shorthand', e.control.value)
                    )
                ),
                ft.DataCell(
                    ft.TextField(
                        value=wit['tei_id'], 
                        border=ft.InputBorder.NONE,
                        on_change=lambda e, idx=index: self._update_val(idx, 'tei_id', e.control.value)
                    )
                ),
                ft.DataCell(
                    ft.IconButton(
                        ft.Icons.DELETE, 
                        icon_color=ft.Colors.RED_400,
                        on_click=lambda _, idx=index: self.delete_row(idx)
                    )
                ),
            ]
        )

    def _update_val(self, index, key, value):
        self.witnesses[index][key] = value
        if self.on_change:
            self.on_change()

    def add_row(self, e):
        self.witnesses.append({"shorthand": "New", "tei_id": "#ID"})
        self.update_rows()
        self.update()

    def delete_row(self, index):
        del self.witnesses[index]
        self.update_rows()
        self.update()

    def update_rows(self):
        rows = []
        for i, wit in enumerate(self.witnesses):
            rows.append(self._create_row(i, wit))
        self.table.rows = rows