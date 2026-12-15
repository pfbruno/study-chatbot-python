# PostgreSQL — desenvolvimento e migrações

## Ambientes
- GitHub: `refactor/minhaprovacao-2.0`.
- Neon: `development`, PostgreSQL 18, banco `neondb`, AWS Oregon.
- Produção Neon permanece vazia e não deve ser modificada sem autorização.

## Configuração
Configure DATABASE_URL com a conexão pooled do Neon; DATABASE_URL_UNPOOLED com a conexão direta. Nunca compartilhe os valores, nunca configure segredos no frontend. O Python lê variáveis do processo; o arquivo .env.example é apenas referência, não é carregado automaticamente.

## Migrações
```bash
python -m app.migrate
```
Execute somente em ambiente isolado e com URL verificada. O migrador usa uma transação, advisory lock e SHA-256 dos arquivos SQL. Não altere uma migração já aplicada. Crie outra migração numerada. Não inclua BEGIN/COMMIT ou DDL incompatível com transação nos arquivos.

0001_legacy_startup_baseline.sql foi aplicado manualmente via transação no Neon development (49 instruções, 20 tabelas). O registro em schema_migrations será criado pelo migrador ao executá-lo nesse ambiente; a baseline idempotente pode ser reaplicada em development. Não adote baseline em bancos existentes sem comparar o schema real.

A inicialização legada ainda executa DDL. Não foi removida nesta etapa: primeiro precisamos validar o migrador com psycopg real e revisar os módulos que criam tabelas sob demanda. O pooling é fornecido pelo Neon quando DATABASE_URL contém o endpoint pooled; não foi introduzido pool em memória, pois os repositórios existentes fecham conexões explicitamente.

## Testes
```bash
python -m unittest discover -s tests -p "test_db_foundation.py" -v
```
12 testes unitários passaram localmente, com conexões simuladas. O migrador completo contra PostgreSQL e os fluxos da API continuam pendentes.

## Integração contínua e readiness
O workflow Backend integration usa PostgreSQL 18 descartável, sem credenciais de produção. Executa o migrador duas vezes e testa a aplicação completa. Os testes de integração exigem RUN_DB_INTEGRATION=1 e banco local minhaprovacao_test, não utilizam e-mails reais. GET /health verifica o processo; GET /ready verifica conexão SQL e retorna 503 se indisponível. A estrutura de produção permanece inalterada.
