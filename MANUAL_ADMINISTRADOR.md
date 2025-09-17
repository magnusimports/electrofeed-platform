# Manual do Administrador - ElectroFeed

## 🔧 Administração do Sistema

Este manual destina-se aos administradores da plataforma ElectroFeed, fornecendo instruções para gerenciamento, manutenção e monitoramento do sistema.

## 📊 Dashboard Administrativo

### Acessando o Sistema
1. Faça login com uma conta de administrador
2. Acesse as rotas administrativas via API ou interface

### Principais Métricas
- Total de usuários registrados
- Assinaturas ativas/inativas
- Produtos cadastrados por dia
- Fornecedores verificados
- Receita mensal/anual

## 👥 Gestão de Usuários

### Listar Usuários
```bash
# Via API
curl -H "Authorization: Bearer TOKEN_ADMIN" \
  http://localhost:5000/api/admin/users
```

### Gerenciar Assinaturas
```python
# Ativar assinatura manualmente
from src.models.subscription import Subscription
from src.models.user import User, db

user = User.query.filter_by(email='usuario@email.com').first()
subscription = Subscription(
    user_id=user.id,
    plan_type='monthly',
    status='active',
    expires_at=datetime.utcnow() + timedelta(days=30)
)
db.session.add(subscription)
db.session.commit()
```

### Cancelar Assinatura
```python
# Cancelar assinatura
subscription = Subscription.query.filter_by(user_id=user_id).first()
subscription.status = 'cancelled'
subscription.cancelled_at = datetime.utcnow()
db.session.commit()
```

## 🏪 Gestão de Fornecedores

### Verificar Fornecedor
```bash
# Via API
curl -X POST \
  -H "Authorization: Bearer TOKEN_ADMIN" \
  http://localhost:5000/api/whatsapp/suppliers/SUPPLIER_ID/verify
```

### Listar Fornecedores Pendentes
```python
from src.models.supplier import Supplier

# Fornecedores não verificados
pending_suppliers = Supplier.query.filter_by(is_verified=False).all()
for supplier in pending_suppliers:
    print(f"ID: {supplier.id}, Nome: {supplier.name}, WhatsApp: {supplier.whatsapp_number}")
```

### Remover Fornecedor
```python
# Remover fornecedor e seus produtos
supplier = Supplier.query.get(supplier_id)
if supplier:
    # Remover produtos associados
    Product.query.filter_by(supplier_id=supplier.id).delete()
    # Remover fornecedor
    db.session.delete(supplier)
    db.session.commit()
```

## 📦 Gestão de Produtos

### Produtos Duplicados
```python
# Encontrar produtos duplicados
from sqlalchemy import func
from src.models.product import Product

duplicates = db.session.query(
    Product.name, 
    func.count(Product.id).label('count')
).group_by(Product.name).having(func.count(Product.id) > 1).all()

for name, count in duplicates:
    print(f"Produto: {name}, Duplicatas: {count}")
```

### Limpar Produtos Antigos
```python
# Remover produtos com mais de 30 dias
from datetime import datetime, timedelta

cutoff_date = datetime.utcnow() - timedelta(days=30)
old_products = Product.query.filter(Product.created_at < cutoff_date).all()

for product in old_products:
    db.session.delete(product)
db.session.commit()
```

### Atualizar Preços em Massa
```python
# Aplicar desconto de 10% em uma categoria
products = Product.query.filter_by(category='Smartphones').all()
for product in products:
    product.price = product.price * 0.9
db.session.commit()
```

## 💳 Gestão de Pagamentos

### Verificar Pagamentos Pendentes
```bash
# Listar payment intents pendentes no Stripe
curl -X GET \
  -H "Authorization: Bearer sk_test_..." \
  "https://api.stripe.com/v1/payment_intents?status=requires_payment_method"
```

### Reembolsar Pagamento
```python
import stripe
stripe.api_key = "sk_test_..."

# Reembolsar pagamento
refund = stripe.Refund.create(
    payment_intent='pi_...',
    amount=2999,  # Valor em centavos
    reason='requested_by_customer'
)
```

### Relatório de Receita
```python
# Receita por período
from src.models.subscription import Subscription
from sqlalchemy import func, extract

monthly_revenue = db.session.query(
    extract('year', Subscription.created_at).label('year'),
    extract('month', Subscription.created_at).label('month'),
    func.sum(Subscription.amount).label('total')
).filter(
    Subscription.status == 'active'
).group_by('year', 'month').all()

for year, month, total in monthly_revenue:
    print(f"{year}-{month:02d}: R$ {total/100:.2f}")
```

## 📱 Gestão do WhatsApp

### Monitorar Mensagens
```python
# Mensagens recebidas hoje
from src.models.whatsapp_message import WhatsappMessage

today = datetime.utcnow().date()
messages_today = WhatsappMessage.query.filter(
    WhatsappMessage.received_at >= today
).count()

print(f"Mensagens recebidas hoje: {messages_today}")
```

### Reprocessar Mensagem
```python
# Reprocessar mensagem que falhou
message = WhatsappMessage.query.get(message_id)
if message and not message.processed:
    from src.routes.whatsapp import extract_products_from_message
    
    products_count = extract_products_from_message(
        message.message_content,
        message.supplier_id,
        message.id
    )
    
    message.products_extracted = products_count
    message.processed = True
    message.processed_at = datetime.utcnow()
    db.session.commit()
```

### Estatísticas de Processamento
```python
# Taxa de sucesso no processamento
total_messages = WhatsappMessage.query.count()
processed_messages = WhatsappMessage.query.filter_by(processed=True).count()
success_rate = (processed_messages / total_messages) * 100

print(f"Taxa de sucesso: {success_rate:.1f}%")
```

## 🗄️ Backup e Manutenção

### Backup do Banco de Dados
```bash
# Backup completo
pg_dump -h localhost -U electronics_user electronics_feed_db > backup_$(date +%Y%m%d).sql

# Backup apenas dados
pg_dump -h localhost -U electronics_user --data-only electronics_feed_db > data_backup_$(date +%Y%m%d).sql
```

### Restaurar Backup
```bash
# Restaurar backup completo
psql -h localhost -U electronics_user electronics_feed_db < backup_20240115.sql

# Restaurar apenas dados
psql -h localhost -U electronics_user electronics_feed_db < data_backup_20240115.sql
```

### Limpeza de Logs
```bash
# Limpar logs antigos (manter últimos 30 dias)
find /var/log/electrofeed -name "*.log" -mtime +30 -delete

# Rotacionar logs
logrotate /etc/logrotate.d/electrofeed
```

### Otimização do Banco
```sql
-- Analisar tabelas
ANALYZE;

-- Reindexar tabelas principais
REINDEX TABLE users;
REINDEX TABLE products;
REINDEX TABLE suppliers;

-- Limpar estatísticas antigas
VACUUM ANALYZE;
```

## 📈 Monitoramento e Alertas

### Métricas Importantes
```python
# Script de monitoramento diário
def daily_metrics():
    # Novos usuários
    new_users = User.query.filter(
        User.created_at >= datetime.utcnow().date()
    ).count()
    
    # Novos produtos
    new_products = Product.query.filter(
        Product.created_at >= datetime.utcnow().date()
    ).count()
    
    # Assinaturas ativas
    active_subscriptions = Subscription.query.filter_by(status='active').count()
    
    # Receita do dia
    daily_revenue = db.session.query(func.sum(Subscription.amount)).filter(
        Subscription.created_at >= datetime.utcnow().date(),
        Subscription.status == 'active'
    ).scalar() or 0
    
    print(f"""
    === Métricas Diárias ===
    Novos usuários: {new_users}
    Novos produtos: {new_products}
    Assinaturas ativas: {active_subscriptions}
    Receita do dia: R$ {daily_revenue/100:.2f}
    """)
```

### Alertas Automáticos
```python
# Configurar alertas por email
import smtplib
from email.mime.text import MIMEText

def send_alert(subject, message):
    msg = MIMEText(message)
    msg['Subject'] = f"[ElectroFeed] {subject}"
    msg['From'] = "admin@electrofeed.com"
    msg['To'] = "admin@electrofeed.com"
    
    server = smtplib.SMTP('localhost')
    server.send_message(msg)
    server.quit()

# Verificar se há problemas
def check_system_health():
    # Verificar se há muitos produtos sem categoria
    uncategorized = Product.query.filter_by(category='Eletrônicos').count()
    if uncategorized > 100:
        send_alert("Muitos produtos sem categoria", 
                  f"{uncategorized} produtos precisam de categorização")
    
    # Verificar fornecedores não verificados
    unverified = Supplier.query.filter_by(is_verified=False).count()
    if unverified > 10:
        send_alert("Fornecedores pendentes", 
                  f"{unverified} fornecedores aguardam verificação")
```

## 🔒 Segurança e Auditoria

### Log de Ações Administrativas
```python
# Registrar ações administrativas
def log_admin_action(admin_user_id, action, details):
    log_entry = {
        'timestamp': datetime.utcnow().isoformat(),
        'admin_id': admin_user_id,
        'action': action,
        'details': details
    }
    
    with open('/var/log/electrofeed/admin_actions.log', 'a') as f:
        f.write(json.dumps(log_entry) + '\n')

# Exemplo de uso
log_admin_action(admin_id, 'supplier_verified', {'supplier_id': 123})
```

### Auditoria de Segurança
```bash
# Verificar tentativas de login falhadas
grep "Failed login" /var/log/electrofeed/app.log | tail -20

# Verificar acessos administrativos
grep "admin_action" /var/log/electrofeed/admin_actions.log | tail -10

# Monitorar uso de API
grep "API_CALL" /var/log/electrofeed/app.log | wc -l
```

### Rotação de Chaves
```python
# Gerar nova chave JWT
import secrets
new_jwt_key = secrets.token_urlsafe(64)
print(f"Nova chave JWT: {new_jwt_key}")

# Atualizar no .env e reiniciar aplicação
```

## 🚨 Procedimentos de Emergência

### Sistema Fora do Ar
1. Verificar logs de erro: `tail -f /var/log/electrofeed/app.log`
2. Verificar status do banco: `sudo systemctl status postgresql`
3. Verificar espaço em disco: `df -h`
4. Reiniciar aplicação: `sudo systemctl restart electrofeed`

### Banco de Dados Corrompido
1. Parar aplicação
2. Fazer backup do estado atual
3. Executar verificação: `pg_dump --schema-only`
4. Restaurar do backup mais recente
5. Reprocessar dados perdidos

### Ataque de Segurança
1. Bloquear IPs suspeitos no firewall
2. Alterar todas as chaves de API
3. Forçar logout de todos os usuários
4. Analisar logs de acesso
5. Notificar usuários se necessário

## 📞 Contatos de Emergência

- **Desenvolvedor Principal**: dev@electrofeed.com
- **Suporte Técnico**: suporte@electrofeed.com
- **Hosting/Infraestrutura**: infra@electrofeed.com

## 📋 Checklist de Manutenção

### Diário
- [ ] Verificar logs de erro
- [ ] Monitorar métricas de uso
- [ ] Verificar backup automático
- [ ] Revisar fornecedores pendentes

### Semanal
- [ ] Analisar performance do banco
- [ ] Verificar espaço em disco
- [ ] Revisar produtos duplicados
- [ ] Atualizar estatísticas

### Mensal
- [ ] Backup completo do sistema
- [ ] Auditoria de segurança
- [ ] Relatório de receita
- [ ] Limpeza de dados antigos
- [ ] Atualização de dependências

---

**Este manual deve ser atualizado conforme novas funcionalidades são adicionadas ao sistema.**

