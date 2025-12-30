import flet as ft
from views.home_view import HomeView
from views.project_view import ProjectView
from views.settings_view import SettingsView
from views.job_view import JobView
from logic.config_manager import ConfigManager
from logic.project_manager import ProjectManager
import sys

def main(page: ft.Page):
    print("App Starting...", file=sys.stderr)
    page.title = "DJAK TEI Converter"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 1100
    page.window_height = 800

    # 1. Load Configuration
    config = ConfigManager()
    
    # 2. Initialize Project Manager
    projects_path = config.get_global("projects_path")
    project_manager = ProjectManager(projects_path)

    if config.get_global("theme") == "dark":
        page.theme_mode = ft.ThemeMode.DARK

    def route_change(route):
        print(f"Route Changed to: {page.route}", file=sys.stderr)
        page.views.clear()

        # ROUTE: / (Home)
        if page.route == "/" or page.route == "":
            print("Loading HomeView...", file=sys.stderr)
            page.views.append(HomeView(page, config, project_manager))

        # ROUTE: /settings
        elif page.route == "/settings":
            print("Loading SettingsView...", file=sys.stderr)
            page.views.append(SettingsView(page, config))

        # ROUTE: /project/:name
        elif page.route.startswith("/project/"):
            project_name = page.route.replace("/project/", "")
            print(f"Loading ProjectView for {project_name}...", file=sys.stderr)
            page.views.append(ProjectView(page, config, project_manager, project_name))

        # ROUTE: /job/:project/:filename
        elif page.route.startswith("/job/"):
            # /job/Project%20Name/10_DJAK.odt
            parts = page.route.split("/")
            if len(parts) >= 4:
                project_name = parts[2]
                filename = parts[3]
                print(f"Loading JobView for {filename} in {project_name}...", file=sys.stderr)
                page.views.append(JobView(page, config, project_manager, project_name, filename))

        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    
    # FIX: Force manual load of initial view to bypass Linux routing bug
    print("Manually loading initial view...", file=sys.stderr)
    page.views.clear()
    page.views.append(HomeView(page, config, project_manager))
    page.update()

if __name__ == "__main__":
    ft.app(main)