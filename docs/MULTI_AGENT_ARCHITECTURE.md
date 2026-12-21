# Arquitetura Multiagente — KENZO AI CORE

## Objetivo

O KENZO AI CORE será coordenado por um sistema multiagente. Agentes especializados colaboram por meio de tarefas, mensagens estruturadas e artefatos compartilhados, sob um orquestrador central. A especialização não elimina a responsabilidade global de preservar todas as funções existentes da automação.

## Sistema que os agentes devem servir

Os agentes existem para compreender e evoluir a automação principal do usuário — CLÍNICA MARKETING MESTRE UNIVERSAL, atualmente estruturada no MUSE — e não para operar como agentes genéricos sem contexto de negócio. Cada tarefa deve indicar o módulo, fluxo ou capacidade da automação afetada. Quando a evidência do sistema-alvo não estiver disponível, o agente deve solicitar ou localizar a exportação/documentação necessária e registrar a lacuna; nunca inventar a configuração real.

## Topologia

**Orquestrador Central** controla o ciclo de vida das tarefas, delegação, prioridades, limites, permissões, aprovações e consolidação dos resultados. Agentes não criam hierarquias paralelas nem executam ações fora do escopo concedido.

## Agentes previstos

1. **Agente Guardião de Funcionalidades:** mantém o inventário e verifica que nenhuma capacidade existente seja perdida.
2. **Agente Auditor:** examina módulos, fluxos, integrações, falhas, gargalos e oportunidades.
3. **Agente Arquiteto:** avalia impactos, dependências e coerência arquitetural.
4. **Agente Pesquisador:** investiga documentação, tecnologias, Skills e soluções externas, registrando fontes.
5. **Agente Estrategista/Prioridades:** classifica oportunidades por impacto, urgência, custo, risco e dependências.
6. **Agente Planejador:** converte melhorias em tarefas pequenas com critérios de aceitação.
7. **Agente Desenvolvedor:** propõe e implementa alterações dentro de um ambiente e permissões controlados.
8. **Agente de Testes e QA:** executa testes unitários, integração, regressão e avaliações de qualidade.
9. **Agente de Segurança:** analisa permissões, segredos, dados, dependências e riscos de execução.
10. **Agente de Memória:** organiza registros no Castelo de Memória, mantendo proveniência, versões e políticas.
11. **Agente Integrador:** valida contratos entre módulos e conectores, incluindo a futura integração MUSE.
12. **Agente Documentador:** atualiza arquitetura, inventário, changelog e relatórios.

A lista é uma topologia inicial, não uma obrigação de executar doze modelos separados. Agentes podem ser implementados como papéis especializados sobre o mesmo modelo ou sobre modelos diferentes, conforme custo, latência e qualidade.

## Fluxo padrão de uma melhoria

1. Auditor identifica uma oportunidade e anexa evidências.
2. Guardião de Funcionalidades compara a proposta com o inventário e os critérios de preservação.
3. Arquiteto e Segurança avaliam impacto, dependências e risco.
4. Pesquisador reúne referências quando necessário.
5. Estrategista prioriza; Planejador define escopo e critérios de aceitação.
6. Orquestrador solicita aprovação humana quando a mudança for relevante ou externa.
7. Desenvolvedor implementa em branch isolada ou ambiente de teste.
8. QA executa testes e suíte de regressão.
9. Guardião verifica que todas as capacidades anteriores continuam presentes.
10. Orquestrador só permite integração após aprovação e validações; caso contrário, solicita correção ou rollback.
11. Memória e Documentador registram decisões, alterações e resultados.

## Contrato de tarefa entre agentes

Além dos campos gerais, cada tarefa ligada à automação deve conter `target_system`, `target_component`, `source_evidence` e `environment` (documentação, cópia de teste ou produção). Tarefas sem componente-alvo ou evidência suficiente podem pesquisar e propor, mas não podem modificar o sistema.

Toda tarefa deve declarar:
- task_id e objetivo;
- agente responsável e agente solicitante;
- contexto mínimo necessário e referências;
- entradas e artefatos esperados;
- permissões e ferramentas disponíveis;
- limites de custo, tempo e tentativas;
- critérios de aceitação;
- estado, resultado, evidências e erros.

## Regras de coordenação

- Um único orquestrador é responsável pelo estado oficial da tarefa.
- Agentes não podem conceder permissões a si mesmos.
- Agentes não podem apagar registros de auditoria ou alterar políticas de segurança.
- Escritas concorrentes em um mesmo artefato devem ser serializadas ou reconciliadas.
- Resultados divergentes devem ser sinalizados e resolvidos com evidências.
- Agentes devem declarar incerteza e não inventar execução, teste ou fonte.
- Toda ferramenta externa passa por autorização e validação de argumentos.
- Ações destrutivas, produção, gastos e comunicação externa exigem aprovação explícita.
- O sistema deve impor limites de orçamento, profundidade, paralelismo e tempo para evitar loops de agentes.

## Avaliação

Medir precisão dos diagnósticos, taxa de regressão, melhorias confirmadas, falsos positivos, custo por tarefa, latência, falhas de ferramenta e necessidade de intervenção humana.

## Implementação incremental

1. Criar contratos tipados de agente, tarefa, mensagem e resultado.
2. Implementar orquestrador determinístico com fila e estados.
3. Começar com dois papéis: Auditor e Guardião de Funcionalidades.
4. Adicionar Planejador e QA.
5. Integrar memória com permissões por agente.
6. Adicionar pesquisa, desenvolvimento, segurança e demais papéis.
7. Implementar avaliação, limites operacionais e observabilidade.


## Estado implementado no repositório

A primeira fundação executável do multiagente agora contém:
- registro dos 12 perfis especializados e suas responsabilidades;
- contratos tipados de tarefa e plano;
- campos obrigatórios para sistema-alvo, componente-alvo e ambiente, além de evidências, permissões e critérios de aceitação;
- planejador determinístico para auditoria, análise, pesquisa, planejamento de melhoria e avaliação de integração;
- endpoints autenticados `GET /api/v1/agents` e `POST /api/v1/agents/plan`.

**Limite atual:** o planejador monta um roteiro; ele ainda não delega chamadas a modelos, não executa os 12 agentes e não modifica sistemas. Todos os perfis têm `writes_enabled=false`; o papel Desenvolvedor só pode preparar uma proposta. Execução multiagente real, fila persistente, mensagens entre agentes, avaliação e aprovação de propostas continuam como etapas futuras.

## Critério de conclusão

O sistema multiagente só será considerado operacional quando tarefas forem delegadas, rastreadas, limitadas, consolidadas e avaliadas por testes. A definição dos papéis neste documento não significa que os agentes já estejam implementados.
