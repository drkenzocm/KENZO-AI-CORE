# Aplicativo KENZO AI CORE + Central de Marketing (PWA)

Um único aplicativo para **computador e smartphone**, servido pelo próprio
KENZO AI CORE — sem loja de aplicativos e sem custo adicional de distribuição.

## Como abrir e instalar

- Local: `uvicorn kenzo_ai_core.main:app --reload` e abra `http://127.0.0.1:8000/app`
  (a raiz `/` também abre o app no navegador; clientes de API continuam
  recebendo JSON).
- Computador: ícone de instalação na barra de endereços do navegador.
- Smartphone: menu do navegador → **Adicionar à tela inicial**.
- Depois do deploy HTTPS (ver [DEPLOY.md](DEPLOY.md)), o mesmo endereço é o
  app nos dois aparelhos. Instalação como PWA exige HTTPS ou localhost.

## Telas

Hoje · Conselho (31 cadeiras, subconselhos, equipe criativa) · Conteúdo/Fila 430 ·
Mapa da automação · Inventário · Memórias · Auditoria · Configuração.
No smartphone, navegação por barra inferior; no computador, menu lateral.

## Dados e segurança

- Leitura e auditoria via MCP (`POST /mcp`): `kenzo_health`,
  `kenzo_list_inventory`, `kenzo_list_automation_map`, `kenzo_list_memories`,
  `kenzo_run_audit`. Nenhuma tela escreve na automação, publica ou gasta.
- Token (quando o servidor exige) é digitado na tela Configuração e fica só em
  `sessionStorage` do navegador; some ao fechar. Nunca envie token por chat
  nem grave no Git.
- Sem dado de paciente no aplicativo.
- O service worker guarda apenas o shell do app para abrir offline; respostas
  de `/api/*`, `/mcp` e `/health` nunca são cacheadas.
- Catálogo da Central embutido (Conselho, fila, regras) é referência local;
  dados ao vivo vêm do MCP quando cadastrados — sem métrica inventada.

## Limites honestos

- Ainda não é aplicativo nativo de loja (Play Store/App Store); é PWA instalável.
- Sem deploy HTTPS, só abre localmente (localhost) ou na rede do servidor.
- Escrita, publicação e gasto continuam exigindo aprovação expressa do
  Dr. Kenzo fora do app, como hoje.
