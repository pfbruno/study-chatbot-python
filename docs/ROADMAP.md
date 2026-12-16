# MinhaProvação 2.0 — Roadmap

Status: Fase 1 em andamento — 2026-12-15.
Base preservada: main, commit 645f3f186a953201cc3e0b70201983206e0691b4.
Branch de trabalho: refactor/minhaprovacao-2.0.

## Diretrizes
- Produto educacional inicialmente gratuito, sem landing comercial, créditos, paywalls, checkout ou IA obrigatória.
- Visitantes estudam sem conta; contas opcionais persistem histórico e desempenho.
- Monetização futura modular, somente com autorização; preservar registros e obrigações existentes.
- Monólito modular Next.js/TypeScript + FastAPI + PostgreSQL, sem reestruturação cosmética. Manter studypro-ui/ e app/ como raízes oficiais.
- Catálogo genérico de provas, questões e gabaritos validados, importação idempotente, conteúdo com direitos de uso verificados.
- Banco normalizado, armazenamento de arquivos separado, pool de conexões, índices, paginação, cache público, backend preparado para múltiplas instâncias.
- Metas de 1 mil, 10 mil e 100 mil cadastros; capacidade simultânea deve ser medida, não presumida.
- Infraestrutura de menor custo possível, respeitando termos comerciais; nenhuma contratação, publicação ou alteração destrutiva sem autorização.
- Painel administrativo protegido, métricas cadastrais/educacionais, analytics de tráfego, monitoramento de recursos, privacidade e LGPD.

## Auditoria inicial (inspeção estática, não validação em produção)
- [x] Confirmar branch principal e criar branch isolada.
- [x] Inventariar árvore Git (636 arquivos no commit base).
- [x] Identificar raízes oficiais segundo README.md e docs/REPOSITORY_ARCHITECTURE.md; configuração real do deploy ainda não verificada.
- [x] Confirmar start.sh: uvicorn app.api:app; render.yaml usa /health.
- [x] Identificar bloqueios iniciais:
  - P0: app/exams/routers.py expõe POST /v2/admin/import/enem/{year} sem autenticação explícita no handler; verificar controles externos e proteger antes de publicar.
  - P0: app/api.py PATCH /billing/plan permite ao usuário autenticado definir o próprio plano e status; investigar e bloquear alteração de benefício por cliente.
  - P0: app/api.py GET /history expõe interações recentes sem autorização no handler; verificar conteúdo e bloquear acesso indevido.
  - P0: app/database.py exige DATABASE_URL na importação; startup cria tabelas e falha se conexão indisponível. Estado real do banco e possibilidade de recuperação ainda desconhecidos.
  - P1: créditos/planos nos fluxos educacionais; app/api.py importa Stripe, chat e Mercado Pago diretamente.
  - P1: studypro-ui/app/dashboard/layout.tsx exige token e redireciona visitante; valida sessão a cada 60 segundos e em foco/navegação.
  - P1: next.config.mjs ignora erros de TypeScript.
  - P1: DDL no startup; ausência de migrações versionadas identificadas na árvore.
  - P2: app/api.py contém 1835 linhas, rotas legadas e v2; dividir incrementalmente preservando contratos.
  - P2: README ainda descreve SQLite; código usa psycopg.
  - P2: GA já incluído no layout raiz; verificar consentimento, configuração e coleta. Middleware de timing existente pode ser reaproveitado.
  - P2: metadados e páginas promovem IA e planos; revisar sitemap, canonicals e redirecionamentos.
- [ ] Inventariar demais endpoints e autorização global, dependências e dados.
- [ ] Confirmar projeto e branch de produção no Vercel/Render, estado do banco, backups e variáveis (sem expor segredos).
- [x] Implementar bloqueio dos três endpoints legados e testar o roteador isolado.
- [ ] Validar a integração dos bloqueios na aplicação completa e revisar demais rotas.
- [ ] Executar baseline de testes/build em ambiente isolado. Nenhum teste executado nesta auditoria inicial.

## Fases e critérios de saída
1. Auditoria e recuperação: inventário e riscos, ambiente isolado, backup recuperável ou perda documentada, banco e API validados, testes básicos.
2. Fundação: configuração central, contratos estáveis, módulos coesos, migrações versionadas e CI; testes de regressão.
3. Simplificação: acesso público, sem IA/pagamentos/limites comerciais, navegação direta, metadados coerentes; testar visitante e conta.
4. Educação: catálogo dinâmico, importação validada, correção determinística, simulados, histórico e desempenho; validar integridade e direitos de conteúdo.
5. Administração: autorização backend, indicadores de cadastro/atividade, GA/Search Console quando adequado, métricas e alertas; testar acesso negado para não administradores.
6. Escalabilidade: índices, pooling, paginação, cache e arquivos externos; medir latência p95/p99, erros, RPS e saturação em homologação. Alertas configuráveis em 60/75/90% de capacidade.
7. Segurança e homologação: LGPD, proteção de sessões, revisão de permissões, testes unitários/integração/E2E, acessibilidade e restauração.
8. Publicação: aprovação explícita, rollback, acompanhamento de crescimento e custos.
9. Monetização futura: somente após decisão do responsável; módulos independentes, termos dos provedores, direitos de conteúdo e privacidade revisados.

## Regras de trabalho
Commits pequenos na branch de refatoração, sem merge em main ou deploy de produção sem autorização. Não excluir dados nem cancelar pagamentos externos. Não expor segredos. Registrar resultados efetivos de testes, bloqueios e decisões. Não executar testes de carga em produção sem aprovação. Não contratar serviços pagos.

## Fase 1.2 — Bloqueio de endpoints legados
- PATCH /billing/plan, GET /history e POST /v2/admin/import/enem/{year} passam a retornar HTTP 410 pelo roteador app/legacy_routes.py.
- Handlers originais removidos da API ativa; importação ENEM permanece disponível via app.exams.jobs.import_enem. Webhooks e registros comerciais preservados.
- Testes isolados executados localmente: python -m unittest discover -s tests -v, 4 aprovados. Necessário instalar httpx no ambiente de testes. Não foram executados testes da aplicação completa, pois faltam dependências e acesso ao banco.
- Nenhuma alteração em produção. Verificar eventuais clientes das rotas legadas antes de publicar.

## Próxima ação
Verificar recuperação do PostgreSQL, confirmar ambiente de hospedagem e executar baseline integrado antes de migrações. Não pressupor que o banco antigo está perdido.

## Fase 1.3/1.4 — Banco e persistência
- Neon minhaprovacao: PostgreSQL 18, Oregon, neondb. Branch development criada; production preservada.
- Baseline SQL 0001 versionada e aplicada na branch development: 49 instruções, 20 tabelas verificadas. Nenhum dado antigo recuperado.
- Configuração de banco centralizada; uso recomendado de endpoint pooled para tráfego e direto para migrações.
- Migrador transacional versionado com checksum e lock criado; 12 testes unitários locais com mocks aprovados.
- Pendente: executar migrador Python com psycopg e URL direta em ambiente de desenvolvimento; validar integração e só então substituir DDL de startup. Não se alterou start.sh nem produção.
- Pendente: conectar backend isolado ao Neon e confirmar possibilidade de recuperação de dados antigos.

## Fase 1.5 — Validação integrada do backend
- Adicionado GET /ready (consulta SQL de disponibilidade, HTTP 503 em falha, sem detalhes de credenciais). /health permanece liveness.
- Criados testes de integração com PostgreSQL descartável: migrações, cadastro, verificação simulada de e-mail, login, perfil, logout e bloqueios legados.
- Configurado workflow Backend integration para executar testes em PostgreSQL 18 isolado, sem segredos reais nem deploy.
- Ambiente local sem acesso de rede ao GitHub/PostgreSQL e sem psycopg/stripe. 16 testes unitários anteriores reexecutados com sucesso; integração depende da execução do workflow, resultado ainda não confirmado.
- Render de produção permanece em main; preparar serviço de homologação com URLs Neon development após validação da CI.

## Fase 1.6 — CI validada
- GitHub Actions: execução 49678111879, commit 525eda8f7672b0997daf0c973a0b92225c686155, conclusão success.
- Etapas confirmadas: PostgreSQL 18 descartável, dependências, compilação, migração inicial, segunda execução idempotente e testes do backend (incluindo fluxo de autenticação com e-mails simulados).
- A CI não testa a conexão real Render–Neon nem entrega real de e-mails; ambos permanecem pendentes.
- Homologação: criar serviço separado no Render, branch de código refactor/minhaprovacao-2.0 e banco Neon development. Não alterar produção. Ver docs/STAGING.md.

## Fase 1.7 — Homologação HTTP validada
- Render staging publicado pelo responsável, commit d504fc8, status Live confirmado por screenshot.
- Neon development: 21 tabelas, registro de 0001 confirmado em schema_migrations.
- Smoke test HTTP em https://minhaprovacao-staging.onrender.com: /health retornou ok; /ready retornou ready; /exams retornou catálogo ENEM 2000–2025 e UFRGS/UFSC sem edições; /auth/me sem autenticação retornou 401; /history retornou 410; /openapi.json retornou documento OpenAPI 3.1.0.
- /docs apresentou timeout no cliente de leitura; interface Swagger e entrega real de e-mails permanecem não validadas. Catálogo ainda precisa de validação de conteúdo e gabaritos. Não foram criadas contas nem enviados e-mails durante o smoke test.
- Próxima etapa: desacoplar IA, pagamentos e limites comerciais, com testes de regressão e sem alterar produção.

## Fase 2.1 — Isolamento inicial dos módulos opcionais
- Removidos da API ativa checkout/webhook Stripe e registro do roteador Mercado Pago. Nenhuma assinatura real cancelada, registro financeiro excluído ou configuração externa alterada.
- Chat, geração de explicações por IA, gamificação e conteúdo gerado não são mais expostos pela API ativa. Código legado preservado no histórico e módulos não ativos; nenhuma exclusão de dados.
- Atividade e analytics educacional separados em app/study_activity_router.py, mantendo URLs e autenticação.
- Mantido temporariamente GET /billing/status para compatibilidade de clientes; limites, entitlements e dependências antigas serão revisados separadamente. Não publicar em produção até auditar obrigações comerciais existentes e adaptar frontend.
- Adicionados testes de regressão para rotas desativadas e preservação dos endpoints educacionais. Resultado da CI ainda não confirmado; homologação não atualizada manualmente.

## Fase 2.2 — Acesso educacional gratuito
- CI da fase 2.1 confirmada: run 49685309791, success.
- Política de acesso centralizada em app/educational_access.py, sem dependência de cobrança. Status legado preservado com limite nulo e sem créditos cobrados. Rotas de provas/simulados deixam de consultar e atualizar tabelas de créditos; tabelas históricas preservadas.
- Recursos educacionais avançados disponíveis sem distinção comercial. Estatísticas pessoais e criação persistente de simulados continuam exigindo conta. Analytics agregado de simulados agora exige autenticação; rota estática de analytics de provas ordenada antes da dinâmica.
- Recomendações determinísticas deixam de truncar resultados por plano. Testes de regressão adicionados; CI desta fase pendente. Frontend ainda possui regras comerciais; limites técnicos/antibuso e persistência completa das tentativas exigem revisão posterior. Nenhum deploy manual ou alteração na produção.

## Fase 2.3 — Shell público de estudo
- CI da fase 2.2 confirmada: execução 49686865438, success.
- Rota raiz redireciona a /dashboard; home de estudo, sidebar compartilhada e topbar simplificados. Sessão opcional, sem polling a cada minuto, com verificação real do usuário para páginas privadas de perfil/desempenho; logout disponível. Não se limpa sessão em falhas transitórias. Rotas comerciais/IA/gamificação legadas redirecionam temporariamente.
- Perfil e desempenho simplificados; analytics educacional sem chamada à gamificação. Metadados raiz e sitemap/robots atualizados; GA desativado temporariamente até configuração de consentimento e separação de ambientes.
- Criado workflow de build frontend, baseline TypeScript informativa (ainda não bloqueante); validar resultado. Não houve deploy do frontend. Próximo passo: retirar paywalls/créditos remanescentes em provas/simulados/treino/resultados e SEO, centralizar API URL e revisar segurança de sessão/armazenamento local. Homologação frontend deve apontar explicitamente para staging, sem segredos e sem produção.

## Fase 2.4 — Fluxos educacionais sem paywalls
- Backend CI 49688175191 aprovado. Frontend CI 49688175262 falhou no prerender da antiga página de chat e reportou erros TypeScript; correções incluídas nesta etapa, nova CI pendente.
- Removidos bloqueios comerciais, consultas de entitlement e redirecionamentos de upgrade de provas, simulados e treino; removidos widgets de IA das três telas de resultado, preservando gabarito e respostas.
- Páginas de funcionalidades aposentadas agora redirecionam no servidor, além dos redirects configurados. Corrigidos tipos de treino, atividade e módulos legados apontados pela CI. Avaliações de biblioteca não são mais inventadas a partir de premium.
- Retirado anteriormente aviso de conta opcional da home (a579c19), por decisão do responsável. Conteúdos e histórico local preservados. Ainda pendentes: validação de build e TypeScript, revisão de rotas SEO restantes, origem única da API, isolamento de dados locais, persistência/validação do gabarito e homologação visual. Sem deploy manual nem produção alterada.

## Fase 2.5 — Build e configuração explícita da API
- Execuções 49691354389 (frontend) e 49691354391 (backend) concluídas com sucesso; log do frontend ainda apontava quatro referências a MetaBadge ausente, pois a checagem de tipos era não bloqueante. Restaurado MetaBadge e removida a opção ignoreBuildErrors; TypeScript passa a bloquear CI. Nova validação pendente.
- Centralizadas 16 declarações de origem da API em lib/api-config.ts; ausência de NEXT_PUBLIC_API_URL agora impede inicialização/build, sem fallback silencioso para produção. next.config.mjs valida origem HTTP(S), permitindo HTTP apenas local. Adicionado exemplo de configuração local.
- Homologação Vercel ainda não criada/publicada. Configurar NEXT_PUBLIC_API_URL=https://minhaprovacao-staging.onrender.com no projeto separado; não alterar variáveis de produção. Revisão de dados locais, URLs de questões ainda apontadas ao GitHub main e persistência seguem pendentes.
