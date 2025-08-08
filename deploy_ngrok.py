#!/usr/bin/env python3
"""
Deploy Enter Billing with ngrok (INSTANT ACCESS)
Perfect for immediate sharing without GitHub setup
"""

import subprocess
import sys
import time
import threading
from pathlib import Path

def install_ngrok():
    """Instructions to install ngrok"""
    instructions = """
📦 INSTALAR NGROK (1 minuto):

🪟 WINDOWS:
1. Vá para: https://ngrok.com/download
2. Baixe ngrok-v3-stable-windows-amd64.zip
3. Extraia para C:\\ngrok\\
4. Adicione C:\\ngrok\\ ao PATH

🐧 LINUX/MAC:
wget https://bin.equinox.io/c/4VmDzA7iaHb/ngrok-stable-linux-amd64.zip
unzip ngrok-stable-linux-amd64.zip
sudo mv ngrok /usr/local/bin

✅ TESTAR:
ngrok --version
"""
    print(instructions)

def setup_ngrok_auth():
    """Setup ngrok authentication"""
    print("🔐 CONFIGURAR NGROK:")
    print("1. Crie conta GRÁTIS em: https://dashboard.ngrok.com/signup")
    print("2. Copie seu authtoken")
    print("3. Execute: ngrok config add-authtoken SEU_TOKEN")
    print()

def start_streamlit():
    """Start Streamlit in background"""
    print("🚀 Iniciando Streamlit...")
    process = subprocess.Popen([
        sys.executable, '-m', 'streamlit', 'run', 'simple_web.py',
        '--server.port', '8501',
        '--server.headless', 'true'
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Wait for Streamlit to start
    time.sleep(5)
    return process

def start_ngrok():
    """Start ngrok tunnel"""
    print("🌐 Criando túnel público...")
    try:
        # Start ngrok
        process = subprocess.Popen([
            'ngrok', 'http', '8501'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Give ngrok time to start
        time.sleep(3)
        
        # Get the public URL
        try:
            result = subprocess.run(['curl', '-s', 'http://localhost:4040/api/tunnels'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                import json
                tunnels = json.loads(result.stdout)
                if tunnels['tunnels']:
                    public_url = tunnels['tunnels'][0]['public_url']
                    return process, public_url
        except:
            pass
        
        return process, "http://localhost:8501 (ngrok não configurado)"
        
    except FileNotFoundError:
        print("❌ ngrok não encontrado")
        return None, None

def main():
    print("⚡ DEPLOY INSTANTÂNEO - ENTER BILLING")
    print("=" * 50)
    
    # Check if ngrok is installed
    try:
        subprocess.run(['ngrok', '--version'], check=True, capture_output=True)
        ngrok_installed = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        ngrok_installed = False
    
    if not ngrok_installed:
        print("📦 ngrok não encontrado")
        install_ngrok()
        print("\nApós instalar o ngrok, execute este script novamente")
        return
    
    # Setup auth if needed
    setup_ngrok_auth()
    
    # Start Streamlit
    streamlit_process = start_streamlit()
    
    # Start ngrok
    ngrok_process, public_url = start_ngrok()
    
    if ngrok_process:
        print("\n" + "🎉 SISTEMA ONLINE!" + " " * 20)
        print("=" * 50)
        print(f"🌐 URL Pública: {public_url}")
        print("📱 Compartilhe este link com qualquer pessoa")
        print("💻 Funciona em qualquer dispositivo")
        print("=" * 50)
        print("\n⚠️  IMPORTANTE:")
        print("- Mantenha este terminal aberto")
        print("- Quando fechar, o link para de funcionar")
        print("- Para parar: Ctrl+C")
        print("\n🔄 Para uso permanente, use o deploy no Streamlit Cloud")
        
        try:
            # Keep running
            while True:
                time.sleep(60)
        except KeyboardInterrupt:
            print("\n👋 Encerrando...")
            if streamlit_process:
                streamlit_process.terminate()
            if ngrok_process:
                ngrok_process.terminate()
    else:
        print("❌ Não foi possível iniciar ngrok")
        print("💡 Use: python deploy_streamlit_cloud.py (opção permanente)")

if __name__ == '__main__':
    main()
