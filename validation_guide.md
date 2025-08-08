# 📋 GUIA DE VALIDAÇÃO - Enter Billing System

## 🎯 O que o Sistema Verifica

### ✅ Estrutura do Arquivo Excel

#### Abas Obrigatórias
- **"Consumo de Maio"** - Dados de consumo dos clientes

#### Abas de Precificação (Opcionais)
- **"MercadoLibre"** - Regras do Mercado Livre
- **"Santander"** - Regras do Santander  
- **"Airbnb"** - Regras do Airbnb
- **"Agibank"** - Regras do Agibank
- **"Itau"** - Regras do Itaú

### ✅ Dados de Consumo

#### Colunas Obrigatórias
- **customer_name** - Nome do cliente (obrigatório)

#### Verificações Automáticas
- ❌ Clientes com nomes vazios
- ❌ Registros duplicados  
- ⚠️ Clientes com poucos casos (< 10)
- ⚠️ Clientes com muitos casos (> 10.000)
- ⚠️ Variações nos nomes dos clientes

## 🚨 Tipos de Mensagens

### ❌ ERROS (Impedem processamento)
- Aba "Consumo de Maio" não encontrada
- Coluna "customer_name" não encontrada
- Arquivo corrompido ou ilegível

### ⚠️ AVISOS (Processamento continua)
- Abas de precificação não encontradas → Usa preço padrão R$ 150/caso
- Nomes de clientes inconsistentes → Verificar padronização
- Dados em branco → Podem afetar precisão
- Registros duplicados → Podem gerar cobrança dupla

## 🔧 Como Resolver Problemas Comuns

### Problema: "Aba 'Consumo de Maio' não encontrada"
**Solução:**
1. Abra o arquivo Excel
2. Clique com botão direito na aba
3. Renomeie para exatamente "Consumo de Maio"
4. Salve o arquivo

### Problema: "Coluna 'customer_name' não encontrada"  
**Solução:**
1. Na aba "Consumo de Maio", primeira linha deve ter cabeçalhos
2. Uma coluna deve se chamar exatamente "customer_name"
3. Verifique se não há espaços extras: "customer_name " ❌

### Problema: "Nomes de clientes inconsistentes"
**Exemplos de variações detectadas:**
- ✅ "Mercado Livre" 
- ❌ "mercado livre", "MercadoLibre", "ML"

**Solução:**
- Padronize os nomes na planilha
- Use sempre a mesma grafia

### Problema: "Registros duplicados"
**Solução:**
1. No Excel: Dados → Remover Duplicatas
2. Ou revise manualmente os dados

## 📊 Qualidade dos Dados

### Indicadores de Boa Qualidade
- ✅ Todos os clientes têm nomes padronizados
- ✅ Nenhum registro duplicado
- ✅ Abas de precificação completas
- ✅ Volumes de casos dentro do esperado

### Sinais de Atenção
- ⚠️ Cliente com 3 casos apenas → Verificar se está correto
- ⚠️ Cliente com 50.000 casos → Verificar se não há erro
- ⚠️ "Mercado Livre" e "MercadoLibre" → Unificar nomenclatura

## 🛠️ Preparação do Arquivo

### Checklist Antes do Upload
- [ ] Aba "Consumo de Maio" existe
- [ ] Coluna "customer_name" existe
- [ ] Nomes dos clientes estão padronizados
- [ ] Dados duplicados foram removidos
- [ ] Abas de precificação estão completas
- [ ] Arquivo foi salvo no formato .xlsx

### Dicas de Preparação
1. **Backup** - Sempre faça uma cópia do arquivo original
2. **Verificação** - Abra o arquivo no Excel antes do upload
3. **Limpeza** - Remova linhas/colunas vazias desnecessárias
4. **Padronização** - Use nomes consistentes para clientes

## 📞 Quando Solicitar Ajuda

### Contate o Suporte Se:
- ❌ Erros persistem após seguir o guia
- ❌ Estrutura do arquivo está muito diferente
- ❌ Precisa de nova regra de precificação
- ❌ Sistema apresenta comportamento inesperado

### Informações para Incluir no Contato:
1. Print da tela de erro
2. Arquivo Excel (se possível)
3. Mês que está tentando processar
4. Passos que já tentou para resolver

---

📧 **Suporte:** billing@enter.com  
📱 **WhatsApp:** (11) 99999-9999  
📖 **Documentação:** Este arquivo sempre atualizado
