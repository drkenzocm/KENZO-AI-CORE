# KENZO AI CORE

Núcleo de inteligência artificial do ecossistema KENZO OS.

O projeto começa como uma base modular, auditável e independente de fornecedor de modelos. A primeira entrega estabelece a aplicação executável, configuração por ambiente, endpoint de saúde, testes e documentação arquitetural.

## Objetivos de longo prazo

- Orquestrar tarefas e fluxos de trabalho.
- Integrar modelos de IA por meio de adaptadores substituíveis.
- Disponibilizar ferramentas com permissões explícitas.
- Manter memória e recuperação de conhecimento (RAG) com rastreabilidade.
- Coordenar módulos especializados.
- Integrar-se futuramente ao MUSE e ao KENZO OS.

Essas capacidades serão implementadas por etapas. Este repositório inicial não declara que elas já estejam operacionais.

## Requisitos

- Python 3.11 ou superior
- Git

## Executar localmente

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn kenzo_ai_core.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. Documentação interativa: `/docs`.

## Testes

```bash
pytest
```

## Estrutura

```text
src/kenzo_ai_core/   aplicação principal
tests/               testes automatizados
docs/                arquitetura e decisões técnicas
```

## Princípios

1. Modularidade: cada capacidade deve ter fronteiras claras.
2. Segurança: segredos ficam em variáveis de ambiente, nunca no Git.
3. Permissões: ferramentas externas exigem autorização explícita.
4. Rastreabilidade: ações relevantes devem gerar registros.
5. Testabilidade: componentes críticos devem ter testes.
6. Evolução incremental: cada etapa precisa funcionar antes da próxima.

Consulte [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) para o plano técnico inicial.
