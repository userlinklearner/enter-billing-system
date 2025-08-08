#!/usr/bin/env python3
"""
Simple starter for Enter Billing System
Checks dependencies and launches the web interface
"""

import sys
import subprocess
import os
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('openpyxl', 'openpyxl'),
    ]
    
    missing_packages = []
    
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name} - OK")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            missing_packages.append(package_name)
    
    # Check optional packages
    optional_packages = [
        ('reportlab', 'reportlab', 'Para geração de PDFs'),
    ]
    
    for package_name, import_name, description in optional_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name} - OK ({description})")
        except ImportError:
            print(f"⚠️  {package_name} - OPTIONAL ({description})")
    
    return missing_packages

def install_packages(packages):
    """Install missing packages"""
    print(f"\n📦 Instalando pacotes necessários: {', '.join(packages)}")
    
    for package in packages:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ {package} instalado com sucesso")
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao instalar {package}: {e}")
            return False
    
    return True

def main():
    """Main function"""
    print("="*60)
    print("🚀 ENTER BILLING SYSTEM - STARTUP")
    print("="*60)
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("❌ Python 3.7+ é necessário")
        print(f"   Versão atual: {python_version.major}.{python_version.minor}")
        sys.exit(1)
    
    print(f"✅ Python {python_version.major}.{python_version.minor} - OK")
    
    # Check dependencies
    print("\n📋 Verificando dependências...")
    missing = check_dependencies()
    
    if missing:
        print(f"\n⚠️  Pacotes não encontrados: {', '.join(missing)}")
        response = input("Deseja instalá-los automaticamente? (s/n): ")
        
        if response.lower() in ['s', 'y', 'yes', 'sim']:
            if not install_packages(missing):
                print("❌ Falha na instalação. Instale manualmente:")
                print(f"   pip install {' '.join(missing)}")
                sys.exit(1)
        else:
            print("❌ Instale os pacotes manualmente e tente novamente:")
            print(f"   pip install {' '.join(missing)}")
            sys.exit(1)
    
    # Launch web interface
    print("\n🌐 Iniciando interface web...")
    print("   📍 URL: http://localhost:8501")
    print("   🔄 Aguarde alguns segundos...")
    print("   🛑 Pressione Ctrl+C para parar")
    print("\n" + "="*60)
    
    try:
        # Change to the script directory
        script_dir = Path(__file__).parent
        os.chdir(script_dir)
        
        # Launch Streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'simple_web.py',
            '--server.port', '8501',
            '--server.headless', 'true'
        ])
    
    except KeyboardInterrupt:
        print("\n\n👋 Sistema encerrado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro ao iniciar: {e}")
        print("\nTente executar manualmente:")
        print("   streamlit run simple_web.py")

if __name__ == '__main__':
    main()
