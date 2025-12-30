import os
import zipfile
import shutil
from logic.tei_convertor import main as run_converter
from argparse import Namespace
# import logging

# logger = logging.getLogger(__name__)
# logging.basicConfig(level=logging.DEBUG)

class ConverterBridge:
    def __init__(self, project_root):
        self.project_root = project_root
        self.tmp_dir = os.path.join(project_root, "tmp")
        self.output_dir = os.path.join(project_root, "output")
        
        os.makedirs(self.tmp_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)

    def run_conversion(self, odt_path, job_config, progress_callback=None):
        """
        1. Unzip ODT -> XML
        2. Setup Arguments
        3. Call Converter
        """
        if not os.path.exists(odt_path):
            raise FileNotFoundError(f"ODT file not found: {odt_path}")

        filename = os.path.basename(odt_path)
        basename = os.path.splitext(filename)[0]
        
        # 1. Extraction
        if progress_callback: progress_callback("Extracting XML...")

        xml_path = os.path.join(self.tmp_dir, f"{basename}.xml")

        file_output_dir = os.path.join(self.output_dir, basename)
        os.makedirs(file_output_dir, exist_ok=True)
        
        with zipfile.ZipFile(odt_path, 'r') as z:
            with open(xml_path, 'wb') as f:
                f.write(z.read("content.xml"))

        # 2. Prepare Arguments
        if progress_callback: progress_callback("Configuring Converter...")
        
        output_tei_path = os.path.join(file_output_dir, f"{basename}_TEI.xml")
        
        # Mocking the argparse namespace
        args = Namespace(
            input_file=xml_path,
            comment_file=os.path.join(file_output_dir, "lost_comments.txt"),
            apparatus_file=os.path.join(file_output_dir, "lost_apparatus.txt"),
            problematic_file=os.path.join(file_output_dir, "problematic_comments.txt"),
            witnesses_file=None,
            show_comment_merges=False,
            show_problematic_comments=False,
            show_comment_progress=False,
            only_failed_comments=False,
            show_critical_progress=False,
            no_critical=job_config.get('skip_critical', False),
            special_critical=job_config.get('use_labyrint_mode', False)
        )

        # 3. Run Conversion
        if progress_callback: progress_callback("Running Conversion Logic...")
        
        # Capture stdout (XML) and stderr (Logs)
        output_log_path = os.path.join(file_output_dir, "conversion_log.txt")

        import sys
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        
        try:
            # 1. Capture TEI XML from stdout
            with open(output_tei_path, 'w', encoding='utf-8') as f_xml:
                sys.stdout = f_xml
                
                # Capture Logs from stderr
                with open(output_log_path, 'w', encoding='utf-8') as f_log:
                    sys.stderr = f_log
                    # logger.debug("args = %r", args)
                    # logger.debug("job_config = %r", job_config)
                    # Run logic
                    run_converter(args, config_overrides=job_config)
                    
        except Exception as e:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            raise e
        finally:
            sys.stdout = original_stdout
            sys.stderr = original_stderr