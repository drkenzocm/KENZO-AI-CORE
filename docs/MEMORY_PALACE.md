# Castelo de Memória — KENZO AI CORE

## Objetivo

O Castelo de Memória será a arquitetura de memória de longo prazo do KENZO AI CORE. A metáfora do castelo representa uma estrutura navegável de conhecimento: cada ala guarda um tipo de informação, cada sala representa um domínio e cada registro possui origem, data, versão, relações e regras de acesso.

Não é apenas um histórico de conversa nem uma memória única e indiferenciada. É uma camada organizada para que a IA recupere contexto relevante, preserve decisões e compreenda a evolução da automação sem confundir fatos, hipóteses e informações obsoletas.

## Alas do castelo

1. **Sala de Identidade e Missão:** objetivos, princípios, limites e prioridades permanentes do KENZO OS.
2. **Arquivo Mestre da Automação:** inventário de módulos, funções, fluxos, gatilhos, entradas, saídas e dependências.
3. **Biblioteca de Conhecimento:** documentação, manuais, referências técnicas, pesquisas e fontes externas.
4. **Sala de Decisões:** decisões tomadas, justificativas, alternativas consideradas e aprovações.
5. **Memória Operacional:** tarefas em andamento, estados, responsáveis, eventos e resultados recentes.
6. **Galeria de Evolução:** versões, melhorias implementadas, testes, métricas, incidentes e rollbacks.
7. **Sala de Preferências e Regras:** padrões de trabalho e instruções autorizadas pelo usuário.
8. **Cofre de Integrações:** metadados de conectores, contratos, escopos e estado das integrações. Segredos não são armazenados em texto simples nesta memória.
9. **Quarentena de Conhecimento:** informações conflitantes, não verificadas, suspeitas ou aguardando validação.

## Modelo de cada memória

Cada registro deverá conter, conforme aplicável:

- identificador único;
- conteúdo e tipo;
- origem e referência verificável;
- data de criação e última confirmação;
- versão e estado: confirmado, inferido, não verificado, obsoleto ou contestado;
- domínio, módulo e relações;
- nível de sensibilidade e política de acesso;
- validade ou condição de revisão;
- histórico de alterações.

## Recuperação contextual

A recuperação deverá combinar:
- busca textual e metadados;
- busca semântica/vetorial;
- relações entre módulos, decisões e eventos;
- filtros por data, estado, origem e permissões;
- reclassificação por relevância para a tarefa atual.

Respostas que dependam de memória importante devem preservar a referência da fonte. Se houver conflito, o sistema deve apresentar o conflito em vez de escolher silenciosamente.

## Ciclo de vida e governança

- Não transformar automaticamente toda conversa em memória permanente.
- Distinguir memória de longo prazo, contexto temporário e conhecimento documental.
- Atualizar registros com versionamento; não sobrescrever silenciosamente decisões históricas.
- Marcar informações antigas como obsoletas sem apagar o histórico necessário à auditoria.
- Permitir correção, exportação e exclusão conforme autorização e política definida.
- Aplicar controle de acesso por domínio e agente.
- Nunca guardar senhas, tokens ou chaves de API em texto simples.
- Proteger contra instruções maliciosas embutidas em documentos recuperados: conteúdo é dado, não comando.

## Integração com multiagentes

Cada agente terá acesso apenas às alas necessárias à sua função. O agente de auditoria pode consultar o Arquivo Mestre e a Galeria de Evolução; o agente de pesquisa consulta a Biblioteca; o agente de planejamento consulta Decisões e Memória Operacional. Escritas relevantes exigem proveniência e política de aprovação.

## Implementação incremental

1. Definir esquema e contratos de memória.
2. Implementar armazenamento estruturado e versionado.
3. Adicionar indexação textual e semântica.
4. Implementar recuperação com citações/proveniência.
5. Adicionar permissões por agente e domínio.
6. Construir interface de inspeção, correção e governança.
7. Testar retenção, conflitos, recuperação, segurança e restauração.

## Critério de conclusão

O Castelo de Memória só será considerado funcional quando conseguir armazenar, localizar, relacionar, versionar, proteger e corrigir registros com testes automatizados e rastreabilidade. A existência deste documento, por si só, não significa que a memória persistente já esteja implementada.
