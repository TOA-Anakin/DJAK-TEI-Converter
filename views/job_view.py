import flet as ft
from components.witness_table import WitnessTable
from logic.converter_bridge import ConverterBridge
import os

class JobView(ft.View):
    def __init__(self, page, config, project_manager, project_name, filename):
        super().__init__(route=f"/job/{project_name}/{filename}", scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.global_config = config
        self.project_manager = project_manager # New dependency
        self.project_name = project_name       # New context
        self.filename = filename
        
        # 1. Load Job Config
        # We need to tell the config manager WHERE the config file lives
        project_path = os.path.join(project_manager.root_path, project_name)
        self.job_config = self.global_config.load_file_config(project_path, filename)
        
        # 2. Components
        self.witness_table = WitnessTable(
            self.job_config['witnesses'],
            on_change=self.save_state
        )
        
        self.labyrint_switch = ft.Switch(
            label="Use Labyrint Mode (Special Critical)", 
            value=self.job_config['use_labyrint_mode'],
            on_change=self.save_state
        )

        self.skip_critical_switch = ft.Switch(
            label="Skip Critical Apparatus", 
            value=self.job_config['skip_critical'],
            on_change=self.save_state
        )

        header = ft.Container(
            content=ft.Row([
                ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: self.app_page.go(f"/project/{project_name}")),
                ft.Text(f"Configure: {filename}", size=20, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.ElevatedButton("Save", icon=ft.Icons.SAVE, on_click=self.manual_save)
            ]),
            bgcolor=ft.Colors.BLUE_GREY_100,
            padding=10
        )
        
        self.controls = [
            header,
            ft.Container(
                content=ft.Column([
                    ft.Text("Conversion Settings", size=20, weight=ft.FontWeight.BOLD),
                    ft.Divider(),
                    ft.Row([self.labyrint_switch, self.skip_critical_switch]),
                    self.witness_table
                ], scroll=ft.ScrollMode.AUTO),
                padding=20,
                expand=True
            )
        ]

    def save_state(self, e=None):
        self.job_config['use_labyrint_mode'] = self.labyrint_switch.value
        self.job_config['skip_critical'] = self.skip_critical_switch.value
        # Save to disk immediately
        project_path = os.path.join(self.project_manager.root_path, self.project_name)
        self.global_config.save_file_config(project_path, self.filename, self.job_config)
    
    def manual_save(self, e):
        self.save_state(e)
        print("Save Clicked")
        self.app_page.open(ft.SnackBar(ft.Text("Configuration Saved!"), bgcolor=ft.Colors.GREEN))
        self.app_page.update()

    def start_conversion(self, e):
        print("Starting Conversion")
        self.app_page.open(ft.SnackBar(ft.Text("Starting Conversion..."), bgcolor=ft.Colors.GREEN))
        self.app_page.update()
        
        # Define Paths
        project_path = os.path.join(self.project_manager.root_path, self.project_name)
        input_path = os.path.join(project_path, "input", self.filename)
        # Use project/output as the destination
        output_base = os.path.join(project_path, "output")
        
        bridge = ConverterBridge(output_dir=output_base)
        
        try:
            output_file = bridge.run_conversion(
                input_path, 
                self.job_config, 
                progress_callback=lambda msg: print(msg)
            )
            
            def close_dlg(e):
                dlg.open = False
                self.app_page.update()

            dlg = ft.AlertDialog(
                title=ft.Text("Success"),
                content=ft.Text(f"Conversion complete!\nSaved to Project Output."),
                actions=[ft.TextButton("OK", on_click=close_dlg)]
            )
            self.app_page.dialog = dlg
            dlg.open = True
            self.app_page.update()
            
        except Exception as ex:
            self.app_page.open(ft.SnackBar(ft.Text(f"Error: {str(ex)}"), bgcolor=ft.Colors.RED))
            self.app_page.update()
            print(f"Conversion Error: {ex}")