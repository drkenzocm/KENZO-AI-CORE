# Mapa Mestre da Automação

## Objetivo

Manter um inventário rastreável da CLÍNICA MARKETING MESTRE UNIVERSAL para que o KENZO AI CORE possa compreender o sistema-alvo antes de auditar ou propor melhorias. O mapa não é uma cópia da configuração ativa do MUSE e não concede acesso à plataforma.

## Estados obrigatórios de evidência

- **CONFIRMADO (confirmed)**: observado em exportação, documentação oficial da automação, resposta de API ou inspeção direta reproduzível. Exige evidence_source preenchido.
- **INFERIDO (inferred)**: informado anteriormente pelo usuário ou deduzido de contexto, mas ainda não validado na configuração ativa. A origem deve ser descrita claramente.
- **NÃO RECUPERADO (not_recovered)**: informação necessária ainda ausente. Não pode ser tratada como inexistente nem como prova de que o componente não existe.

## Registro versionado

Cada componente possui component_id estável. Novos registros com o mesmo ID criam uma versão nova; versões anteriores permanecem disponíveis. A API expõe:

- POST /api/v1/automation/components — acrescenta uma versão.
- GET /api/v1/automation/components — lista a versão atual de cada componente.
- GET /api/v1/automation/components?component_id=<id> — lista o histórico.

O MCP expõe a ferramenta somente de leitura kenzo_list_automation_map.

Campos registrados incluem sistema-alvo, tipo de componente, descrição, estado e fonte da evidência, ambiente, entradas, saídas, dependências, gatilhos, regras, integrações, responsável e estado ativo quando conhecido.

## Contexto inicial conhecido — ainda não validado

Os itens abaixo foram mencionados anteriormente pelo usuário e servem apenas como pistas para orientar a coleta. Não foram importados como fatos confirmados nem inseridos como inventário operacional:

| Item mencionado | Estado atual |
|---|---|
| 36 especialistas | INFERIDO — falta exportação/inspeção |
| Conselho Estratégico com 31 cadeiras | INFERIDO — falta exportação/inspeção |
| 93 posições (31 × 3) | INFERIDO — falta definição e validação |
| Simbiose Criativa, Módulo 32 | INFERIDO — falta configuração |
| Perfil Zero, Módulo 33 | INFERIDO — falta configuração |
| Cadastro Mestre Universal A–S | INFERIDO — falta estrutura detalhada |
| Central, Conselho e Consolidador | INFERIDO — faltam fluxos e dependências |
| Lembretes D-4 | INFERIDO — faltam gatilho, agenda e ação |

## Próxima coleta necessária

Solicitar ao usuário exportações, capturas ou documentação do MUSE que mostrem, preferencialmente:

1. Lista completa de módulos, especialistas e agentes.
2. Fluxos e etapas de cada automação.
3. Regras, condições, gatilhos e agendamentos.
4. Entradas, saídas, integrações e dependências.
5. Configurações de memória, permissões e tratamento de erros.
6. Versões, histórico de alterações e critérios de sucesso.

Cada dado coletado deve preservar sua origem. Conflitos devem permanecer visíveis para resolução humana. Nenhum componente deve ser apagado ou desativado como efeito da coleta ou auditoria.
