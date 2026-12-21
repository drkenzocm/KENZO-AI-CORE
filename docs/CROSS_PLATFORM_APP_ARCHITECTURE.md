# KENZO OS — Arquitetura do aplicativo multiplataforma

## 1. Objetivo do produto

Construir um único produto chamado provisoriamente **KENZO OS**, com o KENZO AI CORE como núcleo de inteligência e a automação CLÍNICA MARKETING MESTRE UNIVERSAL como primeiro sistema operacional gerenciado.

O produto deverá ser utilizável em:
- navegador no computador;
- navegador e instalação como PWA em Android;
- instalação como aplicativo desktop;
- instalação móvel nativa em etapa posterior, mantendo a mesma base de interface.

O aplicativo não será apenas uma janela de conversa. Ele será o painel de controle, auditoria, memória, agentes e evolução da automação.

## 2. Arquitetura recomendada

### Camada de interface
- React + TypeScript + Vite.
- Design responsivo, acessível por mouse, teclado e toque.
- PWA primeiro: manifesto, service worker, instalação e atualização controlada.
- Interface única para desktop e smartphone.
- Tauri como empacotador desktop depois que a interface web estiver estável.
- Capacitor como opção para empacotamento Android/iOS quando forem necessários recursos nativos. Não manter duas interfaces independentes.

### Camada de aplicação
- API Python + FastAPI, já iniciada no repositório.
- Orquestrador central para coordenar agentes.
- Adaptadores para provedores de modelos, sem acoplar o produto a um único fornecedor.
- Adaptadores de integração para MUSE e outros sistemas, habilitados somente após comprovação técnica de API, webhook, MCP ou fluxo de exportação/importação.

### Dados e memória
- SQLite no desenvolvimento local e testes.
- Banco de dados de produção com migrações e backups; PostgreSQL é a opção prevista para uso multiusuário.
- Castelo de Memória com proveniência, versões, relações, classificação e escopo de acesso.
- Registro de auditoria append-only para ações, aprovações, falhas e alterações.
- RAG/busca semântica como etapa posterior, com referências à fonte original.

## 3. Módulos visíveis no aplicativo

1. **Painel** — saúde do Core, estado das integrações, auditorias recentes e tarefas pendentes.
2. **Assistente IA** — conversa com contexto do sistema, histórico e referências; respostas identificam CONFIRMADO, INFERIDO e NÃO RECUPERADO.
3. **Automação** — mapa mestre de componentes, dependências, gatilhos, regras, entradas e saídas.
4. **Auditoria** — verificações, riscos, gargalos, evidências, critérios de aceitação e regressão.
5. **Central de melhorias** — propostas priorizadas, impacto, risco, plano de teste e estado de aprovação.
6. **Multiagentes** — agentes, responsabilidades, permissões, tarefas e trilha de execução.
7. **Castelo de Memória** — alas, busca, relações, versões, origem e estado de verificação.
8. **Integrações** — conectores, permissões, estado de conexão e logs sanitizados; segredos nunca aparecem na interface.
9. **Configurações** — usuários, sessões, segurança, provedores, notificações e preferências.

## 4. Fluxo operacional protegido

1. O usuário solicita uma análise ou melhoria no aplicativo.
2. O orquestrador identifica o sistema e componente-alvo, ambiente e evidências disponíveis.
3. Agentes especializados analisam dentro das permissões atribuídas.
4. O Core apresenta diagnóstico e proposta, com impacto, riscos, dependências e critérios de aceitação.
5. A proposta é simulada em modo dry-run/sandbox sempre que possível.
6. Alterações relevantes exigem aprovação humana explícita.
7. Antes da execução: backup, baseline e plano de rollback.
8. Depois da execução: testes, regressão, comparação com baseline e registro de auditoria.

**Regra inviolável:** PRESERVAR → APRIMORAR → VALIDAR. Nenhuma alteração pode remover ou enfraquecer capacidades existentes sem autorização explícita.

## 5. Contratos mínimos de tarefa dos agentes

Toda tarefa deve carregar:
- `task_id`;
- `target_system`;
- `target_component`;
- `source_evidence`;
- `environment`;
- `requested_operation`;
- `permission_scope`;
- `acceptance_criteria`;
- `approval_required`.

Estados de evidência: `confirmed`, `inferred`, `not_recovered`.
Estados de execução: `proposed`, `awaiting_approval`, `approved`, `running`, `validated`, `failed`, `rolled_back`.

Agentes não podem elevar uma evidência inferida a confirmada sem fonte verificável.

## 6. API prevista para a interface

Os endpoints existentes devem ser preservados. A interface poderá consumir, conforme disponibilidade:
- `GET /health` — disponibilidade da API;
- `GET /api/v1/automation/components` — mapa mestre;
- `POST /api/v1/audit` — executar auditoria;
- `POST /api/v1/assistant/consult` — consulta ao modelo, quando configurado;
- `GET/POST /api/v1/memories` — Castelo de Memória;
- endpoints futuros para propostas, aprovações, tarefas e estado dos agentes.

Não criar botões que aparentem executar operações ainda inexistentes. A interface deve mostrar claramente quando uma função está indisponível, em desenvolvimento ou sem integração configurada.

## 7. Segurança e governança

- Autenticação obrigatória fora do modo local de desenvolvimento.
- Autorização por função e escopo de recurso.
- Segredos somente em variáveis de ambiente ou cofre apropriado.
- HTTPS em produção.
- Proteção contra CSRF quando aplicável, CORS restrito e limites de requisição.
- Logs sem tokens, chaves ou dados pessoais desnecessários.
- Aprovação humana para alterações relevantes e para qualquer escrita em sistemas externos.
- Backups, versionamento, trilha de auditoria e rollback.
- Separação entre dados de teste e dados reais da clínica.
- Dados clínicos/pessoais não devem ser enviados a provedores de IA sem base legal, minimização, controles e configuração apropriada.

## 8. Estratégia de entrega

### Fase 1 — Fundação do produto
- concluir e validar o adaptador LLM;
- consolidar contratos de tarefa e orquestração;
- criar a interface web responsiva e PWA;
- ligar a interface somente aos endpoints existentes;
- entregar dashboard, mapa da automação, auditoria e Castelo de Memória em modo de leitura onde ainda não houver escrita segura.

### Fase 2 — Inteligência operacional
- ligar o LLM ao orquestrador;
- implementar agentes especializados reais, com permissões e testes;
- adicionar fila de tarefas, propostas e aprovações;
- implementar busca do Castelo de Memória.

### Fase 3 — Integração da automação
- obter evidência técnica da plataforma MUSE;
- implementar conector apropriado;
- importar e validar o inventário real;
- executar auditorias em modo somente leitura antes de habilitar qualquer escrita.

### Fase 4 — Aplicativos instaláveis
- estabilizar PWA e autenticação;
- empacotar desktop com Tauri;
- empacotar Android/iOS com Capacitor se necessário;
- validar notificações, armazenamento seguro, atualizações e sincronização.

### Fase 5 — Operação e escala
- PostgreSQL, backups automatizados, observabilidade, gestão de usuários e permissões;
- testes de carga, segurança e recuperação;
- publicação controlada e monitoramento.

## 9. Critérios de conclusão do aplicativo

- Uma única conta e identidade de produto em todos os dispositivos.
- Layout utilizável em telas pequenas e grandes.
- Conversas e dados sincronizados pelo backend, sem depender do armazenamento local do navegador.
- Sessões protegidas e segredos fora do cliente.
- Toda proposta e ação rastreável.
- Nenhuma ação externa executada sem autorização definida.
- Testes automatizados para os fluxos críticos.
- PWA instalável e, posteriormente, pacotes desktop/mobile testados em dispositivos reais.

## 10. Estado atual e limites conhecidos

Este documento é a arquitetura-alvo, não uma declaração de que o aplicativo já existe.

Já existe no backend uma base FastAPI, inventário versionado, auditoria determinística, memória SQLite e endpoints MCP somente leitura. O adaptador LLM está em revisão via PR. A interface React/PWA, os empacotadores desktop/mobile, o orquestrador multiagente operacional, o RAG e a conexão real com MUSE ainda precisam ser desenvolvidos e validados.

Informações sobre a estrutura da CLÍNICA MARKETING MESTRE UNIVERSAL fornecidas em conversas são pistas de projeto e permanecem INFERIDAS até conferência na plataforma MUSE ou em exportações confiáveis.
