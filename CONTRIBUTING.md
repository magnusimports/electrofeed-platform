# Contribuindo para o ElectroFeed

Obrigado por considerar contribuir para o ElectroFeed! Este documento fornece diretrizes para contribuições.

## 🚀 Como Contribuir

### 1. Fork do Repositório
```bash
# Fork via GitHub UI, depois clone
git clone https://github.com/SEU_USUARIO/electrofeed-platform.git
cd electrofeed-platform
```

### 2. Configurar Ambiente de Desenvolvimento
```bash
# Backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Frontend
cd frontend
pnpm install
```

### 3. Criar Branch para Feature
```bash
git checkout -b feature/nova-funcionalidade
# ou
git checkout -b fix/correcao-bug
```

### 4. Fazer Alterações
- Siga os padrões de código existentes
- Adicione testes quando apropriado
- Atualize documentação se necessário

### 5. Testar Alterações
```bash
# Backend
python test_api.py

# Frontend
cd frontend
pnpm run build
```

### 6. Commit e Push
```bash
git add .
git commit -m "feat: adiciona nova funcionalidade X"
git push origin feature/nova-funcionalidade
```

### 7. Criar Pull Request
- Descreva claramente as alterações
- Referencie issues relacionadas
- Aguarde review

## 📋 Padrões de Código

### Python (Backend)
- Use PEP 8
- Docstrings para funções públicas
- Type hints quando possível
- Testes unitários para novas funcionalidades

### JavaScript/React (Frontend)
- Use ESLint e Prettier
- Componentes funcionais com hooks
- Props tipadas (PropTypes ou TypeScript)
- Nomes descritivos para componentes

### Commits
Use Conventional Commits:
- `feat:` nova funcionalidade
- `fix:` correção de bug
- `docs:` documentação
- `style:` formatação
- `refactor:` refatoração
- `test:` testes
- `chore:` manutenção

## 🐛 Reportando Bugs

### Antes de Reportar
- Verifique se já existe issue similar
- Teste na versão mais recente
- Colete informações do ambiente

### Template de Bug Report
```markdown
**Descrição do Bug**
Descrição clara e concisa do problema.

**Passos para Reproduzir**
1. Vá para '...'
2. Clique em '...'
3. Veja o erro

**Comportamento Esperado**
O que deveria acontecer.

**Screenshots**
Se aplicável, adicione screenshots.

**Ambiente**
- OS: [e.g. Ubuntu 22.04]
- Browser: [e.g. Chrome 91]
- Versão: [e.g. 1.0.0]
```

## 💡 Sugerindo Funcionalidades

### Template de Feature Request
```markdown
**Problema Relacionado**
Descreva o problema que esta funcionalidade resolveria.

**Solução Proposta**
Descrição clara da funcionalidade desejada.

**Alternativas Consideradas**
Outras soluções que você considerou.

**Contexto Adicional**
Qualquer informação adicional relevante.
```

## 🔍 Processo de Review

### Critérios de Aprovação
- [ ] Código segue padrões estabelecidos
- [ ] Testes passam
- [ ] Documentação atualizada
- [ ] Sem conflitos de merge
- [ ] Funcionalidade testada manualmente

### Tempo de Response
- Issues: 48 horas
- Pull Requests: 72 horas
- Bugs críticos: 24 horas

## 📚 Recursos Úteis

### Documentação
- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://reactjs.org/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Stripe API Documentation](https://stripe.com/docs/api)

### Ferramentas
- [Postman Collection](./docs/postman_collection.json)
- [Database Schema](./docs/database_schema.md)
- [API Documentation](./docs/api_documentation.md)

## 🏷️ Labels do GitHub

- `bug` - Algo não está funcionando
- `enhancement` - Nova funcionalidade ou melhoria
- `documentation` - Melhorias na documentação
- `good first issue` - Bom para iniciantes
- `help wanted` - Ajuda extra é bem-vinda
- `question` - Mais informações são necessárias
- `wontfix` - Não será trabalhado

## 📞 Contato

- **Discussões**: Use GitHub Discussions
- **Chat**: Discord/Slack (se disponível)
- **Email**: dev@electrofeed.com

## 📄 Licença

Ao contribuir, você concorda que suas contribuições serão licenciadas sob a mesma licença MIT do projeto.

---

**Obrigado por contribuir para o ElectroFeed!** 🎉

