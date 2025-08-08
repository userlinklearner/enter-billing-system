#!/usr/bin/env python3
"""
Simple Deploy Fix for Enter Billing
Handles common GitHub issues automatically
"""

import subprocess
import sys
import os

def main():
    print("🚀 DEPLOY SIMPLES - ENTER BILLING")
    print("=" * 50)
    
    # Step 1: Create/update files
    print("📝 Criando arquivos necessários...")
    
    # requirements.txt
    with open('requirements.txt', 'w') as f:
        f.write("""streamlit>=1.28.0
pandas>=1.5.0
openpyxl>=3.0.0
reportlab>=3.6.0
pathlib2
""")
    
    # .streamlit/config.toml
    os.makedirs('.streamlit', exist_ok=True)
    with open('.streamlit/config.toml', 'w') as f:
        f.write("""[theme]
primaryColor = "#1f4788"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
""")
    
    print("✅ Arquivos criados")
    
    # Step 2: Initialize git if needed
    if not os.path.exists('.git'):
        subprocess.run(['git', 'init'])
        subprocess.run(['git', 'branch', '-M', 'main'])
        print("✅ Git inicializado")
    
    # Step 3: Set correct remote
    correct_url = "https://github.com/userlinklearner/enter-billing-system.git"
    
    # Remove old remote and add new one
    subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
    subprocess.run(['git', 'remote', 'add', 'origin', correct_url])
    print(f"✅ Remote configurado: {correct_url}")
    
    # Step 4: Add and commit
    subprocess.run(['git', 'add', '.'])
    result = subprocess.run(['git', 'commit', '-m', 'Deploy Enter Billing System'], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Commit realizado")
    else:
        print("ℹ️ Sem alterações para commit")
    
    # Step 5: Try to push
    print("📤 Enviando para GitHub...")
    result = subprocess.run(['git', 'push', '-u', 'origin', 'main'], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print("🎉 SUCESSO! Código enviado para GitHub")
        print("\n🌐 Próximo passo:")
        print("1. Acesse: https://share.streamlit.io")
        print("2. Conecte seu GitHub")
        print("3. Selecione: userlinklearner/enter-billing-system")
        print("4. Main file: simple_web.py")
        print("5. Deploy!")
        print("\n🔗 Sua app ficará em: https://enter-billing-system.streamlit.app")
        
    else:
        print("⚠️ Problema no push. Tentativas de solução:")
        
        if "Repository not found" in result.stderr:
            print("\n🔧 SOLUÇÃO 1 - Criar repositório:")
            print("1. Acesse: https://github.com/new")
            print("2. Nome: enter-billing-system")
            print("3. Clique 'Create repository'")
            print("4. Execute este script novamente")
            
        elif "Authentication failed" in result.stderr:
            print("\n🔧 SOLUÇÃO 2 - Configurar autenticação:")
            print("1. Acesse: https://github.com/settings/tokens")
            print("2. Gere um novo token")
            print("3. Execute: git push -u origin main")
            print("4. Use o token como senha")
            
        else:
            print(f"\n❌ Erro: {result.stderr}")
            print("\n🔧 SOLUÇÃO 3 - Configurar Git:")
            print("git config --global user.name 'userlinklearner'")
            print("git config --global user.email 'seu@email.com'")

if __name__ == '__main__':
    main()
