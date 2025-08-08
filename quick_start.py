#!/usr/bin/env python3
"""
Quick Start for Enter Billing System
One command to rule them all!
"""

import subprocess
import sys
from pathlib import Path

def main():
    print("🚀 ENTER BILLING - QUICK START")
    print("=" * 40)
    
    print("1️⃣ Instalando dependências...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 
                   'streamlit', 'pandas', 'openpyxl', 'reportlab'], 
                   check=False)
    
    print("\n2️⃣ Criando dados de teste...")
    if not Path('teste.xlsx').exists():
        subprocess.run([sys.executable, 'create_sample_data.py'], check=False)
    
    print("\n3️⃣ Testando sistema...")
    subprocess.run([sys.executable, 'run_test.py'], check=False)

if __name__ == '__main__':
    main()
