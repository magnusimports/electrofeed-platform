# Guia de Integração WhatsApp Business API

## Configuração Necessária

### 1. WhatsApp Business API
Para usar a integração WhatsApp em produção, você precisa:

1. **Conta WhatsApp Business**
   - Criar uma conta no WhatsApp Business
   - Verificar o número de telefone

2. **Meta for Developers**
   - Criar uma conta em https://developers.facebook.com
   - Criar um app do tipo "Business"
   - Adicionar o produto "WhatsApp"

3. **Configuração do Webhook**
   - URL do webhook: `https://seu-dominio.com/api/whatsapp/webhook`
   - Token de verificação: definido em `WHATSAPP_VERIFY_TOKEN`
   - Campos de assinatura: `messages`

### 2. Variáveis de Ambiente
Adicione no arquivo `.env`:

```env
WHATSAPP_VERIFY_TOKEN=seu_token_de_verificacao_aqui
WHATSAPP_ACCESS_TOKEN=seu_access_token_aqui
```

### 3. Configuração do Webhook

#### Verificação (GET)
O WhatsApp enviará uma requisição GET para verificar o webhook:
```
GET /api/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=SEU_TOKEN&hub.challenge=CHALLENGE
```

#### Recebimento de Mensagens (POST)
Mensagens serão enviadas via POST no formato:
```json
{
  "entry": [
    {
      "changes": [
        {
          "field": "messages",
          "value": {
            "messages": [
              {
                "from": "5511999999999",
                "type": "text",
                "text": {
                  "body": "iPhone 15 Pro - R$ 4.500,00\nSamsung Galaxy S24 - R$ 3.200,00"
                },
                "timestamp": "1642678800"
              }
            ],
            "contacts": [
              {
                "wa_id": "5511999999999",
                "profile": {
                  "name": "Fornecedor Tech"
                }
              }
            ]
          }
        }
      ]
    }
  ]
}
```

## Funcionamento do Sistema

### 1. Recebimento de Mensagens
- Webhook recebe mensagens do WhatsApp
- Sistema identifica fornecedor pelo número
- Mensagem é salva na tabela `whatsapp_messages`

### 2. Processamento de Produtos
O sistema usa regex para extrair produtos das mensagens:

**Padrões suportados:**
- `iPhone 15 - R$ 4.500,00`
- `Samsung Galaxy S24 R$3500`
- `MacBook Pro M3 15.999,99`

**Extração automática:**
- Nome do produto
- Preço (com conversão de formato)
- Categoria (baseada em palavras-chave)
- Marca (baseada em palavras-chave)

### 3. Validações
- Preço entre R$ 1,00 e R$ 1.000.000,00
- Nome do produto entre 3 e 200 caracteres
- Fornecedor deve estar cadastrado

### 4. Categorização Automática
O sistema categoriza produtos automaticamente:

- **Smartphones**: iPhone, Galaxy, smartphone, celular
- **Notebooks**: MacBook, notebook, laptop, ThinkPad
- **Tablets**: iPad, tablet
- **Games**: PlayStation, Xbox, Nintendo, PS5
- **Acessórios**: fone, headphone, carregador, cabo
- **TV**: TV, televisão, smart TV
- **Áudio**: speaker, caixa de som, soundbar

## Testando a Integração

### 1. Teste Local
Para testar localmente, use ngrok para expor o webhook:

```bash
# Instalar ngrok
npm install -g ngrok

# Expor porta 5000
ngrok http 5000

# URL do webhook será: https://abc123.ngrok.io/api/whatsapp/webhook
```

### 2. Simulação de Mensagem
Você pode simular uma mensagem enviando POST para o webhook:

```bash
curl -X POST http://localhost:5000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [
      {
        "changes": [
          {
            "field": "messages",
            "value": {
              "messages": [
                {
                  "from": "5511999999999",
                  "type": "text",
                  "text": {
                    "body": "iPhone 15 Pro Max 256GB - R$ 8.999,99\nSamsung Galaxy S24 Ultra - R$ 7.499,99\nMacBook Pro M3 14 polegadas - R$ 15.999,99"
                  },
                  "timestamp": "1642678800"
                }
              ],
              "contacts": [
                {
                  "wa_id": "5511999999999",
                  "profile": {
                    "name": "TechStore SP"
                  }
                }
              ]
            }
          }
        ]
      }
    ]
  }'
```

## APIs Disponíveis

### Fornecedores
- `GET /api/whatsapp/suppliers` - Lista fornecedores
- `POST /api/whatsapp/suppliers/{id}/verify` - Verifica fornecedor

### Mensagens
- `GET /api/whatsapp/messages` - Lista mensagens recebidas

### Produtos
- `GET /api/products` - Lista produtos com filtros
- `GET /api/products/stats` - Estatísticas dos produtos
- `GET /api/products/categories` - Lista categorias
- `GET /api/products/brands` - Lista marcas

## Monitoramento

### Logs
O sistema registra logs para:
- Mensagens recebidas
- Produtos extraídos
- Erros de processamento
- Fornecedores criados

### Métricas
Acompanhe:
- Número de mensagens processadas
- Produtos extraídos por dia
- Taxa de sucesso na extração
- Fornecedores ativos

## Segurança

### Validação de Webhook
- Token de verificação obrigatório
- Validação de origem das mensagens
- Rate limiting recomendado

### Dados Sensíveis
- Números de telefone são normalizados
- Mensagens são armazenadas para auditoria
- Acesso restrito a usuários autenticados

## Limitações Atuais

1. **Formato de Mensagem**: Sistema funciona melhor com listas estruturadas
2. **Idioma**: Otimizado para português brasileiro
3. **Categorização**: Baseada em palavras-chave simples
4. **Preços**: Suporta formato brasileiro (R$ 1.234,56)

## Melhorias Futuras

1. **IA para Extração**: Usar NLP para melhor extração
2. **Imagens**: Processar imagens de produtos
3. **Validação**: Verificar duplicatas e preços suspeitos
4. **Notificações**: Alertas para novos produtos
5. **Analytics**: Dashboard de métricas avançadas

