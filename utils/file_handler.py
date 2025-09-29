import os
import shutil
import tempfile
from pathlib import Path
from typing import List
import streamlit as st
import zipfile
from datetime import datetime

class FileHandler:
    """Handle file operations for the Streamlit app"""
    
    def __init__(self):
        pass
    
    def save_uploaded_files(self, uploaded_files, input_dir: Path) -> List[Path]:
        """Save uploaded files to temporary directory"""
        file_paths = []
        
        for uploaded_file in uploaded_files:
            # Create file path
            file_path = input_dir / uploaded_file.name
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            file_paths.append(file_path)
        
        return file_paths
    
    def create_download_zip(self, output_dir: Path) -> Path:
        """Create a ZIP file with all results for download"""
        zip_path = output_dir / f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Add all CSV files
            for csv_file in output_dir.glob("**/*.csv"):
                zipf.write(csv_file, csv_file.name)
            
            # Add all JSONL files
            for jsonl_file in output_dir.glob("**/*.jsonl"):
                zipf.write(jsonl_file, jsonl_file.name)
        
        return zip_path
    
    def cleanup_temp_files(self, temp_dir: str):
        """Clean up temporary files"""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception as e:
            st.warning(f"Could not clean up temporary files: {e}")
