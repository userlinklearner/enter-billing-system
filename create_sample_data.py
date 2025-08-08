#!/usr/bin/env python3
"""
Create Sample Data for Testing Enter Billing System
"""

import pandas as pd
import numpy as np
from pathlib import Path

def create_sample_data():
    """Create a sample Excel file for testing"""
    print("📝 Criando arquivo de teste...")
    
    # Sample consumption data
    consumption_data = []
    
    clients = ['Mercado Livre', 'Santander', 'Airbnb', 'Agibank', 'Itaú']
    
    # Generate sample cases for each client
    for client in clients:
        if client == 'Mercado Livre':
            num_cases = 1500  # Above minimum
        elif client == 'Santander':
            num_cases = 2500  # Tiered pricing
        elif client == 'Airbnb':
            num_cases = 800   # USD pricing
        elif client == 'Agibank':
            num_cases = 1200  # Tiered pricing
        else:  # Itaú
            num_cases = 900   # Fixed pricing
        
        for i in range(num_cases):
            consumption_data.append({
                'customer_name': client,
                'case_id': f"{client[:3].upper()}{i+1:04d}",
                'date': '2025-05-15',
                'status': 'completed'
            })
    
    consumption_df = pd.DataFrame(consumption_data)
    
    # Create Excel file with multiple sheets
    with pd.ExcelWriter('teste.xlsx', engine='openpyxl') as writer:
        # Main consumption sheet
        consumption_df.to_excel(writer, sheet_name='Consumo de Maio', index=False)
        
        # MercadoLibre pricing sheet
        ml_data = pd.DataFrame([
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, 200, None, None, 1000, None, None, None],  # Rate: R$200, Min: 1000 cases for month 5
        ])
        ml_data.to_excel(writer, sheet_name='MercadoLibre', index=False, header=False)
        
        # Santander pricing sheet (tiered)
        santander_data = pd.DataFrame([
            [None] * 10 for _ in range(10)
        ])
        # Add tiered pricing starting from row 10 (index 10)
        tiers = [
            [1, 1000, 150],
            [1001, 5000, 120],
            [5001, None, 100]
        ]
        for i, tier in enumerate(tiers):
            santander_data.loc[10 + i] = tier + [None] * 7
        
        santander_data.to_excel(writer, sheet_name='Santander', index=False, header=False)
        
        # Airbnb pricing sheet (USD)
        airbnb_data = pd.DataFrame([
            [None, None],
            [None, None],
            [None, 15],  # USD 15 per case
        ])
        airbnb_data.to_excel(writer, sheet_name='Airbnb', index=False, header=False)
        
        # Agibank pricing sheet (similar to Santander)
        agibank_data = santander_data.copy()
        agibank_data.to_excel(writer, sheet_name='Agibank', index=False, header=False)
        
        # Itau pricing sheet (will use default R$200)
        itau_data = pd.DataFrame([[None]])
        itau_data.to_excel(writer, sheet_name='Itau', index=False, header=False)
    
    print("✅ Arquivo 'teste.xlsx' criado com sucesso!")
    print(f"   📊 {len(consumption_df)} casos de teste")
    print(f"   👥 {len(clients)} clientes")
    print("   📋 Todas as abas de precificação incluídas")

if __name__ == '__main__':
    create_sample_data()
