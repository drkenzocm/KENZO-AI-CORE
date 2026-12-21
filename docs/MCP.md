# KENZO AI CORE — camada MCP (leitura/auditoria)

O MCP roda **integrado ao próprio serviço**: `POST /mcp` na mesma aplicação
FastAPI, chamando as funções locais de inventário, mapa da automação, memória e auditoria.
Um único deploy HTTPS expõe REST + MCP. O modo standalone
(`python -m kenzo_ai_core.mcp_server`, proxy para `KENZO_CORE_UPSTREAM`)
continua disponível para desenvolvimento.

**Nenhuma ferramenta de escrita é exposta.** A automação Central não é
alterada por esta camada.

## Ferramentas MCP (somente leitura/auditoria)

- `kenzo_health` — saúde e versão do serviço.
- `kenzo_list_inventory` — inventário persistido.
- `kenzo_list_automation_map` — componentes atuais da automação, com status e fonte de evidência.
- `kenzo_list_memories` — memórias, filtro opcional `memory_id`.
- `kenzo_run_audit` — auditoria determinística sobre o inventário cadastrado;
  não altera a automação. Inventário vazio retorna alerta explícito.

## Autenticação

- `POST /mcp` exige `Authorization: Bearer <token>`, com o token vindo de
  `KENZO_MCP_BEARER_TOKEN` (ou `KENZO_API_BEARER_TOKEN`, se o primeiro não
  estiver definido). Comparação em tempo constante.
- Sem token configurado, o endpoint responde `503` (fechado), nunca aberto.
- Desenvolvimento local sem token: `KENZO_MCP_ALLOW_ANONYMOUS_LOCAL=true`
  aceita apenas conexões de localhost e é ignorado em produção.
- `/api/v1/*` segue a mesma regra com `KENZO_API_BEARER_TOKEN`; em
  `KENZO_ENVIRONMENT=production` sem token, a API responde `503`.
  `GET /health` permanece público para sondas de deploy.
- Tokens são gerados fora do chat e guardados no cofre de segredos do
  provedor de deploy. Nunca no Git, nunca em chat.

## Rodar localmente

```bash
pip install -e ".[dev]"
KENZO_MCP_BEARER_TOKEN=<token-gerado-fora-do-chat> \
  uvicorn kenzo_ai_core.main:app --port 8000
# MCP Streamable HTTP: POST http://127.0.0.1:8000/mcp
# Health: GET http://127.0.0.1:8000/health
```

## Testes

```bash
pytest -q        # inclui tests/test_mcp.py (auth, ferramentas, produção)
ruff check .
```

## Conector personalizado no Muse (após deploy aprovado)

1. Publicar o serviço atrás de HTTPS (ver [DEPLOY.md](DEPLOY.md)).
2. Criar o conector **KENZO AI CORE** apontando para `https://<dominio>/mcp`,
   autenticação Bearer pelo mecanismo seguro de credenciais — a chave é
   digitada na página segura, não no chat.
3. Testar só leitura: initialize → tools/list → kenzo_health → kenzo_run_audit.
4. Evolução recomendada: OAuth 2.0 quando houver mais de um cliente; manter
   a allowlist de leitura até aprovação expressa para qualquer escrita.
