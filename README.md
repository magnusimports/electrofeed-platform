# ElectroFeed - Plataforma de Feed de Preços de Eletrônicos

## 📱 Sobre o Projeto

O **ElectroFeed** é uma plataforma web completa que agrega ofertas de produtos eletrônicos de fornecedores via WhatsApp, organizando-as em um feed estruturado para usuários com assinatura ativa.

### 🎯 Funcionalidades Principais

- **Sistema de Autenticação**: Login/registro seguro com JWT
- **Assinaturas Pagas**: Planos mensais e anuais via Stripe
- **Integração WhatsApp**: Recebimento automático de listas de preços
- **Feed de Produtos**: Exibição organizada com filtros avançados
- **Contato Direto**: Integração WhatsApp para contato com fornecedores
- **Painel Administrativo**: Gestão de fornecedores e produtos

## 🏗️ Arquitetura

### Backend (Flask)
- **Framework**: Flask + PostgreSQL
- **Autenticação**: JWT com Flask-JWT-Extended
- **Pagamentos**: Integração Stripe
- **WhatsApp**: Webhook para recebimento de mensagens
- **API RESTful**: Endpoints organizados por funcionalidade

### Frontend (React)
- **Framework**: React 18 + Vite
- **UI**: Tailwind CSS + shadcn/ui
- **Estado**: Context API
- **Roteamento**: React Router
- **Build**: Vite para otimização

### Banco de Dados (PostgreSQL)
- **Usuários**: Autenticação e perfis
- **Produtos**: Catálogo com preços e categorias
- **Fornecedores**: Informações e verificação
- **Assinaturas**: Controle de pagamentos
- **Mensagens**: Log de WhatsApp

## 🚀 Instalação e Configuração

### Pré-requisitos
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Git

### 1. Clone o Repositório
```bash
git clone <repository-url>
cd electronics_feed_platform
```

### 2. Configuração do Backend

#### Instalar Dependências
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

#### Configurar Banco de Dados
```bash
# Instalar PostgreSQL
sudo apt install postgresql postgresql-contrib

# Criar banco e usuário
sudo -u postgres psql
CREATE DATABASE electronics_feed_db;
CREATE USER electronics_user WITH PASSWORD 'sua_senha_aqui';
GRANT ALL PRIVILEGES ON DATABASE electronics_feed_db TO electronics_user;
\q
```

#### Configurar Variáveis de Ambiente
Crie o arquivo `.env`:
```env
# Banco de Dados
DATABASE_URL=postgresql://electronics_user:sua_senha_aqui@localhost/electronics_feed_db

# JWT
JWT_SECRET_KEY=sua_chave_jwt_super_secreta_aqui

# Stripe
STRIPE_SECRET_KEY=sk_test_sua_chave_stripe_aqui
STRIPE_PUBLISHABLE_KEY=pk_test_sua_chave_publica_stripe_aqui

# WhatsApp
WHATSAPP_VERIFY_TOKEN=seu_token_verificacao_whatsapp
WHATSAPP_ACCESS_TOKEN=seu_token_acesso_whatsapp

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
```

#### Executar Migrações
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 3. Configuração do Frontend

#### Instalar Dependências
```bash
cd frontend
pnpm install
```

#### Configurar API
Edite `frontend/src/lib/api.js` se necessário:
```javascript
const API_BASE_URL = 'http://localhost:5000';
```

### 4. Executar a Aplicação

#### Backend
```bash
# Na pasta raiz
source venv/bin/activate
python src/main.py
```

#### Frontend
```bash
# Na pasta frontend
cd frontend
pnpm run dev
```

A aplicação estará disponível em:
- **Frontend**: http://localhost:5173
- **Backend**: http://localhost:5000

## 📚 Uso da Aplicação

### Para Usuários

1. **Registro**: Crie uma conta na página de registro
2. **Assinatura**: Escolha um plano (mensal ou anual)
3. **Feed**: Acesse o feed de produtos após pagamento
4. **Filtros**: Use busca e filtros para encontrar produtos
5. **Contato**: Clique no botão WhatsApp para contatar fornecedores

### Para Fornecedores

1. **WhatsApp**: Envie listas de produtos para o número configurado
2. **Formato**: Use formato "Produto - R$ Preço" por linha
3. **Verificação**: Aguarde verificação para aparecer como "Verificado"

Exemplo de mensagem:
```
iPhone 15 Pro Max 256GB - R$ 8.999,99
Samsung Galaxy S24 Ultra - R$ 7.499,99
MacBook Pro M3 14" - R$ 15.999,99
```

## 🔧 Configuração do WhatsApp Business API

### 1. Meta for Developers
1. Acesse https://developers.facebook.com
2. Crie um app do tipo "Business"
3. Adicione o produto "WhatsApp"

### 2. Configurar Webhook
- **URL**: `https://seu-dominio.com/api/whatsapp/webhook`
- **Token**: Valor definido em `WHATSAPP_VERIFY_TOKEN`
- **Campos**: `messages`

### 3. Testar Integração
```bash
# Simular mensagem WhatsApp
curl -X POST http://localhost:5000/api/whatsapp/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [{
      "changes": [{
        "field": "messages",
        "value": {
          "messages": [{
            "from": "5511999999999",
            "type": "text",
            "text": {"body": "iPhone 15 - R$ 4.500,00"},
            "timestamp": "1642678800"
          }],
          "contacts": [{
            "wa_id": "5511999999999",
            "profile": {"name": "Fornecedor Teste"}
          }]
        }
      }]
    }]
  }'
```

## 🎨 Personalização

### Temas e Cores
Edite `frontend/tailwind.config.js`:
```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        primary: '#3b82f6',    // Azul principal
        secondary: '#64748b',  // Cinza secundário
        accent: '#10b981',     // Verde de destaque
      }
    }
  }
}
```

### Planos de Assinatura
Edite `src/routes/payment.py`:
```python
SUBSCRIPTION_PLANS = {
    'monthly': {
        'name': 'Plano Mensal',
        'price': 2999,  # R$ 29,99
        'interval': 'month'
    },
    'annual': {
        'name': 'Plano Anual', 
        'price': 29999,  # R$ 299,99
        'interval': 'year'
    }
}
```

## 🚀 Deploy em Produção

### Heroku
```bash
# Instalar Heroku CLI
# Fazer login: heroku login

# Criar app
heroku create seu-app-name

# Configurar variáveis
heroku config:set DATABASE_URL=postgresql://...
heroku config:set JWT_SECRET_KEY=...
heroku config:set STRIPE_SECRET_KEY=...

# Deploy
git push heroku main
```

### Vercel (Frontend)
```bash
# Instalar Vercel CLI
npm i -g vercel

# Na pasta frontend
cd frontend
vercel --prod
```

### Railway (Backend)
1. Conecte seu repositório no Railway
2. Configure as variáveis de ambiente
3. Deploy automático

## 📊 Monitoramento

### Logs da Aplicação
```bash
# Backend
tail -f logs/app.log

# Heroku
heroku logs --tail
```

### Métricas Importantes
- Número de usuários ativos
- Produtos processados por dia
- Taxa de conversão de assinaturas
- Mensagens WhatsApp recebidas
- Tempo de resposta da API

## 🔒 Segurança

### Boas Práticas Implementadas
- ✅ Senhas hasheadas com bcrypt
- ✅ Tokens JWT com expiração
- ✅ Validação de entrada em todas as APIs
- ✅ CORS configurado adequadamente
- ✅ Variáveis sensíveis em .env
- ✅ Rate limiting recomendado para produção

### Recomendações Adicionais
- Use HTTPS em produção
- Configure firewall no servidor
- Monitore logs de segurança
- Atualize dependências regularmente
- Faça backups regulares do banco

## 🐛 Solução de Problemas

### Erro de Conexão com Banco
```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Testar conexão
psql -h localhost -U electronics_user -d electronics_feed_db
```

### Erro de CORS
Verifique se o CORS está configurado no Flask:
```python
from flask_cors import CORS
CORS(app, origins=['http://localhost:5173'])
```

### WhatsApp não Recebe Mensagens
1. Verifique o token de verificação
2. Confirme a URL do webhook
3. Teste com ngrok para desenvolvimento

## 📞 Suporte

Para dúvidas e suporte:
- **Email**: suporte@electrofeed.com
- **Documentação**: Consulte os arquivos na pasta `docs/`
- **Issues**: Use o sistema de issues do repositório

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

---

**Desenvolvido com ❤️ para facilitar o comércio de eletrônicos no Brasil**

