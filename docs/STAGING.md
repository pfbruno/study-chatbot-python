# Homologação — MinhaProvação 2.0

## Pré-requisito validado
GitHub Actions [execução 49678111879](https://github.com/pfbruno/study-chatbot-python/actions/runs/49678111879): success. PostgreSQL local descartável, migrações e testes integrados passaram. Ainda não valida Render–Neon.

## Render
Criar Web Service separado, não alterar study-chatbot-python (produção).
- Nome sugerido: minhaprovacao-staging
- Repositório: pfbruno/study-chatbot-python
- Branch: refactor/minhaprovacao-2.0
- Runtime: Python 3
- Região: Oregon
- Root Directory: deixar vazio (raiz do repositório)
- Build Command: pip install -r requirements.txt
- Start Command: python -m app.migrate && bash start.sh
- Health Check Path: /health (liveness; verificar /ready manualmente)
- Plano: Free apenas para homologação, se disponível dentro da franquia. Não contratar recursos pagos.
- Auto-Deploy: desativar, se disponível, para controlar cada teste.

## Segredos
No console Neon, selecionar branch development e banco neondb. Copiar a connection string pooled para DATABASE_URL no novo serviço Render, e a direct/non-pooled para DATABASE_URL_UNPOOLED. Manter SSL conforme a string fornecida. Não copiar segredos para o GitHub ou chat. Não reutilizar a branch production.
Não copiar chaves de pagamento, IA ou e-mail de produção para a homologação. Usar apenas dados sintéticos. O cadastro real depende de e-mail; entrega real será validada posteriormente em configuração de teste apropriada.

## Validação
Após deploy, verificar /health e /ready; esperar status ok e ready, respectivamente. Inspecionar logs sem expor segredos. Confirmar no Neon development a tabela schema_migrations e o registro de 0001. Não divulgar publicamente a URL de homologação; ela continua sendo um endpoint público, não um ambiente privado. Não testar com informações reais. Não executar testes de carga.

## Limitações
O start command acima roda o migrador antes do startup legado; a remoção do DDL legado permanece pendente. Render Free compartilha as horas de instância entre serviços da mesma workspace e possui limites de banda, build e suspensão. Consultar Billing antes do deploy e suspender homologação quando não utilizada, conforme disponibilidade. A documentação Render recomenda Free para testes, não para produção: https://render.com/docs/free.
