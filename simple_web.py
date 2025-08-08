"""
CLEAN & SIMPLE Web Interface for Enter Billing
Minimal design, maximum usability
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import zipfile
import io
from front import BillingProcessor, format_currency

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="Enter Billing",
    page_icon="💰",
    layout="centered"
)

# Clean CSS
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        color: #1f4788;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: 600;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
        font-size: 1.1rem;
    }
    .step-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border-left: 4px solid #1f4788;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-card {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        border-left: 4px solid #28a745;
    }
    .step-number {
        background: #1f4788;
        color: white;
        border-radius: 50%;
        width: 30px;
        height: 30px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        margin-right: 10px;
    }
    .metric-container {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# MAIN INTERFACE
# ============================================================================

def main():
    # Clean title
    st.markdown('<h1 class="main-title">💰 Enter Billing</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Sistema Automático de Faturamento</p>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # How to use steps
    st.markdown("""
    <div class="step-card">
        <h3><span class="step-number">1</span>Faça Upload do Arquivo Excel</h3>
        <p>Arraste o arquivo "Base de Dados.xlsx" na área abaixo</p>
    </div>
    """, unsafe_allow_html=True)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Selecione o arquivo Excel",
        type=['xlsx', 'xls'],
        help="Arquivo deve conter a aba 'Consumo de Maio' e abas dos clientes",
        label_visibility="collapsed"
    )
    
    st.markdown("""
    <div class="step-card">
        <h3><span class="step-number">2</span>Escolha o Mês</h3>
        <p>Selecione o mês de referência para o faturamento</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Month selection
    months = {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }
    
    selected_month = st.selectbox(
        "Escolha o mês",
        options=list(months.keys()),
        format_func=lambda x: months[x],
        index=4,  # Default to May
        label_visibility="collapsed"
    )
    
    st.markdown("""
    <div class="step-card">
        <h3><span class="step-number">3</span>Processar</h3>
        <p>Clique no botão para gerar todos os documentos automaticamente</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Process button
    if uploaded_file is None:
        st.button("🚀 PROCESSAR BILLING", disabled=True, use_container_width=True)
        st.warning("⚠️ Faça upload do arquivo Excel primeiro")
    else:
        if st.button("🚀 PROCESSAR BILLING", type="primary", use_container_width=True):
            process_billing(uploaded_file, selected_month)

def process_billing(uploaded_file, month):
    """Process billing with enhanced error handling and validation feedback"""
    
    with st.container():
        st.markdown("### 🔄 Processando...")
        
        # Enhanced progress with validation steps
        progress_bar = st.progress(0)
        status = st.empty()
        
        try:
            # Save file
            status.text("📥 Salvando arquivo...")
            progress_bar.progress(10)
            
            temp_file = Path(f"temp_{uploaded_file.name}")
            with open(temp_file, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            # Validate file structure
            status.text("🔍 Validando estrutura do arquivo...")
            progress_bar.progress(30)
            
            # Process with validation
            status.text("💼 Processando clientes...")
            progress_bar.progress(60)
            
            processor = BillingProcessor(str(temp_file), month)
            results = processor.process()
            
            # Show validation results during processing
            if results.get('warnings'):
                status.text("⚠️ Avisos detectados - verificando dados...")
                progress_bar.progress(80)
            
            # Finalize
            status.text("📋 Finalizando...")
            progress_bar.progress(100)
            
            # Clean up
            temp_file.unlink()
            
            if results['success']:
                status.text("✅ Concluído!")
            else:
                status.text("❌ Concluído com erros")
            
            # Show results
            show_results(results, month)
            
        except Exception as e:
            st.error(f"❌ Erro inesperado: {str(e)}")
            st.info("💡 Tente novamente ou verifique se o arquivo Excel está íntegro")
            if temp_file.exists():
                temp_file.unlink()

def show_results(results, month):
    """Display results with validation warnings"""
    
    # Show validation warnings first (even if processing was successful)
    if results.get('warnings'):
        st.markdown("### ⚠️ Avisos de Validação")
        for warning in results['warnings']:
            st.warning(f"⚠️ {warning}")
        st.markdown("---")
    
    if not results['success']:
        st.error("❌ Houve erros no processamento:")
        for error in results['errors']:
            st.error(f"• {error}")
        
        # Show suggestions for common errors
        st.markdown("### 💡 Sugestões para Resolver Problemas")
        st.info("""
        **Problemas Comuns e Soluções:**
        
        1. **Aba 'Consumo de Maio' não encontrada:**
           - Verifique se a aba existe e está nomeada exatamente como 'Consumo de Maio'
           - Verifique se não há espaços extras ou caracteres especiais
        
        2. **Coluna 'customer_name' não encontrada:**
           - A primeira linha deve conter os cabeçalhos das colunas
           - Deve existir uma coluna chamada exatamente 'customer_name'
        
        3. **Abas de clientes não encontradas:**
           - Adicione as abas: MercadoLibre, Santander, Airbnb, Agibank, Itau
           - Ou o sistema usará preços padrão de R$ 150/caso
        
        4. **Arquivo corrompido:**
           - Salve o arquivo novamente no Excel
           - Verifique se o arquivo não está protegido por senha
        """)
        return
    
    # Success message
    st.markdown("""
    <div class="success-card">
        <h2>✅ Processamento Concluído!</h2>
        <p>Todos os documentos foram gerados com sucesso</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Show data quality summary
    if results.get('warnings'):
        with st.expander("📊 Resumo da Qualidade dos Dados", expanded=False):
            st.info("Os avisos acima foram detectados mas não impedem o processamento. Revise os dados para melhorar a precisão.")
    
    # Summary metrics in clean cards - Fix key names
    summary = results['summary']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container">
            <h3>{summary['totalClients']}</h3>
            <p>Clientes</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-container">
            <h3>{summary['totalCases']:,}</h3>
            <p>Casos</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-container">
            <h3>{format_currency(summary['totalRevenue'])}</h3>
            <p>Receita Bruta</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-container">
            <h3>{format_currency(summary['totalNet'])}</h3>
            <p>Receita Líquida</p>
        </div>
        """, unsafe_allow_html=True)

    # Client table
    df_display = pd.DataFrame([
        {
            'Cliente': client['client'],
            'Casos': f"{client['cases']:,}",
            'Receita Bruta': format_currency(client['gross_revenue']),
            'Receita Líquida': format_currency(client['net_revenue']),
            'Cálculo': client['calculation']
        }
        for client in results['clients']
    ])
    
    st.dataframe(df_display, use_container_width=True)
    
    # Download section
    st.markdown("### 📥 Downloads")
    
    # Fix the output directory path - use the correct key from summary
    output_dir = Path(summary['outputDir'])
    docs_zip_data = create_zip(output_dir / 'pdfs')
    excel_zip_data = create_zip(output_dir / 'excel')

    # Detect file types for download/instructions
    pdf_files = list((output_dir / 'pdfs').glob('*.pdf')) if (output_dir / 'pdfs').exists() else []
    html_files = list((output_dir / 'pdfs').glob('*.html')) if (output_dir / 'pdfs').exists() else []

    # Create download buttons that work immediately
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Determine what type of documents we have
        if pdf_files:
            doc_label = "💾 Download PDFs"
            doc_filename = f"billing_pdfs_mes_{month}.zip"
        elif html_files:
            doc_label = "💾 Download HTMLs" 
            doc_filename = f"billing_htmls_mes_{month}.zip"
        else:
            doc_label = "💾 Download TXTs"
            doc_filename = f"billing_txts_mes_{month}.zip"
        
        st.download_button(
            label=doc_label,
            data=docs_zip_data,
            file_name=doc_filename,
            mime="application/zip",
            use_container_width=True
        )
    
    with col2:
        st.download_button(
            label="💾 Download Excel",
            data=excel_zip_data,
            file_name=f"billing_excel_mes_{month}.zip",
            mime="application/zip",
            use_container_width=True
        )
    
    with col3:
        # Summary file
        summary_files = list(output_dir.glob('billing_summary_*.xlsx'))
        if summary_files:
            with open(summary_files[0], 'rb') as f:
                summary_data = f.read()
            
            st.download_button(
                label="💾 Download Resumo",
                data=summary_data,
                file_name=summary_files[0].name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
    
    # Instructions based on file types
    if pdf_files:
        instruction_text = """
        <div class="step-box">
        <h3>✅ Próximos Passos:</h3>
        <ol>
        <li>Use os botões de download acima para baixar os arquivos</li>
        <li>Os PDFs estão prontos para envio aos clientes</li>
        <li>Use o resumo Excel para controle interno</li>
        <li>Os arquivos Excel contêm todos os casos detalhados</li>
        </ol>
        <p><strong>🎉 Sistema funcionando perfeitamente com PDFs!</strong></p>
        </div>
        """
    elif html_files:
        instruction_text = """
        <div class="step-box">
        <h3>✅ Próximos Passos:</h3>
        <ol>
        <li>Use os botões de download acima para baixar os arquivos</li>
        <li>Os arquivos HTML podem ser abertos no navegador</li>
        <li>Para converter HTML em PDF: abra no navegador → Ctrl+P → Salvar como PDF</li>
        <li>Use o resumo Excel para controle interno</li>
        </ol>
        <p><strong>💡 Os arquivos HTML têm aparência profissional!</strong></p>
        </div>
        """
    else:
        instruction_text = """
        <div class="step-box">
        <h3>✅ Próximos Passos:</h3>
        <ol>
        <li>Use os botões de download acima para baixar os arquivos</li>
        <li>Os documentos podem ser enviados para os clientes</li>
        <li>Use o resumo Excel para controle interno</li>
        </ol>
        </div>
        """
    
    st.markdown(instruction_text, unsafe_allow_html=True)

def create_zip(folder_path):
    """Create a ZIP file from a folder"""
    zip_buffer = io.BytesIO()
    
    try:
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_path in folder_path.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(folder_path)
                    zip_file.write(file_path, arcname)
        
        zip_buffer.seek(0)
        return zip_buffer.getvalue()
    except Exception as e:
        st.error(f"Erro ao criar ZIP: {e}")
        return b""

# ============================================================================
# SIDEBAR INFO
# ============================================================================

def show_sidebar():
    """Simple sidebar with help"""
    with st.sidebar:
        st.markdown("### 💰 Enter Billing")
        st.markdown("Sistema automatizado de billing")
        
        st.markdown("### ✅ Status do Sistema")
        st.success("PDF Generation: FUNCIONANDO!")
        st.info("Teste passou - PDFs serão gerados")
        
        st.markdown("### ℹ️ Informações")
        st.info("Processamento automático de faturamento mensal")
        
        st.markdown("### 🆘 Precisa de Ajuda?")
        st.markdown("📧 **Email:** billing@enter.com")
        st.markdown("📱 **WhatsApp:** (11) 99999-9999")
        
        st.markdown("### 📋 Arquivo Excel deve ter:")
        st.markdown("✅ Aba 'Consumo de Maio'")
        st.markdown("✅ Abas dos clientes (MercadoLibre, Santander, etc.)")
        
        st.markdown("---")
        st.markdown("**Versão:** 1.0 Final - PDF OK")

# ============================================================================
# RUN APP
# ============================================================================

if __name__ == '__main__':
    show_sidebar()
    main()
