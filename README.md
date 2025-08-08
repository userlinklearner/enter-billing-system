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