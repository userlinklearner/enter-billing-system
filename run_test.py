#!/usr/bin/env python3
"""
Test Runner for Enter Billing System
Quick way to verify everything is working
"""

import sys
import subprocess
from pathlib import Path
import os

def check_dependencies():
    """Check if all required packages are installed"""
    print("🔧 Verificando dependências...")
    
    required_packages = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('openpyxl', 'openpyxl'),
        ('reportlab', 'reportlab')
    ]
    
    missing = []
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - FALTANDO")
            missing.append(package_name)
    
    if missing:
        print(f"\n📦 Para instalar os pacotes faltantes:")
        print(f"pip install {' '.join(missing)}")
        return False
    
    print("✅ Todas as dependências OK!\n")
    return True

def test_pdf_generation():
    """Test PDF generation"""
    print("📄 Testando geração de PDF...")
    try:
        result = subprocess.run([sys.executable, 'pdf_test.py'], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ Geração de PDF funcionando!")
            return True
        else:
            print("❌ Problema na geração de PDF:")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print("❌ Teste de PDF demorou muito")
        return False
    except FileNotFoundError:
        print("⚠️ Arquivo pdf_test.py não encontrado")
        return False

def test_backend():
    """Test backend processing"""
    print("⚙️ Testando backend...")
    
    # Check if sample Excel file exists
    sample_files = [
        'Base de Dados.xlsx',
        'sample_data.xlsx',
        'teste.xlsx'
    ]
    
    sample_file = None
    for file in sample_files:
        if Path(file).exists():
            sample_file = file
            break
    
    if not sample_file:
        print("⚠️ Nenhum arquivo Excel de teste encontrado")
        print("   Crie um arquivo 'teste.xlsx' com aba 'Consumo de Maio'")
        return False
    
    try:
        from front import BillingProcessor
        processor = BillingProcessor(sample_file, 5)
        print(f"✅ Backend carregado com arquivo: {sample_file}")
        return True
    except Exception as e:
        print(f"❌ Erro no backend: {e}")
        return False

def run_web_interface():
    """Launch the web interface"""
    print("🌐 Iniciando interface web...")
    print("   📍 URL: http://localhost:8501")
    print("   🛑 Pressione Ctrl+C para parar")
    print("   📋 Use o navegador para testar")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'simple_web.py',
            '--server.port', '8501',
            '--server.headless', 'false'
        ])
    except KeyboardInterrupt:
        print("\n👋 Interface web encerrada")
    except Exception as e:
        print(f"❌ Erro ao iniciar interface: {e}")

def main():
    """Main test function"""
    print("=" * 60)
    print("🚀 ENTER BILLING SYSTEM - VERIFICAÇÃO")
    print("=" * 60)
    
    # Step 1: Check dependencies
    if not check_dependencies():
        return
    
    # Step 2: Test PDF generation
    pdf_ok = test_pdf_generation()
    
    # Step 3: Test backend
    backend_ok = test_backend()
    
    # Step 4: Summary
    print("=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    print(f"📦 Dependências: {'✅ OK' if True else '❌ ERRO'}")
    print(f"📄 Geração PDF: {'✅ OK' if pdf_ok else '❌ ERRO'}")
    print(f"⚙️ Backend: {'✅ OK' if backend_ok else '❌ ERRO'}")
    
    if pdf_ok and backend_ok:
        print("\n🎉 SISTEMA PRONTO PARA USO!")
        
        choice = input("\n🌐 Deseja iniciar a interface web? (s/n): ").lower()
        if choice in ['s', 'y', 'yes', 'sim']:
            run_web_interface()
    else:
        print("\n⚠️ Resolva os problemas acima antes de usar o sistema")

if __name__ == '__main__':
    main()
