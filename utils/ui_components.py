import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

class UIComponents:
    """Reusable UI components for the Streamlit app"""
    
    def render_header(self):
        """Render the main header"""
        st.markdown("""
        <div style="text-align: center;">
            <h1>📄 PDF Invoice Processor</h1>
            <p style="font-size: 18px; color: #666;">
                AI-powered document processing for logistics and invoices
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
    
    def render_sidebar(self):
        """Render sidebar with information and settings"""
        with st.sidebar:
            st.markdown("### ℹ️ About")
            st.markdown("""
            This application processes PDF documents containing:
            - **Invoice data** (numbers, dates, values)
            - **Product information** (descriptions, quantities)
            - **Logistics data** (LR numbers, dimensions, weights)
            """)
            
            st.markdown("### 🔧 Features")
            st.markdown("""
            - ✅ Multi-PDF batch processing
            - ✅ AI-powered data extraction
            - ✅ Structured CSV output
            - ✅ Real-time progress tracking
            - ✅ Downloadable results
            """)
            
            st.markdown("### 📊 Processing Stats")
            if hasattr(st.session_state, 'results_data') and st.session_state.results_data is not None:
                df = st.session_state.results_data
                st.metric("Total Records", len(df))
                st.metric("Unique LR Numbers", df['LR Number'].nunique())
                st.metric("Unique Invoices", df['Invoice_Number'].nunique())
    
    def display_uploaded_files(self, uploaded_files):
        """Display list of uploaded files"""
        st.markdown("**📁 Uploaded Files:**")
        
        for i, file in enumerate(uploaded_files):
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.text(f"📄 {file.name}")
            with col2:
                st.text(f"{file.size / 1024:.1f} KB")
            with col3:
                st.text("✅ Ready")
        
        st.success(f"✅ {len(uploaded_files)} files ready for processing")
    
    def display_results(self, df: pd.DataFrame):
        """Display processing results"""
        if df is None or df.empty:
            st.warning("No results to display")
            return
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", len(df))
        with col2:
            st.metric("Unique LR Numbers", df['LR Number'].nunique())
        with col3:
            st.metric("Unique Invoices", df['Invoice_Number'].nunique())
        with col4:
            st.metric("Unique Products", df['Part No'].nunique())
        
        # Data preview
        st.markdown("**📋 Data Preview:**")
        st.dataframe(
            df.head(100),  # Show first 100 rows
            use_container_width=True,
            hide_index=True
        )
        
        # Show data distribution
        if len(df) > 0:
            self.show_data_visualizations(df)
    
    def show_data_visualizations(self, df: pd.DataFrame):
        """Show data visualizations"""
        st.markdown("**📈 Data Analysis:**")
        
        tab1, tab2, tab3 = st.tabs(["📊 Overview", "💰 Invoice Values", "📦 Products"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                # LR Number distribution
                lr_counts = df['LR Number'].value_counts().head(10)
                fig = px.bar(
                    x=lr_counts.values,
                    y=lr_counts.index,
                    orientation='h',
                    title="Top 10 LR Numbers by Record Count"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Records per filename
                file_counts = df['Filename'].value_counts().head(10)
                fig = px.pie(
                    values=file_counts.values,
                    names=file_counts.index,
                    title="Records Distribution by File"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            # Invoice value analysis
            if 'Invoice Value' in df.columns:
                df_clean = df.dropna(subset=['Invoice Value'])
                if len(df_clean) > 0:
                    fig = px.histogram(
                        df_clean,
                        x='Invoice Value',
                        title="Invoice Value Distribution"
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            # Product analysis
            if 'Product Desc' in df.columns:
                product_counts = df['Product Desc'].value_counts().head(15)
                fig = px.bar(
                    x=product_counts.values,
                    y=product_counts.index,
                    orientation='h',
                    title="Top 15 Products by Frequency"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def display_processing_logs(self):
        """Display processing logs"""
        st.markdown("**📜 Processing Logs:**")
        
        # Create a scrollable container for logs
        with st.container():
            for log in reversed(st.session_state.processing_logs[-20:]):  # Show last 20 logs
                if "ERROR" in log:
                    st.error(log)
                elif "SUCCESS" in log or "✅" in log:
                    st.success(log)
                else:
                    st.info(log)
    
    def render_download_section(self, df: pd.DataFrame):
        """Render download options"""
        st.markdown("**💾 Download Options:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Download CSV
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"invoice_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # Download Excel
            excel_buffer = self._df_to_excel(df)
            st.download_button(
                label="📥 Download Excel",
                data=excel_buffer,
                file_name=f"invoice_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    def _df_to_excel(self, df: pd.DataFrame) -> bytes:
        """Convert DataFrame to Excel bytes"""
        import io
        buffer = io.BytesIO()
        
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Invoice Data')
        
        buffer.seek(0)
        return buffer.read()
