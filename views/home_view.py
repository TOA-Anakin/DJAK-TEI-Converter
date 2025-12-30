import flet as ft

class HomeView(ft.View):
    def __init__(self, page, config, project_manager):
        super().__init__(route="/", scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.config = config
        self.project_manager = project_manager
        
        self.app_bar = ft.AppBar(
            title=ft.Text("DJAK Projects"),
            bgcolor=ft.Colors.BLUE_GREY_100,
            actions=[
                ft.IconButton(ft.Icons.SETTINGS, tooltip="Global Settings", on_click=lambda _: self.app_page.go("/settings"))
            ]
        )
        
        self.project_list = ft.Column()
        self.refresh_projects()

        self.controls = [
            ft.Container(
                content=ft.Row([
                    ft.Text("Your Projects", size=24, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.OutlinedButton(
                            "Settings", 
                            icon=ft.Icons.SETTINGS, 
                            on_click=lambda _: self.app_page.go("/settings")
                        ),
                        ft.ElevatedButton(
                            "New Project", 
                            icon=ft.Icons.ADD, 
                            bgcolor=ft.Colors.BLUE_600, 
                            color=ft.Colors.WHITE,
                            on_click=self.create_new_project
                        )
                    ], spacing=10)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=20
            ),
            ft.Container(
                content=self.project_list,
                padding=20
            )
        ]

    def refresh_projects(self):
        projects = self.project_manager.list_projects()
        self.project_list.controls.clear()
        
        if not projects:
            self.project_list.controls.append(
                ft.Text("No projects found. Create one to get started!", color=ft.Colors.GREY)
            )
        
        for p in projects:
            self.project_list.controls.append(
                ft.Card(
                    content=ft.ListTile(
                        leading=ft.Icon(ft.Icons.FOLDER, size=30, color=ft.Colors.ORANGE_400),
                        title=ft.Text(p, weight=ft.FontWeight.BOLD),
                        subtitle=ft.Text("Click to open workspace"),
                        on_click=lambda _, name=p: self.app_page.go(f"/project/{name}")
                    )
                )
            )

    def create_new_project(self, e):
        new_name = self.project_manager.create_project()
        self.refresh_projects()
        self.project_list.update()
        self.app_page.open(ft.SnackBar(ft.Text(f"Created {new_name}"), bgcolor=ft.Colors.GREEN))
        self.app_page.update()