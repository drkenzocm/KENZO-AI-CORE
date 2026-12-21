# Deploy do KENZO AI CORE — preparação (sem gasto sem aprovação)

Estado: **preparação apenas**. Nenhum deploy foi feito e nenhum serviço pago
deve ser contratado sem aprovação expressa do Dr. Kenzo, com custo conferido
na data. Planos gratuitos mudam; verificar os termos atuais do provedor
antes de escolher.

## O que sobe

Um único serviço (Dockerfile na raiz): REST `/api/v1/*`, MCP `POST /mcp`
(somente leitura/auditoria) e `GET /health` público para sondas.
Banco SQLite em `KENZO_DB_PATH` — **precisa de disco persistente** montado
em `/data`; sem volume, inventário e memórias somem a cada redeploy.

## Variáveis de ambiente (cofre de segredos do provedor)

| Variável | Valor |
|---|---|
| `KENZO_ENVIRONMENT` | `production` |
| `KENZO_DB_PATH` | `/data/kenzo_ai_core.db` |
| `KENZO_API_BEARER_TOKEN` | token forte gerado fora do chat |
| `KENZO_MCP_BEARER_TOKEN` | token forte gerado fora do chat (pode ser outro) |
| `PORT` | injetada pelo provedor (a imagem usa `${PORT:-8000}`) |

Em produção sem token, API e MCP respondem `503` (fechados por padrão).
Gerar token, por exemplo, com `openssl rand -hex 32` na própria máquina e
colar direto no cofre do provedor — nunca em chat, nunca no Git.

## Checklist de deploy (quando aprovado)

1. Escolher provedor e confirmar custo/plano gratuito vigente + disco
   persistente. Sem disco persistente, não subir dados reais.
2. Conectar o repositório `drkenzocm/KENZO-AI-CORE` (branch `main`) ou
   publicar a imagem Docker.
3. Configurar as variáveis acima no cofre de segredos.
4. Confirmar HTTPS com certificado válido no domínio final.
5. Testar: `GET /health` → 200; `POST /mcp` sem token → 401;
   initialize → tools/list → kenzo_health → kenzo_run_audit com token.
6. Criar o conector personalizado **KENZO AI CORE** no Muse para
   `https://<dominio>/mcp` com Bearer pela página segura de credenciais.
7. Registrar domínio, provedor, custo e data da decisão no Castelo de
   Memória/README — sem registrar nenhum token.

## Rollback

Redeploy da imagem/commit anterior; o banco SQLite fica no volume e não é
apagado pelo rollback de código. Antes de qualquer migração de esquema,
copiar o arquivo do banco (backup) — ainda não há migração automatizada.

## Limites honestos atuais

- SQLite atende um único serviço; múltiplas instâncias exigiriam banco
  externo (decisão futura, com custo).
- Autenticação Bearer estática; OAuth 2.0 é a evolução quando houver mais
  de um cliente.
- Sem LLM conectado e sem acesso comprovado ao ambiente ativo da automação:
  a auditoria analisa somente o inventário cadastrado.
