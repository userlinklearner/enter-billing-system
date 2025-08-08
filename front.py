#!/usr/bin/env python3
"""
Enter Billing Automation - Backend Processor
This script runs on the server and processes billing requests from the web interface
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
import json
import sys
import hashlib
import os

# Try to import ReportLab with fallback
try:
    import os
    # Set environment variables before importing ReportLab
    os.environ['REPORTLAB_MD5_CACHE'] = '0'
    os.environ['REPORTLAB_DISABLE_MD5'] = '1'
    
    # Monkey patch hashlib before importing ReportLab
    import hashlib
    original_md5 = hashlib.md5
    
    def patched_md5(*args, **kwargs):
        # Remove problematic keyword arguments
        kwargs.pop('usedforsecurity', None)
        return original_md5(*args, **kwargs)
    
    hashlib.md5 = patched_md5
    
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    
    # Additional patching for ReportLab internals
    try:
        from reportlab.lib import utils
        if hasattr(utils, 'md5'):
            utils.md5 = patched_md5
    except:
        pass
    
    REPORTLAB_AVAILABLE = True
    print("✓ ReportLab loaded with MD5 patches")
        
except ImportError as e:
    print(f"Warning: ReportLab not available: {e}")
    REPORTLAB_AVAILABLE = False

# ============================================================================
# CONFIGURATION
# ============================================================================

CONFIG = {
    'TAX_RATE': 0.065,  # 6.5% tax
    'USD_RATE': 5.5,
    'OUTPUT_BASE': 'billing_output',
    'MONTHS': {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
        9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }
}

def format_currency(value):
    """Format value as Brazilian currency."""
    return f"R$ {value:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')

# ============================================================================
# MAIN PROCESSOR CLASS
# ============================================================================

class BillingProcessor:
    def __init__(self, excel_file, month):
        self.excel_file = excel_file
        self.month = int(month)
        self.month_name = CONFIG['MONTHS'][self.month]
        self.output_dir = self._setup_output_dir()
        self.results = {
            'success': True,
            'errors': [],
            'warnings': [],  # Add warnings list
            'summary': {},
            'clients': []
        }
        
    def _setup_output_dir(self):
        """Create organized output directories"""
        base = Path(CONFIG['OUTPUT_BASE'])
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = base / f'billing_{self.month_name}_{timestamp}'
        
        # Create subdirectories
        (output_dir / 'pdfs').mkdir(parents=True, exist_ok=True)
        (output_dir / 'excel').mkdir(parents=True, exist_ok=True)
        (output_dir / 'emails').mkdir(parents=True, exist_ok=True)
        
        return output_dir
    
    def process(self):
        """Main processing method with data validation"""
        try:
            # Step 1: Validate Excel file structure
            validation_result = self._validate_excel_file()
            if not validation_result['valid']:
                self.results['success'] = False
                self.results['errors'].extend(validation_result['errors'])
                return self.results
            
            # Add validation warnings to results
            self.results['warnings'].extend(validation_result['warnings'])
            
            # Step 2: Load data
            consumption_df = self._load_consumption_data()
            
            # Step 3: Validate consumption data
            data_validation = self._validate_consumption_data(consumption_df)
            self.results['warnings'].extend(data_validation['warnings'])
            if data_validation['critical_errors']:
                self.results['errors'].extend(data_validation['critical_errors'])
                self.results['success'] = False
                return self.results
            
            # Step 4: Process each client
            client_results = []
            total_cases = 0
            total_gross = 0
            total_net = 0
            
            for client_name, cases_df in consumption_df.groupby('customer_name'):
                try:
                    result = self._process_client(client_name, cases_df)
                    client_results.append(result)
                    total_cases += result['cases']
                    total_gross += result['gross_revenue']
                    total_net += result['net_revenue']
                except Exception as e:
                    self.results['errors'].append(f"Error processing {client_name}: {str(e)}")
                    
            # Update results
            self.results['summary'] = {
                'totalClients': len(client_results),
                'totalCases': total_cases,
                'totalRevenue': total_gross,
                'totalNet': total_net,
                'outputDir': str(self.output_dir)
            }
            self.results['clients'] = client_results
            
            # Generate summary
            self._generate_summary()
            
        except Exception as e:
            self.results['success'] = False
            self.results['errors'].append(str(e))
            
        return self.results
    
    def _load_consumption_data(self):
        """Load and validate consumption data"""
        df = pd.read_excel(self.excel_file, sheet_name='Consumo de Maio')
        df['customer_name'] = df['customer_name'].str.strip()
        return df
    
    def _get_pricing(self, client_name):
        """Get pricing rules for a client"""
        # Map client names to sheet names
        client_map = {
            'mercado livre': 'MercadoLibre',
            'santander': 'Santander',
            'airbnb': 'Airbnb',
            'agibank': 'Agibank',
            'itaú': 'Itau',
            'itau': 'Itau'
        }
        
        client_lower = client_name.lower()
        
        # Find matching client
        for key, sheet_name in client_map.items():
            if key in client_lower:
                return self._load_pricing_from_sheet(sheet_name)
        
        # Default pricing
        return {'type': 'fixed', 'rate': 150}
    
    def _load_pricing_from_sheet(self, sheet_name):
        """Load specific pricing from Excel sheet"""
        try:
            if sheet_name == 'MercadoLibre':
                sheet = pd.read_excel(self.excel_file, sheet_name=sheet_name, header=None)
                rate = float(sheet.iloc[2, 1])
                month_col = min(3 + self.month, sheet.shape[1] - 1)
                min_consumption = float(sheet.iloc[2, month_col])
                return {'type': 'minimum', 'rate': rate, 'minimum': min_consumption}
                
            elif sheet_name in ['Santander', 'Agibank']:
                sheet = pd.read_excel(self.excel_file, sheet_name=sheet_name, header=None)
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
                return {'type': 'tiered', 'tiers': tiers}
                
            elif sheet_name == 'Airbnb':
                sheet = pd.read_excel(self.excel_file, sheet_name=sheet_name, header=None)
                rate = float(sheet.iloc[2, 1])
                return {'type': 'usd', 'rate': rate, 'usd_rate': CONFIG['USD_RATE']}
                
            elif sheet_name == 'Itau':
                return {'type': 'fixed', 'rate': 200}
                
        except Exception as e:
            print(f"Error loading pricing for {sheet_name}: {e}")
            
        return {'type': 'fixed', 'rate': 150}
    
    def _calculate_revenue(self, pricing, num_cases):
        """Calculate revenue based on pricing model"""
        if pricing['type'] == 'fixed':
            gross = num_cases * pricing['rate']
            return gross, f"{num_cases} casos × {format_currency(pricing['rate'])}"
            
        elif pricing['type'] == 'minimum':
            calculated = num_cases * pricing['rate']
            minimum = pricing['minimum'] * pricing['rate']
            gross = max(calculated, minimum)
            details = f"{num_cases} casos × {format_currency(pricing['rate'])}"
            if calculated < minimum:
                details += f" (mínimo: {format_currency(minimum)})"
            return gross, details
            
        elif pricing['type'] == 'tiered':
            gross = 0
            remaining = num_cases
            details = []
            
            for tier in pricing['tiers']:
                if remaining <= 0:
                    break
                tier_min = tier['min']
                tier_max = tier['max'] if tier['max'] != float('inf') else remaining
                cases_in_tier = min(remaining, tier_max - tier_min + 1)
                tier_revenue = cases_in_tier * tier['rate']
                gross += tier_revenue
                details.append(f"{cases_in_tier} × {format_currency(tier['rate'])}")
                remaining -= cases_in_tier
                
            return gross, " + ".join(details)
            
        elif pricing['type'] == 'usd':
            rate_brl = pricing['rate'] * pricing['usd_rate']
            gross = num_cases * rate_brl
            details = f"{num_cases} casos × USD {pricing['rate']} × {pricing['usd_rate']}"
            return gross, details
            
        return 0, "Erro no cálculo"
    
    def _process_client(self, client_name, cases_df):
        """Process a single client"""
        num_cases = len(cases_df)
        pricing = self._get_pricing(client_name)
        gross_revenue, calculation_details = self._calculate_revenue(pricing, num_cases)
        
        # Calculate taxes and net
        tax_amount = gross_revenue * CONFIG['TAX_RATE']
        net_revenue = gross_revenue - tax_amount
        
        # Generate documents
        pdf_path = self._generate_pdf(client_name, num_cases, gross_revenue, net_revenue, calculation_details)
        excel_path = self._generate_excel(client_name, cases_df)
        
        return {
            'client': client_name,
            'cases': num_cases,
            'gross_revenue': gross_revenue,  # Fixed key name
            'net_revenue': net_revenue,      # Fixed key name
            'tax_amount': tax_amount,        # Fixed key name
            'calculation': calculation_details,
            'pdf_path': str(pdf_path),       # Fixed key name
            'excel_path': str(excel_path)    # Fixed key name
        }
    
    def _try_pdf_generation_strategy1(self, pdf_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
        """Strategy 1: Full-featured PDF with the proven working approach"""
        # Use the exact same approach that worked in pdf_test.py
        try:
            doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
            styles = getSampleStyleSheet()
            elements = []
            
            # Header
            elements.append(Paragraph("PRÉ-FATURAMENTO", styles['Title']))
            elements.append(Paragraph(f"Mês: {self.month_name}/2025", styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Client info
            elements.append(Paragraph(f"<b>Cliente:</b> {client_name}", styles['Normal']))
            elements.append(Paragraph(f"<b>Casos:</b> {num_cases:,}", styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Financial details table
            financial_data = [
                ['Descrição', 'Valor'],
                ['Cálculo', calculation_details],
                ['Valor Bruto', format_currency(gross_revenue)],
                ['Retenção (6.5%)', format_currency(gross_revenue * CONFIG['TAX_RATE'])],
                ['Valor Líquido', format_currency(net_revenue)]
            ]
            
            table = Table(financial_data, colWidths=[3*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            # Build document - this works based on the test!
            doc.build(elements)
            
            # Verify the file was actually created
            if pdf_path.exists() and pdf_path.stat().st_size > 0:
                return True
            else:
                print(f"PDF file created but appears empty for {client_name}")
                return False
            
        except Exception as e:
            print(f"Strategy 1 exception for {client_name}: {e}")
            return False

    def _generate_pdf(self, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
        """Generate PDF for client with improved error handling - prioritize PDF generation"""
        pdf_path = self.output_dir / 'pdfs' / f"{client_name}_pre_invoice_{self.month_name}2025.pdf"
        
        # Always generate text file as backup first
        txt_path = self.output_dir / 'pdfs' / f"{client_name}_pre_invoice_{self.month_name}2025.txt"
        self._generate_text_file(txt_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details)
        
        if not REPORTLAB_AVAILABLE:
            print(f"⚠ ReportLab not available for {client_name}, using text file")
            self._generate_html_file(txt_path.with_suffix('.html'), client_name, num_cases, gross_revenue, net_revenue, calculation_details)
            return txt_path
        
        # Since the test passed, PDF generation should work!
        print(f"🔄 Generating PDF for {client_name} (test passed, should work)...")
        
        # Try the proven working strategy first
        try:
            if self._try_pdf_generation_strategy1(pdf_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
                print(f"✅ Generated PDF for {client_name}")
                # Also generate HTML as bonus
                html_path = self.output_dir / 'pdfs' / f"{client_name}_pre_invoice_{self.month_name}2025.html"
                self._generate_html_file(html_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details)
                return pdf_path
        except Exception as e:
            print(f"❌ PDF generation failed for {client_name}: {e}")
        
        # Try minimal strategy as fallback
        try:
            if self._try_pdf_generation_strategy2(pdf_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
                print(f"✅ Generated minimal PDF for {client_name}")
                return pdf_path
        except Exception as e:
            print(f"❌ Minimal PDF generation also failed for {client_name}: {e}")
        
        # Generate HTML as professional alternative
        html_path = self.output_dir / 'pdfs' / f"{client_name}_pre_invoice_{self.month_name}2025.html"
        self._generate_html_file(html_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details)
        
        print(f"⚠ Using HTML file for {client_name} (PDF generation failed)")
        return html_path
    
    def _try_pdf_generation_strategy2(self, pdf_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
        """Strategy 2: Minimal PDF without tables or complex formatting"""
        try:
            doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
            styles = getSampleStyleSheet()
            elements = []
            
            # Simple text-only approach
            elements.append(Paragraph("PRÉ-FATURAMENTO", styles['Title']))
            elements.append(Spacer(1, 12))
            elements.append(Paragraph(f"Mês: {self.month_name}/2025", styles['Normal']))
            elements.append(Paragraph(f"Cliente: {client_name}", styles['Normal']))
            elements.append(Paragraph(f"Casos: {num_cases:,}", styles['Normal']))
            elements.append(Spacer(1, 20))
            
            # Financial details as simple paragraphs
            elements.append(Paragraph(f"<b>Cálculo:</b> {calculation_details}", styles['Normal']))
            elements.append(Paragraph(f"<b>Valor Bruto:</b> {format_currency(gross_revenue)}", styles['Normal']))
            elements.append(Paragraph(f"<b>Retenção (6.5%):</b> {format_currency(gross_revenue * CONFIG['TAX_RATE'])}", styles['Normal']))
            elements.append(Paragraph(f"<b>Valor Líquido:</b> {format_currency(net_revenue)}", styles['Normal']))
            
            # Build with minimal features
            doc.build(elements)
            return True
            
        except Exception as e:
            print(f"Strategy 2 exception: {e}")
            return False
    
    def _generate_text_file(self, txt_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
        """Generate text file backup"""
        try:
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write("PRÉ-FATURAMENTO\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Mês: {self.month_name}/2025\n")
                f.write(f"Cliente: {client_name}\n")
                f.write(f"Casos: {num_cases:,}\n\n")
                f.write("VALORES:\n")
                f.write(f"Cálculo: {calculation_details}\n")
                f.write(f"Valor Bruto: {format_currency(gross_revenue)}\n")
                f.write(f"Retenção (6.5%): {format_currency(gross_revenue * CONFIG['TAX_RATE'])}\n")
                f.write(f"Valor Líquido: {format_currency(net_revenue)}\n")
            print(f"✓ Generated text file for {client_name}")
        except Exception as e:
            print(f"⚠ Text file generation failed for {client_name}: {e}")
    
    def _generate_html_file(self, html_path, client_name, num_cases, gross_revenue, net_revenue, calculation_details):
        """Generate professional HTML file"""
        try:
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Pré-Faturamento - {client_name}</title>
    <style>
        @media print {{
            body {{ margin: 0; }}
            .no-print {{ display: none; }}
        }}
        body {{ 
            font-family: 'Arial', sans-serif; 
            margin: 40px; 
            color: #333;
            line-height: 1.6;
        }}
        .header {{ 
            text-align: center; 
            color: #1f4788; 
            border-bottom: 3px solid #1f4788;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .info {{ 
            margin: 20px 0; 
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
        }}
        .values {{ 
            border-collapse: collapse; 
            width: 100%; 
            margin: 20px 0;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .values th, .values td {{ 
            border: 1px solid #ddd; 
            padding: 15px; 
            text-align: left; 
        }}
        .values th {{ 
            background-color: #1f4788; 
            color: white;
            font-weight: bold;
        }}
        .values tr:nth-child(even) {{
            background-color: #f8f9fa;
        }}
        .values tr:hover {{
            background-color: #e3f2fd;
        }}
        .total-row {{
            background-color: #e8f5e8 !important;
            font-weight: bold;
        }}
        .no-print {{
            margin-top: 30px;
            text-align: center;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>PRÉ-FATURAMENTO</h1>
        <h3>ENTER - Automação de Processos</h3>
    </div>
    
    <div class="info">
        <p><strong>Mês:</strong> {self.month_name}/2025</p>
        <p><strong>Cliente:</strong> {client_name}</p>
        <p><strong>Número de Casos:</strong> {num_cases:,}</p>
        <p><strong>Data de Geração:</strong> {datetime.now().strftime('%d/%m/%Y às %H:%M')}</p>
    </div>
    
    <table class="values">
        <thead>
            <tr>
                <th>Descrição</th>
                <th>Valor</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Cálculo Detalhado</td>
                <td>{calculation_details}</td>
            </tr>
            <tr>
                <td>Valor Bruto</td>
                <td>{format_currency(gross_revenue)}</td>
            </tr>
            <tr>
                <td>Retenção de Impostos (6.5%)</td>
                <td>{format_currency(gross_revenue * CONFIG['TAX_RATE'])}</td>
            </tr>
            <tr class="total-row">
                <td><strong>Valor Líquido a Receber</strong></td>
                <td><strong>{format_currency(net_revenue)}</strong></td>
            </tr>
        </tbody>
    </table>
    
    <div class="no-print">
        <p>📄 Para converter em PDF: Ctrl+P → Salvar como PDF</p>
        <p>🖨️ Este documento está otimizado para impressão</p>
    </div>
</body>
</html>""")
            print(f"✓ Generated HTML file for {client_name}")
        except Exception as e:
            print(f"⚠ HTML file generation failed for {client_name}: {e}")
        
        # No return needed here; output path is handled by caller
    
    def _generate_excel(self, client_name, cases_df):
        """Generate Excel for client"""
        excel_path = self.output_dir / 'excel' / f"{client_name}_cases_{self.month_name}2025.xlsx"
        cases_df.to_excel(excel_path, index=False)
        return excel_path
    
    def _generate_summary(self):
        """Generate summary Excel"""
        summary_path = self.output_dir / f'billing_summary_{self.month_name}2025.xlsx'
        
        summary_df = pd.DataFrame(self.results['clients'])
        
        # Add formatted columns with proper key names
        if 'gross_revenue' in summary_df.columns:
            summary_df['gross_revenue_formatted'] = summary_df['gross_revenue'].apply(format_currency)
        if 'net_revenue' in summary_df.columns:
            summary_df['net_revenue_formatted'] = summary_df['net_revenue'].apply(format_currency)
        
        summary_df.to_excel(summary_path, index=False)

    def _validate_excel_file(self):
        """Comprehensive Excel file validation"""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        try:
            # Check if file exists and can be opened
            xl_file = pd.ExcelFile(self.excel_file)
            sheet_names = xl_file.sheet_names
            
            # Required sheets
            required_sheets = ['Consumo de Maio']
            client_sheets = ['MercadoLibre', 'Santander', 'Airbnb', 'Agibank', 'Itau']
            
            # Check required sheets
            for sheet in required_sheets:
                if sheet not in sheet_names:
                    validation_result['errors'].append(f"Aba obrigatória '{sheet}' não encontrada")
                    validation_result['valid'] = False
            
            # Check client pricing sheets
            missing_client_sheets = []
            for sheet in client_sheets:
                if sheet not in sheet_names:
                    missing_client_sheets.append(sheet)
            
            if missing_client_sheets:
                validation_result['warnings'].append(
                    f"Abas de precificação não encontradas: {', '.join(missing_client_sheets)}. "
                    "Será usado preço padrão R$ 150/caso para estes clientes."
                )
            
            # Check for unexpected sheets
            expected_sheets = required_sheets + client_sheets
            unexpected_sheets = [s for s in sheet_names if s not in expected_sheets]
            if unexpected_sheets:
                validation_result['warnings'].append(
                    f"Abas não reconhecidas encontradas: {', '.join(unexpected_sheets)}. "
                    "Estas abas serão ignoradas."
                )
            
            # Validate each existing sheet structure
            for sheet in client_sheets:
                if sheet in sheet_names:
                    sheet_validation = self._validate_pricing_sheet(sheet)
                    validation_result['warnings'].extend(sheet_validation['warnings'])
                    if sheet_validation['errors']:
                        validation_result['errors'].extend(sheet_validation['errors'])
            
        except Exception as e:
            validation_result['errors'].append(f"Erro ao ler arquivo Excel: {str(e)}")
            validation_result['valid'] = False
        
        return validation_result
    
    def _validate_pricing_sheet(self, sheet_name):
        """Validate individual pricing sheet structure"""
        result = {'errors': [], 'warnings': []}
        
        try:
            df = pd.read_excel(self.excel_file, sheet_name=sheet_name, header=None)
            
            if df.empty:
                result['warnings'].append(f"Aba '{sheet_name}' está vazia")
                return result
            
            if sheet_name == 'MercadoLibre':
                # Check for rate in B3 (row 2, col 1)
                if len(df) < 3 or len(df.columns) < 2:
                    result['errors'].append(f"Aba '{sheet_name}' não tem estrutura adequada (mínimo 3 linhas, 2 colunas)")
                elif pd.isna(df.iloc[2, 1]):
                    result['warnings'].append(f"Taxa não encontrada na posição B3 da aba '{sheet_name}'")
                
                # Check for minimum consumption columns
                month_col = min(3 + self.month, df.shape[1] - 1)
                if month_col >= df.shape[1]:
                    result['warnings'].append(f"Coluna de consumo mínimo para o mês {self.month} não encontrada em '{sheet_name}'")
                elif pd.isna(df.iloc[2, month_col]):
                    result['warnings'].append(f"Valor de consumo mínimo não encontrado para o mês {self.month} em '{sheet_name}'")
            
            elif sheet_name in ['Santander', 'Agibank']:
                # Check for tiered pricing structure
                if len(df) < 15 or len(df.columns) < 3:
                    result['warnings'].append(f"Aba '{sheet_name}' pode não ter estrutura completa de precificação por faixas")
                
                # Check if there's any pricing data starting from row 10
                has_pricing_data = False
                for row in range(10, min(15, len(df))):
                    if not pd.isna(df.iloc[row, 0]) and not pd.isna(df.iloc[row, 2]):
                        has_pricing_data = True
                        break
                
                if not has_pricing_data:
                    result['warnings'].append(f"Nenhum dado de precificação por faixas encontrado em '{sheet_name}'")
            
            elif sheet_name == 'Airbnb':
                # Check for USD rate in B3
                if len(df) < 3 or len(df.columns) < 2:
                    result['errors'].append(f"Aba '{sheet_name}' não tem estrutura adequada")
                elif pd.isna(df.iloc[2, 1]):
                    result['warnings'].append(f"Taxa USD não encontrada na posição B3 da aba '{sheet_name}'")
            
        except Exception as e:
            result['errors'].append(f"Erro ao validar aba '{sheet_name}': {str(e)}")
        
        return result
    
    def _validate_consumption_data(self, consumption_df):
        """Validate consumption data quality"""
        validation_result = {
            'warnings': [],
            'critical_errors': []
        }
        
        # Check if DataFrame is empty
        if consumption_df.empty:
            validation_result['critical_errors'].append("Planilha 'Consumo de Maio' está vazia")
            return validation_result
        
        # Check required columns
        required_columns = ['customer_name']
        missing_columns = [col for col in required_columns if col not in consumption_df.columns]
        if missing_columns:
            validation_result['critical_errors'].append(
                f"Colunas obrigatórias não encontradas: {', '.join(missing_columns)}"
            )
            return validation_result
        
        # Check for empty customer names
        empty_customers = consumption_df['customer_name'].isna().sum()
        if empty_customers > 0:
            validation_result['warnings'].append(
                f"{empty_customers} registros com nome de cliente vazio serão ignorados"
            )
        
        # Check for duplicate entries
        if consumption_df.duplicated().sum() > 0:
            validation_result['warnings'].append(
                f"{consumption_df.duplicated().sum()} registros duplicados encontrados"
            )
        
        # Check client name variations and suggest standardization
        unique_clients = consumption_df['customer_name'].dropna().str.lower().unique()
        client_variations = {}
        
        standard_names = {
            'mercado livre': ['mercadolibre', 'mercado_livre', 'ml'],
            'santander': ['banco santander', 'santander bank'],
            'airbnb': ['air bnb', 'air_bnb'],
            'agibank': ['agi bank', 'agi_bank'],
            'itau': ['itaú', 'banco itau', 'banco itaú']
        }
        
        for standard, variations in standard_names.items():
            found_variations = [v for v in variations if v in unique_clients]
            if found_variations:
                client_variations[standard] = found_variations
        
        if client_variations:
            for standard, found in client_variations.items():
                validation_result['warnings'].append(
                    f"Variações do nome '{standard}' encontradas: {', '.join(found)}. "
                    "Verifique se a nomenclatura está consistente."
                )
        
        # Check for unusually small or large case counts
        client_counts = consumption_df.groupby('customer_name').size()
        
        # Clients with very few cases
        few_cases = client_counts[client_counts < 10]
        if not few_cases.empty:
            validation_result['warnings'].append(
                f"Clientes com poucos casos (< 10): {', '.join([f'{k} ({v})' for k, v in few_cases.items()])}"
            )
        
        # Clients with many cases
        many_cases = client_counts[client_counts > 10000]
        if not many_cases.empty:
            validation_result['warnings'].append(
                f"Clientes com muitos casos (> 10.000): {', '.join([f'{k} ({v:,})' for k, v in many_cases.items()])}"
            )
        
        # Check for missing data in other important columns (if they exist)
        optional_columns = ['case_id', 'date', 'value', 'status']
        for col in optional_columns:
            if col in consumption_df.columns:
                missing_count = consumption_df[col].isna().sum()
                if missing_count > 0:
                    validation_result['warnings'].append(
                        f"Coluna '{col}': {missing_count} valores em branco encontrados"
                    )
        
        return validation_result

def main():
    """Command line interface"""
    if len(sys.argv) != 3:
        print("Usage: python front.py <excel_file> <month>")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    month = sys.argv[2]
    
    processor = BillingProcessor(excel_file, month)
    results = processor.process()
    
    print(json.dumps(results, indent=2, default=str))

if __name__ == '__main__':
    main()