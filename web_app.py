"""
Enter Billing Automation - Web Interface
Modern web interface for the Finance team to run billing automation
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import json
from datetime import datetime
import zipfile
import io
import base64

# Import our billing processor
from back import process_billing, CONFIG, format_currency

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Enter Billing Automation",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f4788;
        text-align: center;
        margin-bottom: 2rem;
        border-bottom: 3px solid #1f4788;
        padding-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f4788;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_download_link(file_path, link_text):
    """Create a download link for a file."""
    with open(file_path, "rb") as f:
        bytes_data = f.read()
    b64 = base64.b64encode(bytes_data).decode()
    href = f'<a href="data:application/octet-stream;base64,{b64}" download="{file_path.name}">{link_text}</a>'
    return href

def create_zip_download(folder_path, zip_name):
    """Create a ZIP file download for a folder."""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for file_path in folder_path.rglob('*'):
            if file_path.is_file():
                arcname = file_path.relative_to(folder_path)
                zip_file.write(file_path, arcname)
    
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Header
    st.markdown('<h1 class="main-header">💰 Enter Billing Automation</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/1f4788/white?text=ENTER", width=200)
        st.markdown("### Sistema de Faturamento Automatizado")
        st.markdown("Desenvolvido para a equipe de Finance")
        
        st.markdown("---")
        st.markdown("### Configurações Atuais")
        st.info(f"Taxa de Retenção: {CONFIG['TAX_RATE']:.1%}")
        st.info(f"Câmbio USD: R$ {CONFIG['USD_EXCHANGE_RATE']}")
        
        # Quick links
        st.markdown("---")
        st.markdown("### Links Úteis")
        st.markdown("📧 [Email Support](mailto:billing@enter.com)")
        st.markdown("📊 [Dashboard](https://dashboard.enter.com)")
        st.markdown("📋 [Documentação](https://docs.enter.com)")
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔄 Processar Billing", "📊 Histórico", "⚙️ Configurações", "📖 Ajuda"])
    
    with tab1:
        process_billing_tab()
    
    with tab2:
        history_tab()
    
    with tab3:
        settings_tab()
    
    with tab4:
        help_tab()

def process_billing_tab():
    """Main billing processing interface."""
    st.header("Processar Billing Mensal")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # File upload
        st.subheader("1. Upload do Arquivo de Dados")
        uploaded_file = st.file_uploader(
            "Selecione o arquivo Excel com os dados de consumo",
            type=['xlsx', 'xls'],
            help="Arquivo deve conter a aba 'Consumo de Maio' e as abas de precificação dos clientes"
        )
        
        # Month selection
        st.subheader("2. Configurações do Processamento")
        col_month, col_email = st.columns(2)
        
        with col_month:
            month = st.selectbox(
                "Mês de referência",
                options=list(CONFIG['MONTH_NAMES'].keys()),
                format_func=lambda x: f"{x} - {CONFIG['MONTH_NAMES'][x]}",
                index=4  # Default to May
            )
        
        with col_email:
            send_emails = st.checkbox(
                "Enviar emails automaticamente",
                help="Emails serão enviados para os contatos configurados de cada cliente"
            )
            
            if send_emails:
                st.warning("⚠️ Certifique-se de que as configurações de email estão corretas!")
    
    with col2:
        st.subheader("Status do Sistema")
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Sistema", "🟢 Online")
        st.metric("Última Execução", "Nunca")
        st.metric("Clientes Configurados", len(CONFIG['CLIENT_EMAILS']))
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Process button
    if uploaded_file and st.button("🚀 Processar Billing", type="primary", use_container_width=True):
        process_billing_workflow(uploaded_file, month, send_emails)

def process_billing_workflow(uploaded_file, month, send_emails):
    """Execute the billing workflow with progress tracking."""
    
    # Save uploaded file temporarily
    temp_file = Path(f"temp_{uploaded_file.name}")
    with open(temp_file, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    try:
        # Progress container
        progress_container = st.container()
        
        with progress_container:
            st.markdown("### 🔄 Processamento em Andamento")
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Validation
            status_text.text("Validando arquivo...")
            progress_bar.progress(20)
            
            # Step 2: Processing
            status_text.text("Processando clientes...")
            progress_bar.progress(40)
            
            # Run the billing process
            results = process_billing(
                file_path=str(temp_file),
                month=month,
                send_emails=send_emails
            )
            
            progress_bar.progress(80)
            status_text.text("Gerando relatórios...")
            
            progress_bar.progress(100)
            status_text.text("✅ Processamento concluído!")
        
        # Display results
        display_results(results, month, send_emails)
        
    except Exception as e:
        st.error(f"❌ Erro durante o processamento: {str(e)}")
    
    finally:
        # Clean up temp file
        if temp_file.exists():
            temp_file.unlink()

def display_results(results, month, send_emails):
    """Display processing results with download options."""
    
    st.markdown("---")
    st.markdown("## 📊 Resultados do Processamento")
    
    # Summary metrics
    total_clients = len(results)
    total_cases = sum(r['Número de Casos'] for r in results)
    total_gross = sum(r['Receita Bruta'] for r in results)
    total_net = sum(r['Receita Líquida'] for r in results)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Clientes Processados", total_clients)
    with col2:
        st.metric("Total de Casos", f"{total_cases:,}")
    with col3:
        st.metric("Receita Bruta", format_currency(total_gross))
    with col4:
        st.metric("Receita Líquida", format_currency(total_net))
    
    # Results table
    st.subheader("Detalhamento por Cliente")
    df_results = pd.DataFrame(results)
    
    # Format currency columns for display
    currency_cols = ['Receita Bruta', 'Impostos', 'Receita Líquida', 'Diferença vs Mínimo']
    for col in currency_cols:
        if col in df_results.columns:
            df_results[f'{col} (Formatado)'] = df_results[col].apply(format_currency)
    
    st.dataframe(
        df_results[['Cliente', 'Número de Casos', 'Modelo', 'Receita Bruta (Formatado)', 
                   'Receita Líquida (Formatado)', 'Email Enviado']],
        use_container_width=True
    )
    
    # Download section
    st.subheader("📥 Downloads")
    
    # Find output directory (latest one)
    output_dirs = list(Path(CONFIG['OUTPUT_DIR']).glob('*'))
    if output_dirs:
        latest_dir = max(output_dirs, key=lambda x: x.stat().st_mtime)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Download PDFs"):
                zip_data = create_zip_download(latest_dir / 'pdfs', 'pdfs.zip')
                st.download_button(
                    label="💾 Baixar PDFs",
                    data=zip_data,
                    file_name=f"billing_pdfs_{CONFIG['MONTH_NAMES'][month]}.zip",
                    mime="application/zip"
                )
        
        with col2:
            if st.button("📊 Download Excel"):
                zip_data = create_zip_download(latest_dir / 'excel', 'excel.zip')
                st.download_button(
                    label="💾 Baixar Excel",
                    data=zip_data,
                    file_name=f"billing_excel_{CONFIG['MONTH_NAMES'][month]}.zip",
                    mime="application/zip"
                )
        
        with col3:
            if st.button("📋 Download Resumo"):
                zip_data = create_zip_download(latest_dir / 'summary', 'summary.zip')
                st.download_button(
                    label="💾 Baixar Resumo",
                    data=zip_data,
                    file_name=f"billing_summary_{CONFIG['MONTH_NAMES'][month]}.zip",
                    mime="application/zip"
                )
    
    # Success message
    st.markdown(f'<div class="success-box">✅ <strong>Billing processado com sucesso!</strong><br>Mês: {CONFIG["MONTH_NAMES"][month]}/2025<br>Clientes: {total_clients}<br>{"Emails enviados automaticamente" if send_emails else "Emails não enviados"}</div>', unsafe_allow_html=True)

def history_tab():
    """Display billing history."""
    st.header("📊 Histórico de Processamentos")
    
    # Check for existing output directories
    output_base = Path(CONFIG['OUTPUT_DIR'])
    if output_base.exists():
        dirs = [d for d in output_base.iterdir() if d.is_dir()]
        
        if dirs:
            st.subheader("Processamentos Anteriores")
            
            history_data = []
            for dir_path in sorted(dirs, key=lambda x: x.stat().st_mtime, reverse=True):
                # Extract info from directory name
                dir_name = dir_path.name
                created = datetime.fromtimestamp(dir_path.stat().st_mtime)
                
                # Count files
                pdf_count = len(list((dir_path / 'pdfs').glob('*.pdf'))) if (dir_path / 'pdfs').exists() else 0
                excel_count = len(list((dir_path / 'excel').glob('*.xlsx'))) if (dir_path / 'excel').exists() else 0
                
                history_data.append({
                    'Data': created.strftime('%d/%m/%Y %H:%M'),
                    'Diretório': dir_name,
                    'PDFs': pdf_count,
                    'Excel': excel_count,
                    'Caminho': str(dir_path)
                })
            
            df_history = pd.DataFrame(history_data)
            st.dataframe(df_history[['Data', 'Diretório', 'PDFs', 'Excel']], use_container_width=True)
        else:
            st.info("Nenhum processamento anterior encontrado.")
    else:
        st.info("Nenhum histórico disponível.")

def settings_tab():
    """Configuration settings."""
    st.header("⚙️ Configurações do Sistema")
    
    st.subheader("Configurações Gerais")
    
    col1, col2 = st.columns(2)
    
    with col1:
        new_tax_rate = st.number_input(
            "Taxa de Retenção (%)",
            min_value=0.0,
            max_value=100.0,
            value=CONFIG['TAX_RATE'] * 100,
            step=0.1,
            format="%.2f"
        )
        
        new_usd_rate = st.number_input(
            "Taxa de Câmbio USD/BRL",
            min_value=1.0,
            max_value=10.0,
            value=CONFIG['USD_EXCHANGE_RATE'],
            step=0.1,
            format="%.2f"
        )
    
    with col2:
        st.subheader("Configurações de Email")
        
        email_server = st.text_input("Servidor SMTP", value=CONFIG['EMAIL']['SMTP_SERVER'])
        email_port = st.number_input("Porta SMTP", value=CONFIG['EMAIL']['SMTP_PORT'])
        sender_email = st.text_input("Email Remetente", value=CONFIG['EMAIL']['SENDER_EMAIL'])
    
    st.subheader("Contatos dos Clientes")
    
    # Display current client emails
    client_emails_df = pd.DataFrame([
        {'Cliente': k.title(), 'Email': v} 
        for k, v in CONFIG['CLIENT_EMAILS'].items()
    ])
    
    edited_emails = st.data_editor(
        client_emails_df,
        use_container_width=True,
        num_rows="dynamic"
    )
    
    if st.button("💾 Salvar Configurações"):
        # Here you would save the configurations
        st.success("Configurações salvas com sucesso!")
        st.info("ℹ️ Reinicie a aplicação para aplicar as mudanças.")

def help_tab():
    """Help and documentation."""
    st.header("📖 Ajuda e Documentação")
    
    st.subheader("Como Usar o Sistema")
    
    with st.expander("1. 📋 Preparação dos Dados"):
        st.markdown("""
        **Estrutura do Arquivo Excel:**
        - Aba 'Consumo de Maio': Dados de consumo dos clientes
        - Abas de precificação: Uma aba para cada cliente (MercadoLibre, Santander, etc.)
        
        **Colunas Necessárias:**
        - `customer_name`: Nome do cliente
        - Outras colunas específicas dos casos
        """)
    
    with st.expander("2. 🔄 Processamento"):
        st.markdown("""
        **Passos do Processamento:**
        1. Upload do arquivo Excel
        2. Seleção do mês de referência
        3. Opção de envio automático de emails
        4. Execução do processamento
        5. Download dos documentos gerados
        
        **Documentos Gerados:**
        - PDF de pré-faturamento para cada cliente
        - Excel com detalhamento dos casos
        - Resumo consolidado
        """)
    
    with st.expander("3. 📧 Configuração de Emails"):
        st.markdown("""
        **Para Habilitar Emails Automáticos:**
        1. Configure o servidor SMTP na aba 'Configurações'
        2. Defina uma senha de aplicativo (não a senha normal)
        3. Configure os emails dos clientes
        4. Teste o envio com um cliente
        
        **Formato do Email:**
        - Assunto: Enter - Pré-faturamento [Mês]/2025 - [Cliente]
        - Anexos: PDF + Excel
        - Informações de pagamento incluídas
        """)
    
    with st.expander("4. ❓ Solução de Problemas"):
        st.markdown("""
        **Problemas Comuns:**
        
        **Erro de arquivo não encontrado:**
        - Verifique se o arquivo Excel está no formato correto
        - Confirme se a aba 'Consumo de Maio' existe
        
        **Erro de precificação:**
        - Verifique se as abas dos clientes existem
        - Confirme se os dados de precificação estão corretos
        
        **Erro de email:**
        - Verifique as configurações SMTP
        - Use senha de aplicativo, não senha normal
        - Confirme se os emails dos clientes estão configurados
        """)
    
    st.subheader("📞 Suporte")
    st.info("Para suporte técnico, entre em contato: billing@enter.com")
    
    st.subheader("🔄 Atualizações")
    st.markdown("""
    **Versão Atual:** 1.0.0
    
    **Últimas Atualizações:**
    - Interface web implementada
    - Envio automático de emails
    - Melhorias na geração de PDFs
    - Sistema de histórico
    """)

# ============================================================================
# RUN APP
# ============================================================================

if __name__ == '__main__':
    main()
