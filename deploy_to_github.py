#!/usr/bin/env python3
"""
Deploy Enter Billing to GitHub and Streamlit Cloud
Works with: https://github.com/userlinklearner/enter-billing-system
"""

import subprocess
import sys
import webbrowser
from pathlib import Path

def create_deployment_files():
    """Create necessary files for Streamlit Cloud deployment"""
    print("📦 Criando arquivos para deploy...")
    
    # requirements.txt
    requirements = """streamlit>=1.28.0
pandas>=1.5.0
openpyxl>=3.0.0
reportlab>=3.6.0
pathlib2
"""
    with open('requirements.txt', 'w') as f:
        f.write(requirements.strip())
    print("✅ requirements.txt criado")
    
    # .streamlit/config.toml
    streamlit_dir = Path('.streamlit')
    streamlit_dir.mkdir(exist_ok=True)
    
    config = """[theme]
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
    
    # README.md
    readme = """# 💰 Enter Billing System

Sistema automatizado de faturamento da Enter.

## 🚀 Acesso Online

**URL da Aplicação:** [Enter Billing System](https://enter-billing-system.streamlit.app)

## 📋 Como Usar

1. Acesse o link acima
2. Faça upload do arquivo Excel com:
   - Aba "Consumo de Maio" (obrigatória)
   - Abas de precificação: MercadoLibre, Santander, Airbnb, Agibank, Itau
3. Selecione o mês de referência
4. Clique em "PROCESSAR BILLING"
5. Baixe os documentos gerados (PDFs, Excel, Resumo)

## 📊 Funcionalidades

- ✅ **Processamento automático** de faturamento
- ✅ **Geração de PDFs** profissionais para clientes
- ✅ **Validação de dados** com avisos e sugestões
- ✅ **Múltiplos modelos de precificação**
- ✅ **Interface web responsiva**
- ✅ **Download em lote** de documentos

## 🏢 Modelos de Precificação Suportados

- **MercadoLibre:** Taxa fixa com mínimo mensal
- **Santander/Agibank:** Modelo por faixas (tiered pricing)
- **Airbnb:** Taxa em USD com conversão automática
- **Itaú:** Taxa fixa
- **Outros:** Taxa padrão R$ 150/caso

## 🛠️ Para Desenvolvedores

### Executar Localmente
```bash
git clone https://github.com/userlinklearner/enter-billing-system.git
cd enter-billing-system
pip install -r requirements.txt
streamlit run simple_web.py
```

### Estrutura do Projeto
- `simple_web.py` - Interface web principal
- `front.py` - Processador de billing backend
- `pdf_test.py` - Teste de geração de PDF
- `deploy_to_github.py` - Script de deploy

## 📞 Suporte

- **Email:** billing@enter.com
- **Desenvolvedor:** Michael Linker
- **Repositório:** https://github.com/userlinklearner/enter-billing-system

---

**Desenvolvido para automatizar 100% do processo de billing da Enter** 🚀
"""
    with open('README.md', 'w') as f:
        f.write(readme.strip())
    print("✅ README.md criado")

def check_git_config():
    """Check and configure git if needed"""
    try:
        result = subprocess.run(['git', 'config', 'user.name'], capture_output=True, text=True)
        if not result.stdout.strip():
            print("⚠️ Git não está configurado")
            name = input("Digite seu nome para Git: ")
            email = input("Digite seu email para Git: ")
            subprocess.run(['git', 'config', '--global', 'user.name', name])
            subprocess.run(['git', 'config', '--global', 'user.email', email])
            print("✅ Git configurado")
        else:
            print(f"✅ Git já configurado para: {result.stdout.strip()}")
    except FileNotFoundError:
        print("❌ Git não encontrado. Instale Git: https://git-scm.com/")
        sys.exit(1)

def deploy_to_github():
    """Deploy code to your GitHub repository"""
    repo_url = "https://github.com/userlinklearner/enter-billing-system.git"
    
    print(f"🚀 Fazendo deploy para: {repo_url}")
    
    try:
        # Check current remote URL
        result = subprocess.run(['git', 'remote', 'get-url', 'origin'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            current_url = result.stdout.strip()
            print(f"🔍 Remote atual: {current_url}")
            
            # Check if URL is correct
            if "SEU-USUARIO" in current_url or current_url != repo_url:
                print("🔧 Corrigindo URL do repositório...")
                subprocess.run(['git', 'remote', 'set-url', 'origin', repo_url], check=True)
                print("✅ URL corrigida")
        else:
            # Add remote origin
            subprocess.run(['git', 'remote', 'add', 'origin', repo_url], check=True)
            print("✅ Remote origin adicionado")
        
        # Check if we're on main branch
        result = subprocess.run(['git', 'branch', '--show-current'], 
                              capture_output=True, text=True)
        current_branch = result.stdout.strip()
        
        if current_branch != 'main':
            print(f"🔄 Mudando de '{current_branch}' para 'main'...")
            subprocess.run(['git', 'checkout', '-b', 'main'], check=False)
        
        # Add all files
        subprocess.run(['git', 'add', '.'], check=True)
        print("✅ Arquivos adicionados")
        
        # Commit
        commit_message = "Deploy Enter Billing System to Streamlit Cloud"
        result = subprocess.run(['git', 'commit', '-m', commit_message], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Commit realizado")
        else:
            print("ℹ️ Nenhuma alteração para commit")
        
        # Push to GitHub
        print("📤 Enviando para GitHub...")
        result = subprocess.run(['git', 'push', '-u', 'origin', 'main'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Código enviado para GitHub!")
            return True
        else:
            print("❌ Erro no push:")
            print(result.stderr)
            
            # Try to diagnose the issue
            if "Repository not found" in result.stderr:
                print("\n🔍 DIAGNÓSTICO:")
                print("1. Verifique se o repositório existe: https://github.com/userlinklearner/enter-billing-system")
                print("2. Verifique se você tem permissão de escrita")
                print("3. Talvez precise fazer login no Git:")
                print("   git config --global user.name 'Seu Nome'")
                print("   git config --global user.email 'seu@email.com'")
                
            elif "Authentication failed" in result.stderr:
                print("\n🔐 PROBLEMA DE AUTENTICAÇÃO:")
                print("1. Configure seu token do GitHub:")
                print("   https://github.com/settings/tokens")
                print("2. Use o token como senha quando solicitado")
                
            return False
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro no deploy: {e}")
        return False

def show_streamlit_cloud_instructions():
    """Show instructions for Streamlit Cloud deployment"""
    instructions = """
🌐 DEPLOY NO STREAMLIT CLOUD (FINAL):

1️⃣ ACESSE STREAMLIT CLOUD:
   🔗 https://share.streamlit.io

2️⃣ FAÇA LOGIN:
   - Use sua conta GitHub (userlinklearner)
   - Autorize o Streamlit Cloud

3️⃣ CRIAR NOVA APP:
   - Clique "New app"
   - Repository: userlinklearner/enter-billing-system
   - Branch: main
   - Main file path: simple_web.py
   - App URL (personalizar): enter-billing-system

4️⃣ DEPLOY:
   - Clique "Deploy!"
   - Aguarde 2-3 minutos

5️⃣ PRONTO! 🎉
   ✅ URL final: https://enter-billing-system.streamlit.app
   ✅ Funcionará em qualquer dispositivo
   ✅ Updates automáticos quando você fizer push

📱 COMPARTILHAR COM EQUIPE:
   - Envie o link: https://enter-billing-system.streamlit.app
   - Funciona em celular, tablet, desktop
   - Não precisa instalar nada
   - Acesso imediato
"""
    print(instructions)
    
    # Open Streamlit Cloud
    try:
        webbrowser.open('https://share.streamlit.io')
        print("🌐 Abrindo Streamlit Cloud no navegador...")
    except:
        print("💡 Abra manualmente: https://share.streamlit.io")

def main():
    print("🚀 DEPLOY ENTER BILLING SYSTEM")
    print("=" * 50)
    print("🎯 Repositório: https://github.com/userlinklearner/enter-billing-system")
    print("=" * 50)
    
    # Step 1: Create deployment files
    create_deployment_files()
    
    # Step 2: Check git config
    check_git_config()
    
    # Step 3: Deploy to GitHub
    if deploy_to_github():
        print("\n" + "="*50)
        print("✅ CÓDIGO ENVIADO PARA GITHUB!")
        print("="*50)
        
        # Step 4: Show Streamlit Cloud instructions
        show_streamlit_cloud_instructions()
        
        print("\n" + "="*50)
        print("🎯 PRÓXIMOS PASSOS:")
        print("1. Siga as instruções acima")
        print("2. Em 5 minutos sua app estará online")
        print("3. Compartilhe com a equipe Finance")
        print("="*50)
    else:
        print("\n❌ Erro no deploy. Verifique as mensagens acima.")

if __name__ == '__main__':
    main()
