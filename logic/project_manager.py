import os
import shutil
import datetime

class ProjectManager:
    def __init__(self, root_path):
        self.root_path = os.path.abspath(root_path)
        if not os.path.exists(self.root_path):
            os.makedirs(self.root_path)

    def list_projects(self):
        """Returns a list of project folder names, sorted by newest."""
        if not os.path.exists(self.root_path):
            return []
        
        projects = [
            d for d in os.listdir(self.root_path) 
            if os.path.isdir(os.path.join(self.root_path, d))
        ]
        projects.sort(reverse=True) # "Project 2025..." sorts naturally
        return projects

    def create_project(self):
        """Creates a new timestamped project structure."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        project_name = f"Project {timestamp}"
        project_path = os.path.join(self.root_path, project_name)
        
        # Create subfolders
        os.makedirs(os.path.join(project_path, "input"))
        os.makedirs(os.path.join(project_path, "output"))
        os.makedirs(os.path.join(project_path, "config"))
        os.makedirs(os.path.join(project_path, "tmp"))
        
        return project_name
    
    def delete_project(self, project_name):
        """Deletes the entire project folder."""
        path = os.path.join(self.root_path, project_name)
        if os.path.exists(path):
            shutil.rmtree(path)

    def import_file(self, project_name, source_path):
        """Copies an ODT file into the project input folder."""
        dest_dir = os.path.join(self.root_path, project_name, "input")
        filename = os.path.basename(source_path)
        dest_path = os.path.join(dest_dir, filename)
        
        shutil.copy2(source_path, dest_path)
        return filename

    def delete_file(self, project_name, filename):
        path = os.path.join(self.root_path, project_name, "input", filename)
        if os.path.exists(path):
            os.remove(path)

    def get_project_files(self, project_name):
        """Returns list of files in input folder."""
        input_dir = os.path.join(self.root_path, project_name, "input")
        if not os.path.exists(input_dir):
            return []
        return [f for f in os.listdir(input_dir) if f.endswith(".odt")]

    def get_output_files(self, project_name):
        """Returns structure of output folder."""
        output_dir = os.path.join(self.root_path, project_name, "output")
        if not os.path.exists(output_dir):
            return {}
        
        # Structure: { '10_DJAK...': ['file1.xml', 'log.txt'] }
        results = {}
        for item in os.listdir(output_dir):
            sub_path = os.path.join(output_dir, item)
            if os.path.isdir(sub_path):
                results[item] = os.listdir(sub_path)
        return results