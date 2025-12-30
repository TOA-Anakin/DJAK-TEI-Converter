import json
import os

SETTINGS_FILE = "app_settings.json"

# --- DEFAULTS (Layer 1) ---
# Copied from the original Python script so the app starts populated
DEFAULT_EDITION_IDS = {
    '01': {'M': 'M', 'Sr': 'Sr', 'St': 'St', 'W': 'W', 'DJAK03': 'DJAK03'},
    '02': {'DJAK03': 'DJAK03', 'T1619': 'T1619'},
    '03': {'B': 'B', 'S': 'St', 'T': 'T', 'W': 'W', 'DJAK03': 'DJAK03'},
    '04': {'Nov': 'Nov', 'Sr': 'Sr', 'St': 'St', 'DJAK03': 'DJAK03'},
    '05': {'Šk': 'Šk', 'RKP': 'RKP', 'T1663': 'T1663', 'T1631': 'T1631', 'DJAK03': 'DJAK03'},
    '06': {'DJAK03': 'DJAK03', 'St': 'St'},
    '07': {'Nov': 'Nov', 'Souček': 'Souček', 'T1624': 'T1624', 'DJAK03': 'DJAK03'},
    '08': {'A': 'T1663', 'L': 'T1633', 'V': 'W', 'DJAK03': 'DJAK03'},
    '09': {'DJAK03': 'DJAK03', 'T1632': 'T1632'},
    '10': {'DJAK03': 'DJAK03', 'T1650': 'T1650'}
}

DEFAULT_PRIMARY_WITNESSES = {
    '01': 'St',
    '02': 'T1619',
    '03': 'B',
    '04': 'St',
    '05': 'DJAK03',
    '06': 'St',
    '07': 'T1624',
    '08': 'T1663',
    '09': 'T1632',
    '10': 'T1650'
}

DEFAULT_SETTINGS = {
    "scholar_name": "Scholar",
    "theme": "light",
    "projects_path": "projects", # Default folder relative to app
    "global_edition_ids": DEFAULT_EDITION_IDS,
    "global_default_witnesses": DEFAULT_PRIMARY_WITNESSES,
    "global_pb_pe_ed": "DJAK03",
    "use_ai": False
}

class ConfigManager:
    def __init__(self):
        self.settings = self.load_global_settings()

    def load_global_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            return DEFAULT_SETTINGS.copy()
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                # Merge loaded with defaults to ensure new keys exist
                loaded = json.load(f)
                merged = DEFAULT_SETTINGS.copy()
                merged.update(loaded)
                return merged
        except:
            return DEFAULT_SETTINGS.copy()

    def save_global_settings(self):
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)

    def get_global(self, key):
        return self.settings.get(key, DEFAULT_SETTINGS.get(key))

    # --- LAYER 2: File Specific Config ---
    
    def load_file_config(self, project_path, filename):
        """
        Loads config/filename.json. 
        If not found, generates defaults based on Global Settings.
        Always injects current Global settings to ensure script has context.
        """
        config_dir = os.path.join(project_path, "config")
        config_file = os.path.join(config_dir, f"{filename}.json")
        
        job_config = {}
        
        # 1. Try to load existing specific config
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    job_config = json.load(f)
            except:
                pass # Fallback to generating new
        
        # 2. If no config loaded, generate defaults
        if not job_config:
            doc_id = self._extract_doc_id(filename)
            
            # Convert dictionary format to List format for the UI Table
            global_map = self.settings['global_edition_ids'].get(doc_id, {})
            witness_list = [
                {'shorthand': k, 'tei_id': f"#{v}"} 
                for k, v in global_map.items()
            ]
            
            job_config = {
                "filename": filename,
                "doc_id": doc_id,
                "witnesses": witness_list,
                "use_labyrint_mode": False,
                "skip_critical": False,
                "default_witness": "T1650" # Local override placeholder
            }

        # 3. Always inject/refresh Global Context
        # This ensures 'default_witnesses' (the map) is present even if loading from an old JSON
        job_config["default_witnesses"] = self.settings.get('global_default_witnesses', {})
        
        # Also ensure pb_pe_ed is present (fallback to global if not in file)
        if "pb_pe_ed" not in job_config:
            job_config["pb_pe_ed"] = self.settings.get('global_pb_pe_ed', 'DJAK03')
            
        return job_config

    def save_file_config(self, project_path, filename, config_data):
        config_dir = os.path.join(project_path, "config")
        os.makedirs(config_dir, exist_ok=True)
        config_file = os.path.join(config_dir, f"{filename}.json")
        
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=4, ensure_ascii=False)

    def _extract_doc_id(self, filename):
        import re
        match = re.match(r'(\d+)_', filename)
        return match.group(1) if match else "00"