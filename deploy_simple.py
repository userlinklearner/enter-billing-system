#!/usr/bin/env python3
"""
Deploy Enter Billing - SUPER SIMPLES
Escolha a melhor opção para você
"""

import subprocess
import sys

def show_options():
    """Show deployment options"""
    options = """
🚀 OPÇÕES DE DEPLOY - ENTER BILLING
==================================

1️⃣ STREAMLIT CLOUD (RECOMENDADO) 🌟
   ✅ 100% GRÁTIS para sempre
   ✅ URL permanente (ex: enter-billing.streamlit.app)
   ✅ HTTPS automático
   ✅ Zero manutenção
   ❓ Precisa: GitHub (5 min para configurar)
   
2️⃣ NGROK (INSTANTÂNEO) ⚡
   ✅ Online em 30 segundos
   ✅ Não precisa GitHub
   ✅ Perfeito para testes
   ❌ URL muda toda vez
   ❌ Para quando fecha o computador
   
3️⃣ LOCALHOST (APENAS VOCÊ) 💻
   ✅ Mais rápido
   ✅ Seus dados não saem do computador
   ❌ Só você pode usar
   ❌ Precisa deixar computador ligado

4️⃣ HEROKU (AVANÇADO) 🏗️
   ✅ Profissional
   ✅ URL permanente
   💰 Pago ($7/mês)
   ❓ Mais complexo para configurar
"""
    print(options)

def run_option(choice):
    """Run selected deployment option"""
    if choice == '1':
        print("🌟 Iniciando deploy no Streamlit Cloud...")
        subprocess.run([sys.executable, 'deploy_streamlit_cloud.py'])
    
    elif choice == '2':
        print("⚡ Iniciando deploy instantâneo...")
        subprocess.run([sys.executable, 'deploy_ngrok.py'])
    
    elif choice == '3':
        print("💻 Iniciando localmente...")
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'simple_web.py'])
    
    elif choice == '4':
        print("🏗️ Deploy no Heroku...")
        create_heroku_files()
        show_heroku_instructions()
    
    else:
        print("❌ Opção inválida")

def create_heroku_files():
    """Create files for Heroku deployment"""
    # Procfile
    with open('Procfile', 'w') as f:
        f.write('web: streamlit run simple_web.py --server.port=$PORT --server.address=0.0.0.0')
    
    # runtime.txt
    with open('runtime.txt', 'w') as f:
        f.write('python-3.9.18')
    
    # requirements.txt (if not exists)
    requirements = """
streamlit>=1.28.0
pandas>=1.5.0
openpyxl>=3.0.0
reportlab>=3.6.0
"""
    with open('requirements.txt', 'w') as f:
        f.write(requirements.strip())
    
    print("✅ Arquivos do Heroku criados")

def show_heroku_instructions():
    """Show Heroku deployment instructions"""
    instructions = """
🏗️ DEPLOY NO HEROKU:

1. Instale Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli
2. Execute:
   heroku login
   heroku create enter-billing-app
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main

💰 Custo: $7/mês (plano básico)
🌐 URL: https://enter-billing-app.herokuapp.com
"""
    print(instructions)

def main():
    print("🚀 DEPLOY ENTER BILLING")
    print("=" * 40)
    
    show_options()
    
    print("\n" + "=" * 40)
    choice = input("Escolha uma opção (1-4): ").strip()
    
    run_option(choice)

if __name__ == '__main__':
    main()
