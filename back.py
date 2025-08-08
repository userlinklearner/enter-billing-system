"""
Enter Billing Automation System - Simple & Robust Version
Focus on clarity, usability, and reliability
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os

# ============================================================================
# CONFIGURATION SECTION - Easy to modify without touching the code
# ============================================================================

CONFIG = {
    'TAX_RATE': 0.065,  # 6.5% tax retention
    'USD_EXCHANGE_RATE': 5.5,  # Current USD to BRL rate
    'OUTPUT_DIR': 'billing_output',
    'MONTH_NAMES': {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    },
    # Email configuration
    'EMAIL': {
        'SMTP_SERVER': 'smtp.gmail.com',
        'SMTP_PORT': 587,
        'SENDER_EMAIL': 'billing@enter.com',  # Configure with your email
        'SENDER_PASSWORD': '',  # Use app password
        'SENDER_NAME': 'Enter Billing Team'
    },
    # Client email contacts
    'CLIENT_EMAILS': {
        'mercado livre': 'contato@mercadolivre.com.br',
        'santander': 'billing@santander.com.br',
        'airbnb': 'billing@airbnb.com',
        'agibank': 'financeiro@agibank.com.br',
        'itaú': 'cobranca@itau.com.br',
        'itau': 'cobranca@itau.com.br'
    },
    # Bank details for payment
    'BANK_INFO': {
        'BANK': 'Banco do Brasil',
        'AGENCY': '1234-5',
        'ACCOUNT': '12345-6',
        'PIX': 'billing@enter.com'
    }
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def setup_output_directory():
    """Create output directory and return Path object."""
    output_dir = Path(CONFIG['OUTPUT_DIR'])
    output_dir.mkdir(exist_ok=True)
    
    # Create subdirectories for better organization
    (output_dir / 'pdfs').mkdir(exist_ok=True)
    (output_dir / 'excel').mkdir(exist_ok=True)
    (output_dir / 'summary').mkdir(exist_ok=True)
    
    return output_dir

def format_currency(value):
    """Format value as Brazilian currency."""
    return f"R$ {value:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')

def validate_file_exists(file_path):
    """Check if the input file exists."""
    if not Path(file_path).exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    return True

# ============================================================================
# DATA LOADING FUNCTIONS
# ============================================================================

def load_consumption_data(file_path):
    """Load consumption data with error handling."""
    try:
        df = pd.read_excel(file_path, sheet_name='Consumo de Maio')
        
        # Data validation
        if 'customer_name' not in df.columns:
            raise ValueError("Column 'customer_name' not found in consumption data")
        
        # Clean data
        df['customer_name'] = df['customer_name'].str.strip()
        
        print(f"✓ Loaded {len(df)} records from consumption data")
        return df
    except Exception as e:
        print(f"✗ Error loading consumption data: {e}")
        raise

def get_client_cases(consumption_df):
    """Group cases by client with summary statistics."""
    client_groups = {}
    
    for client, group in consumption_df.groupby('customer_name'):
        client_groups[client] = group
        
    # Print summary
    print(f"✓ Found {len(client_groups)} clients to process")
    return client_groups

# ============================================================================
# PRICING FUNCTIONS
# ============================================================================

def get_pricing_rules(file_path, client, month):
    """
    Retrieve pricing rules with better error handling and client name flexibility.
    """
    try:
        # Handle client name variations
        client_mapping = {
            'mercado livre': 'MercadoLibre',
            'mercadolibre': 'MercadoLibre',
            'santander': 'Santander',
            'airbnb': 'Airbnb',
            'agibank': 'Agibank',
            'itaú': 'Itau',
            'itau': 'Itau'
        }
        
        client_lower = client.lower()
        sheet_name = client_mapping.get(client_lower, None)
        
        if sheet_name == 'MercadoLibre':
            sheet = pd.read_excel(file_path, sheet_name='MercadoLibre', header=None)
            rate = float(sheet.iloc[2, 1])  # B3
            month_col = min(3 + month, sheet.shape[1] - 1)  # Protect against out of bounds
            min_consumption = float(sheet.iloc[2, month_col])
            return {
                'type': 'fixed_with_minimum',
                'rate': rate,
                'min_consumption': min_consumption,
                'description': f'Fixo {format_currency(rate)}/caso, mínimo {min_consumption} casos'
            }
            
        elif sheet_name == 'Santander':
            sheet = pd.read_excel(file_path, sheet_name='Santander', header=None)
            tiers = []
            for row in range(10, min(30, len(sheet))):  # Limit rows to check
                try:
                    min_val = float(sheet.iloc[row, 0])
                    max_val = sheet.iloc[row, 1]
                    rate = float(sheet.iloc[row, 2])
                    if pd.isna(min_val) or pd.isna(rate):
                        break
                    max_val = float(max_val) if not pd.isna(max_val) else float('inf')
                    tiers.append({'min': min_val, 'max': max_val, 'rate': rate})
                except:
                    break
            return {
                'type': 'tiered',
                'tiers': tiers,
                'description': f'Modelo regressivo com {len(tiers)} faixas'
            }
            
        elif sheet_name == 'Airbnb':
            sheet = pd.read_excel(file_path, sheet_name='Airbnb', header=None)
            rate = float(sheet.iloc[2, 1])  # B3
            return {
                'type': 'fixed_rate_usd',
                'rate': rate,
                'exchange_rate': CONFIG['USD_EXCHANGE_RATE'],
                'description': f'USD {rate}/caso (câmbio: {CONFIG["USD_EXCHANGE_RATE"]})'
            }
            
        elif sheet_name == 'Agibank':
            sheet = pd.read_excel(file_path, sheet_name='Agibank', header=None)
            tiers = []
            for row in range(10, min(30, len(sheet))):
                try:
                    min_val = float(sheet.iloc[row, 0])
                    max_val = sheet.iloc[row, 1]
                    rate = float(sheet.iloc[row, 2])
                    if pd.isna(min_val) or pd.isna(rate):
                        break
                    max_val = float(max_val) if not pd.isna(max_val) else float('inf')
                    tiers.append({'min': min_val, 'max': max_val, 'rate': rate})
                except:
                    break
            return {
                'type': 'tiered',
                'tiers': tiers,
                'description': f'Modelo regressivo com {len(tiers)} faixas'
            }
            
        elif sheet_name == 'Itau':
            return {
                'type': 'fixed_rate',
                'rate': 200,
                'description': 'Fixo R$ 200/caso'
            }
        else:
            # Default pricing for unknown clients
            print(f"⚠ No specific pricing found for {client}, using default")
            return {
                'type': 'fixed_rate',
                'rate': 150,
                'description': 'Preço padrão R$ 150/caso'
            }
            
    except Exception as e:
        print(f"⚠ Error getting pricing for {client}: {e}, using default")
        return {
            'type': 'fixed_rate',
            'rate': 150,
            'description': 'Preço padrão R$ 150/caso (erro na leitura)'
        }

def calculate_revenue(pricing_rules, num_cases):
    """Calculate revenue with detailed breakdown."""
    result = {
        'gross_revenue': 0,
        'calculation_details': '',
        'minimum_difference': None
    }
    
    if pricing_rules['type'] == 'fixed_with_minimum':
        rate = pricing_rules['rate']
        min_consumption = pricing_rules['min_consumption']
        calculated = num_cases * rate
        minimum = min_consumption * rate
        
        result['gross_revenue'] = max(calculated, minimum)
        result['calculation_details'] = f"{num_cases} casos × {format_currency(rate)}"
        
        if calculated < minimum:
            result['minimum_difference'] = minimum - calculated
            result['calculation_details'] += f" (mínimo aplicado: {format_currency(minimum)})"
        
    elif pricing_rules['type'] == 'tiered':
        tiers = pricing_rules['tiers']
        revenue = 0
        remaining = num_cases
        details = []
        
        for tier in tiers:
            if remaining <= 0:
                break
            tier_min = tier['min']
            tier_max = tier['max'] if tier['max'] is not None else float('inf')
            tier_size = tier_max - tier_min + 1 if tier_max != float('inf') else remaining
            cases_in_tier = min(remaining, tier_size)
            tier_revenue = cases_in_tier * tier['rate']
            revenue += tier_revenue
            
            if cases_in_tier > 0:
                details.append(f"{cases_in_tier} × {format_currency(tier['rate'])}")
            
            remaining -= cases_in_tier
        
        result['gross_revenue'] = revenue
        result['calculation_details'] = " + ".join(details)
        
    elif pricing_rules['type'] == 'fixed_rate':
        result['gross_revenue'] = num_cases * pricing_rules['rate']
        result['calculation_details'] = f"{num_cases} casos × {format_currency(pricing_rules['rate'])}"
        
    elif pricing_rules['type'] == 'fixed_rate_usd':
        rate_brl = pricing_rules['rate'] * pricing_rules['exchange_rate']
        result['gross_revenue'] = num_cases * rate_brl
        result['calculation_details'] = f"{num_cases} casos × USD {pricing_rules['rate']} × {pricing_rules['exchange_rate']}"
    
    # Calculate net revenue
    result['tax_amount'] = result['gross_revenue'] * CONFIG['TAX_RATE']
    result['net_revenue'] = result['gross_revenue'] - result['tax_amount']
    
    return result

# ============================================================================
# DOCUMENT GENERATION FUNCTIONS
# ============================================================================

def generate_enhanced_pdf(client, num_cases, revenue_data, pricing_rules, month, output_dir):
    """Generate a professional PDF invoice with all details."""
    pdf_path = output_dir / 'pdfs' / f"{client}_pre_invoice_{CONFIG['MONTH_NAMES'][month]}2025.pdf"
    
    doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=20
    )
    
    elements = []
    
    # Header
    elements.append(Paragraph("PRÉ-FATURAMENTO", title_style))
    elements.append(Paragraph(f"Mês de referência: {CONFIG['MONTH_NAMES'][month]}/2025", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Emissor
    elements.append(Paragraph("<b>EMISSOR – ENTER</b>", styles['Heading2']))
    elements.append(Paragraph("TALISMAN AI LTDA", styles['Normal']))
    elements.append(Paragraph("CNPJ: 00.000.000/0000-00", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    # Pagador
    elements.append(Paragraph(f"<b>PAGADOR – {client.upper()}</b>", styles['Heading2']))
    elements.append(Spacer(1, 20))
    
    # Services
    elements.append(Paragraph("<b>DESCRIÇÃO DOS SERVIÇOS</b>", styles['Heading2']))
    elements.append(Paragraph(f"Produção de {num_cases} contestações", styles['Normal']))
    elements.append(Paragraph(f"Modelo de precificação: {pricing_rules['description']}", styles['Normal']))
    elements.append(Spacer(1, 10))
    
    # Financial table
    financial_data = [
        ['Descrição', 'Valor'],
        ['Cálculo', revenue_data['calculation_details']],
        ['Valor Bruto', format_currency(revenue_data['gross_revenue'])],
        [f'Retenção ({CONFIG["TAX_RATE"]:.1%})', format_currency(revenue_data['tax_amount'])],
        ['Valor Líquido', format_currency(revenue_data['net_revenue'])]
    ]
    
    if revenue_data['minimum_difference']:
        financial_data.append(['Ajuste por mínimo', format_currency(revenue_data['minimum_difference'])])
    
    financial_table = Table(financial_data, colWidths=[3*inch, 2.5*inch])
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('LINEBELOW', (0, -2), (-1, -2), 2, colors.black),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))
    
    elements.append(financial_table)
    elements.append(Spacer(1, 20))
    
    # Payment info
    elements.append(Paragraph("<b>INFORMAÇÕES PARA PAGAMENTO</b>", styles['Heading3']))
    elements.append(Paragraph("<b>Vencimento:</b> Em até 30 dias após emissão da NF", styles['Normal']))
    elements.append(Paragraph("<b>Forma de Pagamento:</b> Transferência bancária - TED/PIX", styles['Normal']))
    elements.append(Spacer(1, 10))
    
    # Bank details table
    bank_data = [
        ['Dados Bancários', ''],
        ['Banco', CONFIG['BANK_INFO']['BANK']],
        ['Agência', CONFIG['BANK_INFO']['AGENCY']],
        ['Conta Corrente', CONFIG['BANK_INFO']['ACCOUNT']],
        ['PIX (E-mail)', CONFIG['BANK_INFO']['PIX']],
        ['Favorecido', 'TALISMAN AI LTDA']
    ]
    
    bank_table = Table(bank_data, colWidths=[2*inch, 3*inch])
    bank_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    
    elements.append(bank_table)
    elements.append(Spacer(1, 20))
    
    # Footer
    elements.append(Paragraph("<b>Observações:</b>", styles['Heading3']))
    elements.append(Paragraph("• Este documento é uma pré-fatura para fins de controle interno", styles['Normal']))
    elements.append(Paragraph("• A Nota Fiscal será emitida posteriormente", styles['Normal']))
    elements.append(Paragraph("• Em caso de dúvidas, entre em contato: billing@enter.com", styles['Normal']))
    
    doc.build(elements)
    return pdf_path

def generate_email_content(client, num_cases, revenue_data, month):
    """Generate email content for client billing."""
    subject = f"Enter - Pré-faturamento {CONFIG['MONTH_NAMES'][month]}/2025 - {client}"
    
    body = f"""
Prezados,

Segue em anexo o pré-faturamento referente aos serviços prestados pela Enter no mês de {CONFIG['MONTH_NAMES'][month]}/2025.

RESUMO DO PERÍODO:
• Cliente: {client}
• Período: {CONFIG['MONTH_NAMES'][month]}/2025
• Total de contestações: {num_cases:,}
• Valor bruto: {format_currency(revenue_data['gross_revenue'])}
• Valor líquido: {format_currency(revenue_data['net_revenue'])}

ANEXOS:
• Pré-faturamento (PDF)
• Detalhamento dos casos (Excel)

DADOS PARA PAGAMENTO:
• Banco: {CONFIG['BANK_INFO']['BANK']}
• Agência: {CONFIG['BANK_INFO']['AGENCY']}
• Conta: {CONFIG['BANK_INFO']['ACCOUNT']}
• PIX: {CONFIG['BANK_INFO']['PIX']}

Prazo de pagamento: 30 dias após emissão da Nota Fiscal.

Em caso de dúvidas, estamos à disposição.

Atenciosamente,
Equipe de Billing - Enter
billing@enter.com
"""
    
    return subject, body

def send_email(client, pdf_path, excel_path, revenue_data, num_cases, month):
    """Send automated email with billing documents."""
    try:
        # Get client email
        client_email = CONFIG['CLIENT_EMAILS'].get(client.lower())
        if not client_email:
            print(f"   ⚠ No email configured for {client}")
            return False
        
        # Email configuration check
        if not CONFIG['EMAIL']['SENDER_PASSWORD']:
            print(f"   ⚠ Email password not configured, skipping email for {client}")
            return False
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = f"{CONFIG['EMAIL']['SENDER_NAME']} <{CONFIG['EMAIL']['SENDER_EMAIL']}>"
        msg['To'] = client_email
        msg['Cc'] = CONFIG['EMAIL']['SENDER_EMAIL']  # CC to sender
        
        subject, body = generate_email_content(client, num_cases, revenue_data, month)
        msg['Subject'] = subject
        
        # Add body
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # Attach PDF
        with open(pdf_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {pdf_path.name}'
            )
            msg.attach(part)
        
        # Attach Excel
        with open(excel_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {excel_path.name}'
            )
            msg.attach(part)
        
        # Send email
        server = smtplib.SMTP(CONFIG['EMAIL']['SMTP_SERVER'], CONFIG['EMAIL']['SMTP_PORT'])
        server.starttls()
        server.login(CONFIG['EMAIL']['SENDER_EMAIL'], CONFIG['EMAIL']['SENDER_PASSWORD'])
        
        recipients = [client_email, CONFIG['EMAIL']['SENDER_EMAIL']]
        server.sendmail(CONFIG['EMAIL']['SENDER_EMAIL'], recipients, msg.as_string())
        server.quit()
        
        print(f"   ✓ Email sent to {client_email}")
        return True
        
    except Exception as e:
        print(f"   ✗ Email error for {client}: {e}")
        return False

# ============================================================================
# EXCEL GENERATION FUNCTION
# ============================================================================

def generate_excel(client, cases_df, month, output_dir):
    """Generate an Excel file with the client's case details."""
    excel_path = output_dir / 'excel' / f"{client}_detalhamento_{CONFIG['MONTH_NAMES'][month]}2025.xlsx"
    # Save the DataFrame to Excel
    cases_df.to_excel(excel_path, index=False)
    return excel_path

# ============================================================================
# MAIN PROCESSING FUNCTION
# ============================================================================

def process_billing(file_path='Base de Dados.xlsx', month=5, send_emails=False):
    """
    Main function with clear flow and progress tracking.
    """
    print("\n" + "="*60)
    print("SISTEMA DE BILLING AUTOMATIZADO - ENTER")
    print("="*60)
    print(f"Processando mês: {CONFIG['MONTH_NAMES'][month]}/2025")
    if send_emails:
        print("Modo: Processamento + Envio de Emails")
    else:
        print("Modo: Processamento apenas (sem emails)")
    print("="*60 + "\n")
    
    # Step 1: Setup
    print("1. Configurando ambiente...")
    validate_file_exists(file_path)
    output_dir = setup_output_directory()
    print(f"   ✓ Diretório de saída: {output_dir}\n")
    
    # Step 2: Load data
    print("2. Carregando dados...")
    consumption_df = load_consumption_data(file_path)
    client_cases = get_client_cases(consumption_df)
    print()
    
    # Step 3: Process each client
    print("3. Processando clientes...")
    all_results = []
    successful = 0
    failed = []
    emails_sent = 0
    
    for i, (client, cases) in enumerate(client_cases.items(), 1):
        try:
            print(f"   [{i}/{len(client_cases)}] {client}...", end=" ")
            
            num_cases = len(cases)
            pricing_rules = get_pricing_rules(file_path, client, month)
            revenue_data = calculate_revenue(pricing_rules, num_cases)
            
            # Generate documents
            pdf_path = generate_enhanced_pdf(client, num_cases, revenue_data, pricing_rules, month, output_dir)
            excel_path = generate_excel(client, cases, month, output_dir)
            
            # Send email if requested
            email_sent = False
            if send_emails:
                email_sent = send_email(client, pdf_path, excel_path, revenue_data, num_cases, month)
                if email_sent:
                    emails_sent += 1
            
            # Store results
            all_results.append({
                'Cliente': client,
                'Número de Casos': num_cases,
                'Modelo': pricing_rules['description'],
                'Receita Bruta': revenue_data['gross_revenue'],
                'Impostos': revenue_data['tax_amount'],
                'Receita Líquida': revenue_data['net_revenue'],
                'Diferença vs Mínimo': revenue_data.get('minimum_difference', 0),
                'PDF': pdf_path.name,
                'Excel': excel_path.name,
                'Email Enviado': '✓' if email_sent else '✗'
            })
            
            successful += 1
            print("✓")
            
        except Exception as e:
            failed.append((client, str(e)))
            print(f"✗ Erro: {e}")
    
    print()
    
    # Step 4: Generate summary
    print("4. Gerando resumo consolidado...")
    if all_results:
        summary_path = generate_billing_summary(all_results, month, output_dir)
        print(f"   ✓ Resumo salvo em: {summary_path}\n")
    
    # Step 5: Final report
    print("="*60)
    print("RESUMO DO PROCESSAMENTO")
    print("="*60)
    print(f"✓ Clientes processados: {successful}/{len(client_cases)}")
    
    if all_results:
        total_gross = sum(r['Receita Bruta'] for r in all_results)
        total_net = sum(r['Receita Líquida'] for r in all_results)
        total_cases = sum(r['Número de Casos'] for r in all_results)
        total_minimum_diff = sum(r['Diferença vs Mínimo'] for r in all_results)
        
        print(f"✓ Total de casos: {total_cases:,}")
        print(f"✓ Receita bruta total: {format_currency(total_gross)}")
        print(f"✓ Receita líquida total: {format_currency(total_net)}")
        if total_minimum_diff > 0:
            print(f"✓ Total acima do mínimo: {format_currency(total_minimum_diff)}")
    
    if send_emails:
        print(f"✓ Emails enviados: {emails_sent}/{successful}")
    
    if failed:
        print(f"\n✗ Clientes com erro: {len(failed)}")
        for client, error in failed:
            print(f"   - {client}: {error}")
    
    print("\n✓ Documentos gerados em:", output_dir)
    print("  - PDFs:", output_dir / 'pdfs')
    print("  - Excel:", output_dir / 'excel')
    print("  - Resumo:", output_dir / 'summary')
    print("="*60 + "\n")
    
    return all_results

# ============================================================================
# SUMMARY GENERATION FUNCTION
# ============================================================================

def generate_billing_summary(all_results, month, output_dir):
    """Generate a consolidated Excel summary of all client billings."""
    import pandas as pd
    summary_df = pd.DataFrame(all_results)
    summary_path = output_dir / 'summary' / f"Resumo_Billing_{CONFIG['MONTH_NAMES'][month]}2025.xlsx"
    summary_df.to_excel(summary_path, index=False)
    return summary_path

# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Simple execution - just run it!
    # For emails, change send_emails=True and configure email settings
    results = process_billing(file_path='Base de Dados.xlsx', month=5, send_emails=False)
    
    # Optional: Open output folder automatically (Windows)
    import platform
    import subprocess
    
    if platform.system() == 'Windows':
        subprocess.Popen(['explorer', CONFIG['OUTPUT_DIR']])
    elif platform.system() == 'Darwin':  # macOS
        subprocess.Popen(['open', CONFIG['OUTPUT_DIR']])
    elif platform.system() == 'Linux':
        subprocess.Popen(['xdg-open', CONFIG['OUTPUT_DIR']])