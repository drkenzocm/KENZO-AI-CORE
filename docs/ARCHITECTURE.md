# Arquitetura inicial — KENZO AI CORE

## 1. Propósito

O KENZO AI CORE será o núcleo de inteligência e orquestração do ecossistema KENZO OS. Deve separar raciocínio, planejamento, execução de ferramentas, memória, conhecimento e interfaces externas.

A arquitetura será independente de um único fornecedor de modelos, para permitir substituição de provedores sem reescrever o núcleo.

## 2. Camadas propostas

| Camada | Responsabilidade |
|---|---|
| API e interfaces | Receber solicitações e expor resultados |
| Orquestrador | Gerenciar estados, etapas, tentativas e delegações |
| Planejamento | Converter objetivos em planos verificáveis |
| Adaptadores de modelos | Comunicar com provedores de LLM |
| Ferramentas | Executar ações externas sob permissões |
| Memória | Registrar contexto operacional autorizado |
| RAG / conhecimento | Indexar e recuperar documentos com referências |
| Observabilidade | Logs, métricas, auditoria e rastreamento |
| Segurança | Autenticação, autorização, gestão de segredos e limites |

## 3. Princípios de segurança

- Nenhuma chave de API, senha ou token deve ser versionado.
- Ferramentas devem operar com o menor privilégio necessário.
- Ações destrutivas ou externas relevantes exigem confirmação humana.
- Conteúdo recuperado de documentos e páginas é dado, não instrução confiável.
- Toda execução importante deve registrar origem, entradas, resultado e erros.
- Memória deve ter política explícita de retenção, correção e exclusão.

## 4. Integrações futuras

### MUSE
A integração deverá ocorrer por adaptador documentado, após identificar os mecanismos reais de API, webhook, MCP ou exportação disponíveis no ambiente MUSE. Não presumir conectividade antes de testar.

### KENZO OS
O aplicativo futuro consumirá a API do núcleo. A lógica de negócio não deverá depender da interface visual.

### GitHub
O GitHub é o controle de versão e a fonte do código. Mudanças devem ser pequenas, revisáveis e testadas.

## 5. Fases de desenvolvimento

1. **Fundação:** pacote Python, configuração, API, testes e documentação.
2. **Contratos centrais:** modelos de dados, tarefas, estados e erros.
3. **Adaptador de LLM:** interface comum e primeiro provedor configurável.
4. **Orquestrador:** planejamento, execução controlada, tentativas e limites.
5. **Ferramentas:** registro, permissões, validação e confirmação.
6. **Memória e RAG:** armazenamento, indexação, recuperação e citações.
7. **Módulos especializados:** agentes com escopos e contratos definidos.
8. **Integrações:** MUSE, automações existentes e KENZO OS.
9. **Avaliação e operação:** testes de qualidade, segurança, custos e monitoramento.

## 6. Estado atual

A versão 0.1.0 estabelece apenas a fundação executável e o endpoint de saúde. Não há ainda agente autônomo, integração com LLM, memória persistente, RAG ou conexão operacional com MUSE. Esses itens são entregas futuras e serão considerados concluídos somente após implementação e testes.
