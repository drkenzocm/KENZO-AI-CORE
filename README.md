# KENZO AI CORE

Núcleo de inteligência artificial dedicado à CLÍNICA MARKETING MESTRE UNIVERSAL, atualmente estruturada no MUSE e planejada para evoluir junto ao KENZO OS. A automação é o sistema principal; o KENZO AI CORE é a camada que a compreende, audita, coordena e aprimora.

O projeto está sendo desenvolvido incrementalmente, com preservação funcional como requisito central. A primeira etapa operacional inclui API, inventário persistente e uma auditoria determinística inicial com dois agentes: Guardião de Funcionalidades e Auditor.

## Estado atual

- API FastAPI com endpoints de saúde.
- Cadastro e consulta de capacidades em SQLite.
- Mapa Mestre da Automação com componentes versionados e estados de evidência CONFIRMADO, INFERIDO e NÃO RECUPERADO; ainda depende de dados reais/exportações do MUSE.
- Proteção contra sobrescrita silenciosa de um identificador de inventário.
- Orquestrador inicial que coordena Guardião e Auditor.
- Registro executável de 12 perfis multiagentes e planejador determinístico em modo plan-only; ainda não são 12 agentes de IA em execução.
- Auditoria de lacunas de documentação e verificação da linha de base.
- Castelo de Memória em primeira implementação: armazenamento SQLite versionado; o assistente recupera a última versão elegível, excluindo memórias sensíveis e fora do escopo. Busca semântica/RAG ainda não implementados.
- PWA responsiva para computador e smartphone, com painel e conversa do Assistente IA conectada ao endpoint autenticado; empacotamento desktop/mobile nativo e deploy ainda pendentes.
- Adaptador LLM compatível com OpenAI Chat Completions, desativado por padrão; não há provedor configurado nem custo/chamada real até o proprietário ativar.
- Camada MCP Streamable HTTP integrada (`POST /mcp`), somente leitura/auditoria, com autenticação Bearer; deploy ainda não realizado (preparação em [docs/DEPLOY.md](docs/DEPLOY.md)).
- Integração operacional com MUSE ainda não implementada; o Core não tem acesso comprovado ao ambiente ativo da automação. O adaptador LLM existe, mas permanece desativado até configuração segura.

**Importante:** a auditoria atual analisa somente os itens cadastrados. Um inventário vazio não significa que a automação foi auditada; o sistema retorna um alerta explícito. Não há alterações automáticas na automação.

## Requisitos

- Python 3.11 ou superior
- Git

## Executar localmente

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn kenzo_ai_core.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. Documentação interativa: `/docs`.

## Endpoints iniciais

- `GET /health` — saúde do serviço.
- `POST /api/v1/inventory` — registra uma capacidade; IDs duplicados retornam conflito, sem sobrescrever o registro.
- `GET /api/v1/inventory` — lista o inventário persistido.
- `POST /api/v1/audit` — executa a auditoria dos itens cadastrados, sem modificar a automação.
- `POST /api/v1/assistant/consult` — consulta o modelo configurado com contexto elegível do inventário, Mapa Mestre e Castelo de Memória; somente leitura.
- `GET /api/v1/agents` — lista os 12 perfis especializados e suas permissões.
- `POST /api/v1/agents/plan` — monta um plano multiagente determinístico, sem executar os agentes.
- `POST /api/v1/automation/components` — registra uma versão de componente com fonte e estado da evidência.
- `GET /api/v1/automation/components` — lista componentes atuais; `?component_id=...` recupera o histórico.
- `POST /api/v1/memories` — grava uma memória com proveniência; repetir o mesmo ID cria nova versão sem apagar o histórico.
- `GET /api/v1/memories` — lista o histórico; aceita `?memory_id=...` para filtrar.
- `POST /mcp` — MCP Streamable HTTP somente leitura/auditoria (`kenzo_health`, `kenzo_list_inventory`, `kenzo_list_automation_map`, `kenzo_list_memories`, `kenzo_run_audit`). Ver [docs/MCP.md](docs/MCP.md).

`/api/v1/*` e `/mcp` exigem Bearer token quando configurado (`KENZO_API_BEARER_TOKEN` / `KENZO_MCP_BEARER_TOKEN`); em produção sem token, respondem `503`. `GET /health` é público.

O banco local é criado em `data/kenzo_ai_core.db` na primeira gravação. Esse arquivo de dados não deve ser enviado ao Git.

## Testes

```bash
pytest
```

A CI (`.github/workflows/tests.yml`) roda `pytest -q` e `ruff check .` em pushes na `main` e em pull requests.

## Estrutura

```text
src/kenzo_ai_core/       aplicação e contratos
tests/                   testes automatizados
docs/                    arquitetura, memória e multiagentes
```

## Princípios

1. **Preservar → Aprimorar → Validar.**
2. Inventariar antes de modificar.
3. Não remover ou enfraquecer capacidades sem autorização explícita.
4. Exigir testes de regressão, evidências e rollback para mudanças relevantes.
5. Segredos ficam em variáveis de ambiente ou cofres apropriados, nunca no Git.
6. Ferramentas externas operam com permissões explícitas e mínimas.

Consulte [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/MEMORY_PALACE.md](docs/MEMORY_PALACE.md), [docs/MULTI_AGENT_ARCHITECTURE.md](docs/MULTI_AGENT_ARCHITECTURE.md), [docs/MCP.md](docs/MCP.md) e [docs/DEPLOY.md](docs/DEPLOY.md) e [docs/AUTOMATION_MAP.md](docs/AUTOMATION_MAP.md), [docs/CROSS_PLATFORM_APP_ARCHITECTURE.md](docs/CROSS_PLATFORM_APP_ARCHITECTURE.md) e [docs/LLM.md](docs/LLM.md).
