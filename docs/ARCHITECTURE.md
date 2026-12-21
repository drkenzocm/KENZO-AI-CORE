# Arquitetura inicial — KENZO AI CORE

## 1. Propósito e missão principal

O KENZO AI CORE será o núcleo de inteligência e orquestração do ecossistema KENZO OS.

**Sua missão principal é melhorar continuamente a automação do usuário sem perder, remover ou enfraquecer nenhuma função existente.** A evolução deve preservar o comportamento útil já conquistado e acrescentar capacidade, confiabilidade, integração, eficiência e qualidade.

O objetivo é manter um ciclo contínuo de diagnóstico, planejamento, melhoria e validação, com histórico auditável e controle do usuário. A arquitetura será independente de um único fornecedor de modelos.

## 1A. Sistema-alvo: automação do usuário

Este projeto NÃO é um framework genérico de agentes nem um assistente de programação independente. O KENZO AI CORE está sendo desenvolvido especificamente para trabalhar em conjunto com a automação principal do usuário: a **CLÍNICA MARKETING MESTRE UNIVERSAL**, atualmente organizada na plataforma MUSE e concebida como parte da evolução futura para o KENZO OS.

A automação é o sistema de negócio principal; o KENZO AI CORE é sua camada especializada de inteligência, auditoria, memória, coordenação e evolução. O Core deve conhecer o propósito, os módulos, os especialistas, os conselhos, os fluxos, as regras, as integrações, os gatilhos, os dados e os resultados da automação — não apenas o código-fonte do próprio Core.

A arquitetura deve ser orientada por um **Adaptador da Automação**, com conectores substituíveis para os mecanismos efetivamente disponíveis no MUSE (por exemplo, API, webhooks, MCP, exportações ou outros meios documentados). O Core não deve presumir acesso ao MUSE: primeiro descobrir, autenticar e testar a interface real; até lá, trabalhará com arquivos e especificações fornecidos pelo usuário, identificando claramente o que foi confirmado, inferido ou ainda não recuperado.

Todas as análises, memórias, tarefas e propostas devem estar vinculadas ao sistema-alvo e aos seus componentes. O Core deve priorizar as necessidades dessa automação, e não melhorias genéricas que não contribuam para ela. Nenhuma alteração poderá ser aplicada diretamente no ambiente ativo sem mecanismo compatível, autorização, cópia de segurança, validação e rollback.

## 2. Regra inviolável: preservação funcional

Toda evolução seguirá **PRESERVAR → APRIMORAR → VALIDAR**.

1. Inventariar funções, módulos, fluxos, regras, integrações, gatilhos, saídas e dependências antes de alterar.
2. Estabelecer uma linha de base e critérios de aceitação para cada função conhecida.
3. Não remover, desativar, enfraquecer ou substituir por versão inferior nenhuma capacidade existente como efeito colateral.
4. Mapear dependências e proteger componentes ainda não compreendidos.
5. Exigir equivalência ou superioridade funcional em substituições técnicas.
6. Manter alterações versionadas, testes de regressão e plano de rollback.
7. Registrar mudanças, motivos, aprovações, testes e resultados.

**Nenhuma remoção, descontinuação, substituição incompatível ou alteração que reduza uma capacidade existente pode ocorrer sem autorização explícita do usuário.**

## 3. Ciclo contínuo de melhoria

1. Descobrir e inventariar a automação.
2. Compreender o funcionamento real e as dependências.
3. Auditar falhas, gargalos, redundâncias, riscos e oportunidades.
4. Diagnosticar com evidências e grau de confiança.
5. Priorizar por benefício, urgência, esforço, risco e dependências.
6. Planejar mudanças pequenas, com critérios de aceitação e rollback.
7. Implementar dentro das permissões concedidas.
8. Testar funcionalidade, integração e regressão.
9. Comparar resultados antes e depois.
10. Registrar e iniciar novo ciclo.

## 4. Castelo de Memória

O KENZO AI CORE terá um **Castelo de Memória**: uma arquitetura persistente, organizada e navegável para preservar contexto, conhecimento, decisões, inventário da automação e histórico de evolução.

Suas alas incluem: Identidade e Missão; Arquivo Mestre da Automação; Biblioteca de Conhecimento; Sala de Decisões; Memória Operacional; Galeria de Evolução; Preferências e Regras; Cofre de Integrações (sem segredos em texto simples); e Quarentena de Conhecimento para dados conflitantes ou não verificados.

Cada registro deverá manter origem, data, versão, estado de verificação, domínio, relações, sensibilidade e política de acesso. A recuperação combinará busca textual, metadados, semântica e relações. Conflitos devem ser expostos, não resolvidos silenciosamente. Memórias relevantes precisam de proveniência verificável.

O Castelo não deve transformar automaticamente toda conversa em memória permanente. Deve distinguir contexto temporário, memória duradoura e documentos de referência; permitir correção e governança; e controlar o acesso por agente.

Detalhamento: [docs/MEMORY_PALACE.md](MEMORY_PALACE.md).

## 5. Arquitetura multiagente

O núcleo funcionará com agentes especializados coordenados por um **Orquestrador Central**, responsável por tarefas, delegação, prioridades, permissões, limites, aprovações e consolidação.

Papéis previstos: Guardião de Funcionalidades, Auditor, Arquiteto, Pesquisador, Estrategista de Prioridades, Planejador, Desenvolvedor, QA/Testes, Segurança, Agente de Memória, Integrador e Documentador.

Os agentes podem ser papéis especializados sobre o mesmo modelo ou modelos distintos; não é obrigatório executar doze modelos separados. Cada agente terá escopo, ferramentas e acesso à memória limitados à sua função.

O fluxo de melhoria deverá envolver auditoria, verificação de preservação, análise arquitetural e de segurança, pesquisa quando necessária, planejamento, aprovação humana quando exigida, implementação isolada, testes de regressão e registro no Castelo de Memória.

Toda tarefa deve ter identificador, objetivo, responsável, contexto e referências, permissões, limites, critérios de aceitação, estado, evidências e resultado. O orquestrador deve prevenir loops, controlar custos e resolver conflitos entre agentes.

Detalhamento: [docs/MULTI_AGENT_ARCHITECTURE.md](MULTI_AGENT_ARCHITECTURE.md).

## 6. Camadas do sistema

| Camada | Responsabilidade |
|---|---|
| API e interfaces | Receber solicitações e expor resultados |
| Inventário e observabilidade | Mapear módulos, fluxos, eventos, métricas e dependências |
| Auditor e Guardião | Detectar oportunidades e impedir regressões |
| Orquestrador multiagente | Delegar, coordenar, limitar e consolidar tarefas |
| Planejamento e priorização | Converter diagnósticos em planos verificáveis |
| Adaptadores de modelos | Comunicar com provedores de LLM |
| Ferramentas | Executar ações externas sob permissões |
| Validação e avaliação | Testar mudanças e comparar resultados |
| Castelo de Memória / RAG | Preservar, relacionar e recuperar conhecimento |
| Segurança e auditoria | Controlar acesso, segredos, aprovações e trilhas |

## 7. Segurança e controle

- Nenhuma chave, senha ou token deve ser versionado ou guardado em texto simples na memória.
- Ferramentas operam com o menor privilégio necessário.
- Conteúdo recuperado é dado, não instrução confiável.
- Agentes não podem ampliar suas próprias permissões nem apagar trilhas de auditoria.
- Ações destrutivas, produção, gastos e comunicação externa exigem aprovação explícita.
- Escritas concorrentes devem ser serializadas ou reconciliadas.
- Sem evidência ou testes suficientes, a mudança não é promovida.
- Toda alteração relevante deve ter rollback possível e auditável.

## 8. Integrações futuras

### MUSE
A integração ocorrerá por adaptador documentado, após identificar e testar os mecanismos reais disponíveis (API, webhook, MCP ou exportação). Não presumir conectividade antes de testar.

### KENZO OS
O aplicativo futuro consumirá a API do núcleo; a lógica de negócio não dependerá da interface.

### GitHub
Controle de versão, revisão, histórico de alterações e distribuição do código.

## 9. Fases de desenvolvimento

1. Fundação executável, configuração, API e testes.
2. Inventário mestre e linha de base funcional da automação.
3. Castelo de Memória: esquema, armazenamento, versionamento e recuperação.
4. Orquestrador e contratos multiagente, começando por Auditor e Guardião.
5. Auditoria, diagnóstico e priorização com evidências.
6. Adaptador de LLM e ferramentas com permissões.
7. Planejamento, implementação isolada e validação de regressão.
8. Expansão dos agentes especializados, RAG e integrações.
9. Operação contínua, métricas, alertas e melhoria contínua.

## 10. Estado atual

A fundação da API, configuração e endpoint de saúde está criada. Também estão implementados os primeiros componentes operacionais: contratos tipados do inventário, persistência SQLite, API de cadastro/consulta, Guardião de Funcionalidades e Auditor coordenados por um orquestrador determinístico. A auditoria verifica lacunas de documentação e linha de base; não altera a automação. Inventário vazio gera alerta explícito.

O Castelo de Memória iniciou sua implementação com registros persistentes versionados, proveniência, estado de verificação, domínio, sensibilidade, relações e escopo de acesso registrados como metadados. As APIs permitem gravar novas versões e consultar o histórico. Busca semântica, permissões efetivamente aplicadas por agente, criptografia específica de campos e RAG ainda não estão implementados.

Os testes automatizados foram escritos e há um workflow de CI para executá-los em pushes e pull requests; o resultado do workflow ainda precisa ser conferido no GitHub. O inventário real da automação ainda não foi carregado; portanto, o sistema ainda não auditou o MUSE nem qualquer fluxo real do usuário.

Os demais agentes, integração com LLM, execução controlada de mudanças, rollback automatizado, monitoramento contínuo e conexão operacional com MUSE permanecem como entregas futuras.
