# 💰 Enter Billing System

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