"""
Google Sheets Integration for Enter Billing System
Allows reading consumption data directly from Google Sheets
"""

import pandas as pd
from pathlib import Path
import json

# Try to import Google Sheets dependencies with fallback
try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSPREAD_AVAILABLE = True
except ImportError as e:
    print(f"Info: Google Sheets integration not available. Install with: pip install gspread google-auth")
    GSPREAD_AVAILABLE = False

# ============================================================================
# CONFIGURATION
# ============================================================================

GOOGLE_SHEETS_CONFIG = {
    'SCOPES': [
        'https://www.googleapis.com/auth/spreadsheets.readonly',
        'https://www.googleapis.com/auth/drive.readonly'
    ],
    'CREDENTIALS_FILE': 'google_credentials.json',  # Service account key file
    'SPREADSHEET_NAME': 'Enter Billing Data',
    'CONSUMPTION_SHEET': 'Consumo de Maio',
    'PRICING_SHEETS': {
        'MercadoLibre': 'MercadoLibre',
        'Santander': 'Santander',
        'Airbnb': 'Airbnb',
        'Agibank': 'Agibank',
        'Itau': 'Itau'
    }
}

# ============================================================================
# GOOGLE SHEETS CLIENT
# ============================================================================

class GoogleSheetsClient:
    def __init__(self, credentials_file=None):
        """Initialize Google Sheets client."""
        if not GSPREAD_AVAILABLE:
            raise ImportError("Google Sheets integration requires: pip install gspread google-auth")
        
        self.credentials_file = credentials_file or GOOGLE_SHEETS_CONFIG['CREDENTIALS_FILE']
        self.client = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API."""
        try:
            credentials = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=GOOGLE_SHEETS_CONFIG['SCOPES']
            )
            self.client = gspread.authorize(credentials)
            print("✓ Google Sheets authentication successful")
        except Exception as e:
            print(f"✗ Google Sheets authentication failed: {e}")
            raise
    
    def open_spreadsheet(self, spreadsheet_name):
        """Open a spreadsheet by name."""
        try:
            spreadsheet = self.client.open(spreadsheet_name)
            print(f"✓ Opened spreadsheet: {spreadsheet_name}")
            return spreadsheet
        except Exception as e:
            print(f"✗ Failed to open spreadsheet {spreadsheet_name}: {e}")
            raise
    
    def get_worksheet_data(self, spreadsheet, worksheet_name):
        """Get all data from a worksheet as DataFrame."""
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            data = worksheet.get_all_records()
            df = pd.DataFrame(data)
            print(f"✓ Loaded {len(df)} rows from {worksheet_name}")
            return df
        except Exception as e:
            print(f"✗ Failed to load worksheet {worksheet_name}: {e}")
            return pd.DataFrame()
    
    def get_worksheet_values(self, spreadsheet, worksheet_name, range_name=None):
        """Get raw values from a worksheet."""
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            if range_name:
                values = worksheet.get(range_name)
            else:
                values = worksheet.get_all_values()
            print(f"✓ Loaded raw values from {worksheet_name}")
            return values
        except Exception as e:
            print(f"✗ Failed to load values from {worksheet_name}: {e}")
            return []

# ============================================================================
# DATA LOADING FUNCTIONS
# ============================================================================

def load_consumption_from_sheets(spreadsheet_name=None):
    """Load consumption data from Google Sheets."""
    if not GSPREAD_AVAILABLE:
        raise ImportError("Google Sheets integration requires: pip install gspread google-auth")
    
    spreadsheet_name = spreadsheet_name or GOOGLE_SHEETS_CONFIG['SPREADSHEET_NAME']
    
    # Initialize client
    sheets_client = GoogleSheetsClient()
    
    # Open spreadsheet
    spreadsheet = sheets_client.open_spreadsheet(spreadsheet_name)
    
    # Load consumption data
    consumption_df = sheets_client.get_worksheet_data(
        spreadsheet, 
        GOOGLE_SHEETS_CONFIG['CONSUMPTION_SHEET']
    )
    
    # Clean data
    if 'customer_name' in consumption_df.columns:
        consumption_df['customer_name'] = consumption_df['customer_name'].str.strip()
    
    return consumption_df

def load_pricing_from_sheets(spreadsheet_name=None):
    """Load pricing data from Google Sheets."""
    if not GSPREAD_AVAILABLE:
        raise ImportError("Google Sheets integration requires: pip install gspread google-auth")
    
    spreadsheet_name = spreadsheet_name or GOOGLE_SHEETS_CONFIG['SPREADSHEET_NAME']
    
    # Initialize client
    sheets_client = GoogleSheetsClient()
    
    # Open spreadsheet
    spreadsheet = sheets_client.open_spreadsheet(spreadsheet_name)
    
    pricing_data = {}
    
    for client, sheet_name in GOOGLE_SHEETS_CONFIG['PRICING_SHEETS'].items():
        try:
            # Load raw values (preserving formatting)
            values = sheets_client.get_worksheet_values(spreadsheet, sheet_name)
            
            # Convert to DataFrame for easier manipulation
            df = pd.DataFrame(values)
            pricing_data[client] = df
            
        except Exception as e:
            print(f"⚠ Could not load pricing for {client}: {e}")
    
    return pricing_data

def get_pricing_rules_from_sheets(client, month, pricing_data):
    """
    Get pricing rules from Google Sheets data.
    Similar to the Excel version but works with sheets data.
    """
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
    sheet_key = None
    
    for key, mapped_name in client_mapping.items():
        if key in client_lower:
            sheet_key = mapped_name
            break
    
    if sheet_key not in pricing_data:
        # Default pricing
        return {
            'type': 'fixed_rate',
            'rate': 150,
            'description': 'Preço padrão R$ 150/caso'
        }
    
    df = pricing_data[sheet_key]
    
    try:
        if sheet_key == 'MercadoLibre':
            # Assuming same structure as Excel
            rate = float(df.iloc[2, 1]) if len(df) > 2 and len(df.columns) > 1 else 200
            month_col = min(3 + month, len(df.columns) - 1)
            min_consumption = float(df.iloc[2, month_col]) if len(df) > 2 and month_col < len(df.columns) else 1000
            
            return {
                'type': 'fixed_with_minimum',
                'rate': rate,
                'min_consumption': min_consumption,
                'description': f'Fixo R$ {rate:.2f}/caso, mínimo {min_consumption} casos'
            }
            
        elif sheet_key in ['Santander', 'Agibank']:
            # Tiered pricing
            tiers = []
            for row in range(10, min(30, len(df))):
                try:
                    if row >= len(df) or len(df.columns) < 3:
                        break
                    
                    min_val = float(df.iloc[row, 0])
                    max_val = df.iloc[row, 1]
                    rate = float(df.iloc[row, 2])
                    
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
            
        elif sheet_key == 'Airbnb':
            rate = float(df.iloc[2, 1]) if len(df) > 2 and len(df.columns) > 1 else 15
            return {
                'type': 'fixed_rate_usd',
                'rate': rate,
                'exchange_rate': 5.5,
                'description': f'USD {rate}/caso'
            }
            
        elif sheet_key == 'Itau':
            return {
                'type': 'fixed_rate',
                'rate': 200,
                'description': 'Fixo R$ 200/caso'
            }
    
    except Exception as e:
        print(f"⚠ Error parsing pricing for {client}: {e}")
    
    # Default fallback
    return {
        'type': 'fixed_rate',
        'rate': 150,
        'description': 'Preço padrão R$ 150/caso'
    }

# ============================================================================
# INTEGRATION WITH MAIN SYSTEM
# ============================================================================

def process_billing_from_sheets(spreadsheet_name=None, month=5, send_emails=False):
    """
    Process billing using Google Sheets as data source.
    """
    if not GSPREAD_AVAILABLE:
        print("❌ Google Sheets integration não disponível.")
        print("📦 Instale com: pip install gspread google-auth")
        return None
    
    print("\n" + "="*60)
    print("SISTEMA DE BILLING - GOOGLE SHEETS INTEGRATION")
    print("="*60)
    
    try:
        # Load data from Google Sheets
        print("1. Carregando dados do Google Sheets...")
        consumption_df = load_consumption_from_sheets(spreadsheet_name)
        pricing_data = load_pricing_from_sheets(spreadsheet_name)
        
        print(f"   ✓ {len(consumption_df)} registros de consumo carregados")
        print(f"   ✓ {len(pricing_data)} clientes com precificação carregados")
        
        # Create temporary Excel file for existing processing logic
        temp_excel = create_temp_excel(consumption_df, pricing_data)
        
        # Use existing billing processor
        from front import BillingProcessor
        processor = BillingProcessor(str(temp_excel), month)
        results = processor.process()
        
        # Clean up temp file
        temp_excel.unlink()
        
        return results
        
    except Exception as e:
        print(f"✗ Erro no processamento via Google Sheets: {e}")
        raise

def create_temp_excel(consumption_df, pricing_data):
    """Create temporary Excel file from Google Sheets data."""
    temp_file = Path("temp_sheets_data.xlsx")
    
    with pd.ExcelWriter(temp_file, engine='openpyxl') as writer:
        # Write consumption data
        consumption_df.to_excel(writer, sheet_name='Consumo de Maio', index=False)
        
        # Write pricing data
        for client, df in pricing_data.items():
            df.to_excel(writer, sheet_name=client, index=False, header=False)
    
    return temp_file

# ============================================================================
# SIMPLE CSV ALTERNATIVE (No dependencies needed)
# ============================================================================

def process_billing_from_csv(consumption_csv, pricing_folder=None, month=5):
    """
    Simple alternative using CSV files instead of Google Sheets.
    This requires no additional dependencies.
    """
    print("\n" + "="*60)
    print("SISTEMA DE BILLING - CSV INTEGRATION (SIMPLES)")
    print("="*60)
    
    try:
        # Load consumption data from CSV
        print("1. Carregando dados do CSV...")
        consumption_df = pd.read_csv(consumption_csv)
        consumption_df['customer_name'] = consumption_df['customer_name'].str.strip()
        
        # Create temporary Excel file with just consumption data
        temp_excel = create_temp_excel_from_csv(consumption_df, pricing_folder)
        
        # Use existing billing processor
        from front import BillingProcessor
        processor = BillingProcessor(str(temp_excel), month)
        results = processor.process()
        
        # Clean up temp file
        temp_excel.unlink()
        
        print(f"✓ Processamento concluído: {results['summary']['totalClients']} clientes")
        
        return results
        
    except Exception as e:
        print(f"✗ Erro no processamento via CSV: {e}")
        raise

def create_temp_excel_from_csv(consumption_df, pricing_folder=None):
    """Create temporary Excel file from CSV data with default pricing."""
    temp_file = Path("temp_csv_data.xlsx")
    
    with pd.ExcelWriter(temp_file, engine='openpyxl') as writer:
        # Write consumption data
        consumption_df.to_excel(writer, sheet_name='Consumo de Maio', index=False)
        
        # Create default pricing sheets
        default_pricing = {
            'MercadoLibre': create_default_pricing_sheet('mercadolibre'),
            'Santander': create_default_pricing_sheet('santander'),
            'Airbnb': create_default_pricing_sheet('airbnb'),
            'Agibank': create_default_pricing_sheet('agibank'),
            'Itau': create_default_pricing_sheet('itau')
        }
        
        for sheet_name, df in default_pricing.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False, header=False)
    
    return temp_file

def create_default_pricing_sheet(client_type):
    """Create default pricing sheet for a client type."""
    if client_type == 'mercadolibre':
        # MercadoLibre format: rate in row 2 col 1, minimum in row 2 col 4+
        data = [
            ['', ''],
            ['', ''],
            ['', 200, '', '', 1000],  # Rate: 200, Minimum for month 5: 1000
        ]
    elif client_type in ['santander', 'agibank']:
        # Tiered pricing format
        data = [
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [''] * 10,
            [1, 1000, 150],     # 1-1000 cases: R$ 150
            [1001, 5000, 120],  # 1001-5000 cases: R$ 120
            [5001, '', 100],    # 5001+ cases: R$ 100
        ]
    elif client_type == 'airbnb':
        # USD pricing
        data = [
            ['', ''],
            ['', ''],
            ['', 15],  # USD 15 per case
        ]
    else:  # itau or default
        # Fixed pricing (handled by default in code)
        data = [['', '']]
    
    return pd.DataFrame(data)

# ============================================================================
# SETUP INSTRUCTIONS
# ============================================================================

def setup_instructions():
    """
    Instructions for setting up billing integration.
    """
    instructions = """
    CONFIGURAÇÃO DO SISTEMA DE BILLING
    ==================================
    
    📋 OPÇÃO 1: EXCEL (RECOMENDADO - MAIS SIMPLES)
    ----------------------------------------------
    1. Use o arquivo Excel existente
    2. Arraste no sistema web
    3. Pronto!
    
    📊 OPÇÃO 2: CSV (SIMPLES - SEM DEPENDÊNCIAS)
    --------------------------------------------
    1. Exporte dados de consumo para CSV
    2. Use a função: process_billing_from_csv('dados.csv', month=5)
    3. Sistema usará preços padrão
    
    ☁️ OPÇÃO 3: GOOGLE SHEETS (AVANÇADO)
    ------------------------------------
    1. INSTALAR: pip install gspread google-auth
    2. CRIAR SERVICE ACCOUNT:
       - https://console.cloud.google.com/
       - Ative Google Sheets API + Google Drive API
       - Crie Service Account
       - Baixe 'google_credentials.json'
    3. CONFIGURAR PLANILHA:
       - Crie planilha 'Enter Billing Data'
       - Compartilhe com email da Service Account
       - Estruture igual ao Excel
    
    💡 RECOMENDAÇÃO PARA FINANCE:
    Use a OPÇÃO 1 (Excel) - é a mais simples e confiável!
    """
    
    return instructions

# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == '__main__':
    # Print setup instructions
    print(setup_instructions())
    
    # Example CSV usage (works without any extra installations)
    print("\n🔧 TESTE CSV (sem dependências):")
    print("from google_sheets_integration import process_billing_from_csv")
    print("results = process_billing_from_csv('consumption_data.csv', month=5)")
