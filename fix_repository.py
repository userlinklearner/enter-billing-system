#!/usr/bin/env python3
"""
Fix GitHub Repository Connection
Resolve authentication and URL issues
"""

import subprocess
import sys

def check_repository_exists():
    """Check if the GitHub repository exists"""
    repo_url = "https://github.com/userlinklearner/enter-billing-system"
    
    print(f"🔍 Verificando se o repositório existe: {repo_url}")
    
    try:
        import requests
        response = requests.get(repo_url)
        if response.status_code == 200:
            print("✅ Repositório existe e é acessível")
            return True
        elif response.status_code == 404:
            print("❌ Repositório não encontrado")
            return False
        else:
            print(f"⚠️ Status HTTP: {response.status_code}")
            return False
    except ImportError:
        print("ℹ️ Não foi possível verificar automaticamente")
        return True

def fix_git_config():
    """Fix git configuration"""
    print("🔧 Configurando Git...")
    
    try:
        # Check current config
        result = subprocess.run(['git', 'config', 'user.name'], capture_output=True, text=True)
        if not result.stdout.strip():
            name = input("Digite seu nome para Git: ")
            subprocess.run(['git', 'config', '--global', 'user.name', name])
        
        result = subprocess.run(['git', 'config', 'user.email'], capture_output=True, text=True)
        if not result.stdout.strip():
            email = input("Digite seu email para Git: ")
            subprocess.run(['git', 'config', '--global', 'user.email', email])
        
        print("✅ Git configurado")
        return True
        
    except Exception as e:
        print(f"❌ Erro na configuração: {e}")
        return False

def fix_remote_url():
    """Fix the remote repository URL"""
    correct_url = "https://github.com/userlinklearner/enter-billing-system.git"
    
    print("🔧 Corrigindo URL do repositório...")
    
    try:
        # Remove existing remote if exists
        subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
        
        # Add correct remote
        subprocess.run(['git', 'remote', 'add', 'origin', correct_url], check=True)
        
        # Verify
        result = subprocess.run(['git', 'remote', 'get-url', 'origin'], capture_output=True, text=True)
        if result.stdout.strip() == correct_url:
            print("✅ URL do repositório corrigida")
            return True
        else:
            print(f"⚠️ URL atual: {result.stdout.strip()}")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao corrigir URL: {e}")
        return False

def test_connection():
    """Test connection to GitHub"""
    print("🧪 Testando conexão com GitHub...")
    
    try:
        result = subprocess.run(['git', 'ls-remote', 'origin'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ Conexão com GitHub funcionando")
            return True
        else:
            print("❌ Falha na conexão:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Timeout na conexão")
        return False
    except Exception as e:
        print(f"❌ Erro na conexão: {e}")
        return False

def show_manual_instructions():
    """Show manual instructions for GitHub setup"""
    instructions = """
🔧 INSTRUÇÕES MANUAIS PARA RESOLVER:

1️⃣ VERIFICAR REPOSITÓRIO:
   - Acesse: https://github.com/userlinklearner/enter-billing-system
   - Se não existir, crie um novo repositório:
     * Nome: enter-billing-system
     * Público ou Privado
     * NÃO marque "Add a README file"

2️⃣ CONFIGURAR AUTENTICAÇÃO:
   - Gere um Personal Access Token:
     * https://github.com/settings/tokens
     * Clique "Generate new token (classic)"
     * Marque "repo" permissions
     * Copie o token

3️⃣ CONFIGURAR GIT:
   git config --global user.name "userlinklearner"
   git config --global user.email "seu@email.com"

4️⃣ TENTAR NOVAMENTE:
   git remote set-url origin https://github.com/userlinklearner/enter-billing-system.git
   git push -u origin main
   (Use o token como senha quando solicitado)

5️⃣ ALTERNATIVA - CRIAR NOVO REPOSITÓRIO:
   - Vá para: https://github.com/new
   - Nome: enter-billing-system
   - Depois execute novamente o deploy
"""
    print(instructions)

def main():
    print("🔧 CORRIGINDO CONEXÃO COM GITHUB")
    print("=" * 50)
    
    # Step 1: Check if repository exists
    repo_exists = check_repository_exists()
    
    # Step 2: Fix git config
    git_ok = fix_git_config()
    
    # Step 3: Fix remote URL
    url_ok = fix_remote_url()
    
    # Step 4: Test connection
    if repo_exists and git_ok and url_ok:
        connection_ok = test_connection()
        
        if connection_ok:
            print("\n✅ TUDO CORRIGIDO!")
            print("Agora execute: python deploy_to_github.py")
        else:
            print("\n⚠️ Problema de conexão persiste")
            show_manual_instructions()
    else:
        print("\n⚠️ Alguns problemas não foram resolvidos")
        show_manual_instructions()

if __name__ == '__main__':
    main()
