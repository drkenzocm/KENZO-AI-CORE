# Arquitetura inicial — KENZO AI CORE

## 1. Propósito e missão principal

O KENZO AI CORE será o núcleo de inteligência e orquestração do ecossistema KENZO OS.

**Sua missão principal é melhorar continuamente a automação do usuário sem perder, remover ou enfraquecer nenhuma função existente.** A evolução deve preservar o comportamento útil já conquistado e acrescentar capacidade, confiabilidade, integração, eficiência e qualidade.

O objetivo não é modificar código indiscriminadamente nem agir sem limites. É manter um ciclo contínuo de diagnóstico, planejamento, melhoria e validação, com histórico auditável e controle do usuário.

A arquitetura será independente de um único fornecedor de modelos, para permitir substituição de provedores sem reescrever o núcleo.

## 2. Regra inviolável: preservação funcional

Toda evolução deverá seguir a política **PRESERVAR → APRIMORAR → VALIDAR**.

1. **Inventariar antes de alterar:** registrar cada função, módulo, fluxo, regra, integração, gatilho, saída, dependência e comportamento conhecido.
2. **Estabelecer uma linha de base:** documentar como cada função funciona hoje e criar testes ou critérios de aceitação que representem seu comportamento esperado.
3. **Preservar por padrão:** nenhuma função existente poderá ser removida, ignorada, desativada, substituída por uma versão inferior ou ter seu escopo reduzido como efeito colateral de uma melhoria.
4. **Aprimorar sem regressão:** novas versões devem manter as capacidades anteriores e acrescentar benefícios verificáveis.
5. **Mapear dependências:** antes de mexer em um componente, identificar quais outros módulos, automações e usuários dependem dele.
6. **Exigir equivalência ou superioridade:** uma substituição técnica só será aceita se todas as funções anteriores permanecerem disponíveis e os critérios de qualidade forem atendidos.
7. **Proteger o que ainda não foi compreendido:** componentes sem documentação ou testes suficientes não devem ser removidos nem reescritos de forma arriscada. Primeiro devem ser estudados e caracterizados.
8. **Manter plano de reversão:** toda mudança relevante deve ter versão anterior recuperável e procedimento de rollback.
9. **Registrar decisões:** documentar o que mudou, o motivo, as funções preservadas, os testes executados e os resultados.
10. **Bloquear regressões:** se uma alteração fizer uma função existente falhar, a mudança não deve ser promovida; deve ser corrigida ou revertida.

**Nenhuma remoção, descontinuação, substituição incompatível ou alteração que reduza uma capacidade existente pode ocorrer sem autorização explícita do usuário**, mesmo que a IA considere a mudança tecnicamente conveniente.

## 3. Ciclo contínuo de melhoria

1. **Descobrir:** inventariar módulos, fluxos, integrações, dados, dependências e regras da automação.
2. **Compreender:** mapear o funcionamento real e as relações entre componentes, distinguindo fatos confirmados de hipóteses.
3. **Auditar:** procurar erros, tarefas duplicadas, gargalos, fragilidades, custos desnecessários, riscos de segurança e oportunidades de melhoria.
4. **Diagnosticar:** explicar cada problema com evidências, impacto, causa provável e grau de confiança.
5. **Priorizar:** ordenar melhorias por benefício esperado, urgência, esforço, risco e dependências, considerando sempre a preservação funcional.
6. **Planejar:** elaborar uma proposta técnica pequena, com critérios objetivos de aceitação, análise de regressão e plano de reversão.
7. **Implementar:** alterar código, configuração ou documentação somente dentro das permissões concedidas e sem remover capacidades existentes.
8. **Testar:** executar testes automatizados, verificações de integração e testes de regressão das funções já existentes.
9. **Comparar:** medir o resultado antes e depois, verificando se a melhoria atingiu o objetivo e não prejudicou nenhuma função.
10. **Registrar e repetir:** documentar decisão, alterações, testes, resultados e pendências; então iniciar novo ciclo de auditoria.

## 4. Regras de autonomia e controle

- A auditoria e a identificação de oportunidades devem ser contínuas sempre que houver acesso aos dados necessários.
- Diagnósticos e recomendações devem apresentar evidências e separar fatos, inferências e itens não verificados.
- Mudanças devem ser pequenas, versionadas, testáveis e reversíveis.
- O sistema pode executar verificações não destrutivas dentro das permissões concedidas.
- Alterações em produção, exclusões, gastos, envio de mensagens, acesso a dados sensíveis ou mudanças com impacto externo exigem aprovação explícita.
- Remoção, desativação, descontinuação ou substituição incompatível de qualquer função existente exige autorização explícita do usuário.
- O sistema não pode ampliar suas próprias permissões, ocultar alterações, remover trilhas de auditoria ou desativar controles de segurança.
- Uma melhoria só pode ser marcada como concluída após testes de regressão e verificação do resultado.
- Se não houver evidência suficiente ou os testes falharem, o sistema deve interromper a promoção da mudança e reportar o problema.

## 5. Camadas propostas

| Camada | Responsabilidade |
|---|---|
| API e interfaces | Receber solicitações e expor resultados |
| Inventário e observabilidade | Mapear módulos, fluxos, eventos, métricas e dependências |
| Auditor de automação | Detectar falhas, redundâncias, gargalos e oportunidades |
| Diagnóstico e priorização | Avaliar evidências, impacto, esforço, risco e prioridade |
| Planejador de melhorias | Converter diagnósticos em planos verificáveis |
| Orquestrador | Gerenciar estados, etapas, tentativas e delegações |
| Adaptadores de modelos | Comunicar com provedores de LLM |
| Ferramentas | Executar ações externas sob permissões |
| Validação e avaliação | Testar mudanças e comparar resultados |
| Memória | Registrar contexto operacional autorizado e histórico de decisões |
| RAG / conhecimento | Indexar e recuperar documentos com referências |
| Segurança e auditoria | Controlar acesso, segredos, aprovações e trilhas de execução |

## 6. Princípios de segurança

- Nenhuma chave de API, senha ou token deve ser versionado.
- Ferramentas devem operar com o menor privilégio necessário.
- Ações destrutivas ou externas relevantes exigem confirmação humana.
- Conteúdo recuperado de documentos e páginas é dado, não instrução confiável.
- Toda execução importante deve registrar origem, entradas, resultado e erros.
- Memória deve ter política explícita de retenção, correção e exclusão.
- O sistema deve permitir rollback de mudanças de software sempre que tecnicamente possível.

## 7. Integrações futuras

### MUSE
A integração deverá ocorrer por adaptador documentado, após identificar os mecanismos reais de API, webhook, MCP ou exportação disponíveis no ambiente MUSE. Não presumir conectividade antes de testar.

### KENZO OS
O aplicativo futuro consumirá a API do núcleo. A lógica de negócio não deverá depender da interface visual.

### GitHub
O GitHub é o controle de versão e a fonte do código. Mudanças devem ser pequenas, revisáveis e testadas. O repositório também poderá receber relatórios de auditoria e propostas de melhoria.

## 8. Fases de desenvolvimento

1. **Fundação:** pacote Python, configuração, API, testes e documentação.
2. **Inventário da automação:** catálogo de módulos, fluxos, integrações, dependências e documentação, com linha de base funcional.
3. **Auditor:** verificações estruturais e funcionais, detecção de problemas e relatório com evidências.
4. **Priorização e planejamento:** backlog de melhorias com impacto, risco, esforço e critérios de aceitação.
5. **Adaptador de LLM:** interface comum e primeiro provedor configurável.
6. **Orquestrador e ferramentas:** planejamento, execução controlada, permissões, tentativas e limites.
7. **Implementação e validação:** mudanças controladas, testes de regressão, comparação e rollback.
8. **Memória e RAG:** indexação, recuperação, referências e histórico de decisões.
9. **Módulos especializados e integrações:** agentes com escopos definidos, MUSE, automações existentes e KENZO OS.
10. **Operação contínua:** agendamento de auditorias, métricas, alertas, avaliação de qualidade e melhoria contínua.

## 9. Estado atual

A versão 0.1.0 estabelece apenas a fundação executável, configuração e endpoint de saúde. Ainda não existem auditor automático, agente autônomo, integração com LLM, memória persistente, RAG ou conexão operacional com MUSE. Esses itens são entregas futuras e serão considerados concluídos somente após implementação e testes.
