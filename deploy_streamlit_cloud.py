#!/usr/bin/env python3
"""
Deploy Enter Billing to Streamlit Cloud (FREE)
Easiest deployment option - no server management needed
"""

import subprocess
import sys
from pathlib import Path

def create_deployment_files():
    """Create necessary files for Streamlit Cloud deployment"""
    
    print("📦 Criando arquivos para deploy no Streamlit Cloud...")
    
    # Create requirements.txt
    requirements = """
streamlit>=1.28.0
pandas>=1.5.0
openpyxl>=3.0.0
reportlab>=3.6.0
pathlib2
"""
    
    with open('requirements.txt', 'w') as f:
        f.write(requirements.strip())
    print("✅ requirements.txt criado")
    
    # Create .streamlit/config.toml for better UX
    streamlit_dir = Path('.streamlit')
    streamlit_dir.mkdir(exist_ok=True)
    
    config = """
[theme]
primaryColor = "#1f4788"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"

[server]
maxUploadSize = 50
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false
"""
    
    with open(streamlit_dir / 'config.toml', 'w') as f:
        f.write(config.strip())
    print("✅ .streamlit/config.toml criado")
    
    # Create README for GitHub
    readme = """
# 💰 Enter Billing System

Sistema automatizado de faturamento da Enter.

## 🚀 Como Usar

1. Acesse: [Enter Billing App](https://sua-app.streamlit.app)
2. Faça upload do arquivo Excel
3. Selecione o mês
4. Clique em "PROCESSAR BILLING"
5. Baixe os documentos gerados

## 📋 Estrutura do Arquivo Excel

O arquivo deve conter:
- Aba "Consumo de Maio" com coluna "customer_name"
- Abas de precificação: MercadoLibre, Santander, Airbnb, Agibank, Itau

## 🛠️ Para Desenvolvedores

### Executar Localmente
```bash
pip install -r requirements.txt
streamlit run simple_web.py
```

### Deploy
Este app está configurado para deploy automático no Streamlit Cloud.
"""
    
    with open('README.md', 'w') as f:
        f.write(readme.strip())
    print("✅ README.md criado")

def setup_git_repo():
    """Initialize git repository for deployment"""
    try:
        # Check if git is installed
        subprocess.run(['git', '--version'], check=True, capture_output=True)
        
        # Initialize repo if not exists
        if not Path('.git').exists():
            subprocess.run(['git', 'init'], check=True)
            print("✅ Repositório Git inicializado")
        
        # Add files
        subprocess.run(['git', 'add', '.'], check=True)
        subprocess.run(['git', 'commit', '-m', 'Initial commit - Enter Billing System'], check=False)
        print("✅ Arquivos commitados")
        
    except subprocess.CalledProcessError:
        print("⚠️ Git não encontrado - você precisará configurar manualmente")
    except FileNotFoundError:
        print("⚠️ Git não instalado - instale Git primeiro")

def show_deployment_instructions():
    """Show step-by-step deployment instructions"""
    instructions = """
🚀 INSTRUÇÕES PARA DEPLOY NO STREAMLIT CLOUD (GRÁTIS)
====================================================

📋 PRÉ-REQUISITOS:
1. Conta no GitHub (github.com) - GRÁTIS
2. Conta no Streamlit Cloud (share.streamlit.io) - GRÁTIS

🔧 PASSOS PARA DEPLOY:

1️⃣ SUBIR CÓDIGO PARA GITHUB:
   a) Vá para github.com
   b) Clique em "New Repository"
   c) Nome: "enter-billing-system"
   d) Público ou Privado (tanto faz)
   e) Clique "Create repository"
   
   f) No seu computador, execute:
      git remote add origin https://github.com/SEU-USUARIO/enter-billing-system.git
      git branch -M main
      git push -u origin main

2️⃣ DEPLOY NO STREAMLIT CLOUD:
   a) Vá para share.streamlit.io
   b) Clique "New app"
   c) Conecte sua conta GitHub
   d) Selecione o repositório "enter-billing-system"
   e) Main file path: "simple_web.py"
   f) Clique "Deploy!"

3️⃣ PRONTO!
   ✅ Sua app estará disponível em: https://seu-usuario-enter-billing-system.streamlit.app
   ✅ Qualquer pessoa pode acessar via browser
   ✅ Updates automáticos quando você fizer push no GitHub

💡 VANTAGENS:
✅ 100% GRÁTIS
✅ HTTPS automático
✅ Deploy automático
✅ Sem manutenção de servidor
✅ Funciona em qualquer dispositivo

🔗 LINKS IMPORTANTES:
- GitHub: https://github.com
- Streamlit Cloud: https://share.streamlit.io
- Documentação: https://docs.streamlit.io/streamlit-cloud
"""
    
    print(instructions)

def main():
    print("🚀 DEPLOY ENTER BILLING - STREAMLIT CLOUD")
    print("=" * 50)
    
    # Create deployment files
    create_deployment_files()
    
    # Setup git
    setup_git_repo()
    
    # Show instructions
    show_deployment_instructions()
    
    print("\n" + "=" * 50)
    print("📝 PRÓXIMOS PASSOS:")
    print("1. Siga as instruções acima")
    print("2. Em 5 minutos sua app estará online")
    print("3. Compartilhe o link com a equipe Finance")

if __name__ == '__main__':
    main()
