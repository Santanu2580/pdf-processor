import streamlit as st
import os
import shutil
import tempfile
from pathlib import Path
import pandas as pd
import zipfile
from datetime import datetime
import logging

# Import our utility modules
from utils.pdf_processor import PDFProcessor
from utils.file_handler import FileHandler
from utils.ui_components import UIComponents

# Configure logging
logging.basicConfig(level=logging.INFO)

# Page configuration
st.set_page_config(
    page_title="PDF Invoice Processor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    with open("assets/style.css", "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    if 'uploaded_files' not in st.session_state:
        st.session_state.uploaded_files = []
    if 'results_data' not in st.session_state:
        st.session_state.results_data = None
    if 'processing_logs' not in st.session_state:
        st.session_state.processing_logs = []
    if 'temp_dir' not in st.session_state:
        st.session_state.temp_dir = None

def main():
    load_css()
    init_session_state()
    
    # Initialize components
    ui_components = UIComponents()
    file_handler = FileHandler()
    
    # Header
    ui_components.render_header()
    
    # Sidebar
    ui_components.render_sidebar()
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📤 Upload PDFs")
        
        # File upload section
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            key="pdf_uploader",
            help="Upload one or more PDF files to process"
        )
        
        if uploaded_files:
            st.session_state.uploaded_files = uploaded_files
            
            # Display uploaded files
            ui_components.display_uploaded_files(uploaded_files)
            
            # Processing configuration
            st.markdown("### ⚙️ Processing Configuration")
            
            col_a, col_b = st.columns(2)
            with col_a:
                gpu_memory = st.slider("GPU Memory Utilization", 0.1, 0.9, 0.8, 0.1)
                temperature = st.slider("Model Temperature", 0.0, 1.0, 0.1, 0.1)
            
            with col_b:
                max_tokens = st.number_input("Max Tokens", 100, 4000, 2000, 100)
                batch_size = st.number_input("Batch Size", 1, 32, 4, 1)
            
            # Process button
            if st.button("🚀 Start Processing", type="primary", use_container_width=True):
                process_files(uploaded_files, gpu_memory, temperature, max_tokens, batch_size)
    
    with col2:
        st.markdown("### 📊 Results")
        
        if st.session_state.processing_complete and st.session_state.results_data is not None:
            # Display results
            ui_components.display_results(st.session_state.results_data)
            
            # Download options
            ui_components.render_download_section(st.session_state.results_data)
        
        elif len(st.session_state.processing_logs) > 0:
            # Show processing logs
            ui_components.display_processing_logs()
        
        else:
            st.info("👆 Upload PDF files and click 'Start Processing' to see results here")

def process_files(uploaded_files, gpu_memory, temperature, max_tokens, batch_size):
    """Process uploaded PDF files"""
    
    if not uploaded_files:
        st.error("No files uploaded!")
        return
    
    # Create temporary directories
    temp_dir = tempfile.mkdtemp()
    input_dir = Path(temp_dir) / "input"
    output_dir = Path(temp_dir) / "output"
    input_dir.mkdir(exist_ok=True)
    output_dir.mkdir(exist_ok=True)
    
    st.session_state.temp_dir = temp_dir
    
    try:
        # Initialize file handler and processor
        file_handler = FileHandler()
        processor = PDFProcessor()
        
        # Save uploaded files to temp directory
        with st.spinner("Saving uploaded files..."):
            file_paths = file_handler.save_uploaded_files(uploaded_files, input_dir)
            st.session_state.processing_logs.append(f"Saved {len(file_paths)} files to temporary directory")
        
        # Update processor settings
        processor.update_settings(
            input_dir=str(input_dir),
            output_dir=str(output_dir),
            gpu_memory=gpu_memory,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Process files with progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_container = st.container()
        
        # Custom callback for progress updates
        def progress_callback(current, total, message):
            progress = current / total if total > 0 else 0
            progress_bar.progress(progress)
            status_text.text(f"Processing: {message} ({current}/{total})")
            st.session_state.processing_logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
            
            # Update logs in real-time
            with log_container:
                with st.expander("📜 Processing Logs", expanded=True):
                    for log in st.session_state.processing_logs[-10:]:  # Show last 10 logs
                        st.text(log)
        
        # Start processing
        results = processor.process_documents(progress_callback=progress_callback)
        
        # Load results
        combined_csv = output_dir / "output_pdf.csv"
        if combined_csv.exists():
            df = pd.read_csv(combined_csv)
            st.session_state.results_data = df
            st.session_state.processing_complete = True
            
            # Success message
            st.success(f"✅ Processing completed! Found {len(df)} records.")
            
            # Auto-refresh to show results
            st.rerun()
        else:
            st.error("❌ Processing completed but no results file found!")
            
    except Exception as e:
        st.error(f"❌ Error during processing: {str(e)}")
        st.session_state.processing_logs.append(f"ERROR: {str(e)}")
    
    finally:
        # Cleanup temp directory after a delay (handled by the system)
        pass

if __name__ == "__main__":
    main()
