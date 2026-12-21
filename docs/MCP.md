# KENZO AI CORE — camada MCP (overlay local, leitura/auditoria)

Desenvolvido localmente a partir da inspeção de leitura do repositório
`drkenzocm/KENZO-AI-CORE`. **Nada foi publicado, nenhum deploy foi feito,
nenhuma credencial foi pedida em chat e a automação Central não foi alterada.**
O código do repositório não foi executado nesta etapa; esta camada é um
overlay independente que conversa com a API REST existente por HTTP.

## Ferramentas MCP expostas (somente leitura/auditoria)
- `kenzo_health` → `GET /health`
- `kenzo_list_inventory` → `GET /api/v1/inventory`
- `kenzo_list_memories` → `GET /api/v1/memories` (filtro opcional)
- `kenzo_run_audit` → `POST /api/v1/audit` (auditoria sem alterações)

Nenhuma ferramenta de escrita (inventory/memories POST) é exposta.

## Rodar localmente
```bash
# 1) API existente (no ambiente do repositório, por quem o mantém)
#    uvicorn kenzo_ai_core.main:app --port 8000
# 2) Camada MCP
KENZO_CORE_UPSTREAM=http://127.0.0.1:8000 \
KENZO_MCP_BEARER_TOKEN='<token gerado fora do chat>' \
PORT=8010 python3 src/kenzo_ai_core/mcp_server.py
# Endpoint MCP Streamable HTTP: POST http://127.0.0.1:8010/mcp
# Health: GET http://127.0.0.1:8010/health
```
Desenvolvimento local sem token: `KENZO_MCP_ALLOW_ANONYMOUS_LOCAL=1`
(só aceita conexões de localhost; nunca usar em deploy).

## Testes
```bash
python3 tests/test_mcp.py
# OK 4 checks: initialize, tools/list, tools/call health, auth 401
```

## Deploy + autenticação segura (quando o Dr. Kenzo aprovar)
1. Publicar API + camada MCP atrás de HTTPS (domínio próprio, certificado válido).
2. Gerar token forte fora do chat e guardar no cofre de credenciais do
   provedor de deploy como `KENZO_MCP_BEARER_TOKEN`; nunca no Git/chat.
3. No Muse, criar o conector personalizado **KENZO AI CORE** apontando para
   `https://<dominio>/mcp`, autenticação Bearer pelo mecanismo seguro de
   credenciais (a chave é digitada na página segura, não no chat).
4. Testar só leitura: initialize → tools/list → kenzo_health → kenzo_run_audit.
5. Evolução recomendada: trocar Bearer estático por OAuth 2.0 quando houver
   mais de um cliente; manter allowlist de leitura até aprovação expressa
   para qualquer escrita.

## Integração ao repositório (para o ChatGPT/mantenedor aplicar)
Copiar `src/kenzo_mcp_server.py` para o repo (ex.: `src/kenzo_ai_core/mcp_server.py`),
adicionar `tests/test_mcp.py` adaptando o import, e documentar no README.
Sem dependências novas (somente biblioteca padrão do Python).
