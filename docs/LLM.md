# Adaptador de modelos — KENZO AI CORE

## Estado

O Core possui um adaptador inicial para APIs compatíveis com o formato OpenAI Chat Completions. O adaptador é opcional e permanece desativado até que o proprietário configure explicitamente provedor, modelo e credencial. Nenhuma chamada real a um provedor foi feita durante o desenvolvimento.

## Configuração

| Variável | Finalidade |
|---|---|
| KENZO_LLM_PROVIDER | Use openai_compatible para ativar; disabled é o padrão. |
| KENZO_LLM_BASE_URL | URL base da API compatível. |
| KENZO_LLM_MODEL | Identificador do modelo escolhido pelo proprietário. |
| KENZO_LLM_API_KEY | Chave privada, somente em cofre de segredos ou .env local ignorado pelo Git. |
| KENZO_LLM_TIMEOUT_SECONDS | Limite de espera da requisição. |

Em produção, o adaptador recusa endpoints que não usem HTTPS. Não registrar chaves em logs, documentação, memória ou Git. O arquivo .env.example contém apenas valores demonstrativos e deixa o provedor desativado.

## Endpoint

POST /api/v1/assistant/consult recebe prompt e contexto opcional. Exige a autenticação da API. Responde com provedor, modelo e texto. Se o provedor não estiver configurado, retorna 503; se o serviço externo falhar, retorna 502 com mensagem sanitizada.

## Limites e segurança

- Esta consulta é somente leitura; não executa alterações na automação.
- O prompt de sistema orienta o modelo a trabalhar apenas com a automação-alvo e distinguir CONFIRMADO, INFERIDO e NÃO RECUPERADO.
- O assistente monta contexto a partir do inventário, do Mapa Mestre e da última versão elegível do Castelo de Memória, diretamente no banco local do Core.
- Memórias marcadas como sensíveis ou fora do escopo assistant/orchestrator são excluídas do contexto enviado ao modelo.
- A seleção atual é lexical e limitada; ainda não é busca semântica/RAG.
- O adaptador não concede acesso ao MUSE, GitHub ou ferramentas externas.
- A resposta do modelo não é evidência de que uma ação foi executada ou de que um dado está confirmado.
- Antes de habilitar qualquer provedor, o proprietário deve verificar modelo, preço, política de retenção de dados e limites de uso diretamente com o fornecedor.
- O próximo passo é conectar o assistente ao orquestrador multiagente, mantendo permissões, trilha de auditoria e aprovação humana.
