# Conversa_Folha_Foundry - Documentação do Código Python

Autor: Guttenberg Ferreira Passos  
Modelo LLM de referência do projeto: GPT-5.4  
Ambiente validado: figmm  
Data: 8 de abril de 2026

---

## 1. Escopo

Este documento descreve a implementação v6 localizada em Conversa_Folha_Foundry/. A pasta Conversa_Folha/ foi preservada como baseline legada somente leitura.

A documentação foi produzida por análise estática dos módulos Python da pasta v6, acompanhada dos artefatos de avaliação e prontidão gerados pela execução local do projeto.

## 2. Inventário Consolidado

| Arquivo | Linhas | Classes | Funções | Responsabilidade |
| --- | ---: | ---: | ---: | --- |
| app.py | 80 | 0 | 0 | Interface Streamlit e composição da experiência conversacional v6. |
| assess_readiness.py | 118 | 0 | 3 | Cálculo automatizado de maturidade e prontidão futura para produção. |
| assistant_service.py | 135 | 2 | 4 | Orquestração da conversa, montagem de contexto e chamadas ao cliente Foundry. |
| audit.py | 21 | 0 | 3 | Registro rastreável de execução e eventos em trilha JSONL. |
| config.py | 62 | 1 | 4 | Leitura e centralização das configurações da solução. |
| create_db.py | 58 | 0 | 3 | Criação da base minimizada a partir dos dados legados. |
| data_access.py | 97 | 1 | 4 | Acesso controlado ao SQLite com restrição a operações de leitura. |
| evaluate_solution.py | 59 | 0 | 1 | Suíte local de testes e verificação funcional da v6. |
| foundry_client.py | 177 | 2 | 9 | Abstração de acesso ao Azure AI Foundry e fallback controlado. |
| governance.py | 90 | 1 | 6 | Regras e estruturas de governança aplicadas à operação da v6. |
| prompts.py | 53 | 0 | 0 | Definição dos prompts e instruções operacionais do assistente. |
| TOTAL | 950 | 7 | 37 | Implementação consolidada da v6 |

## 3. Arquitetura do Sistema

A implementação Conversa_Folha_Foundry está organizada em quatro camadas principais:

1. **Camada de Interface** — Streamlit para interação do usuário e acionamento da solução.
2. **Camada de Orquestração** — serviço conversacional e cliente Foundry.
3. **Camada de Governança** — auditoria, configuração e regras de controle.
4. **Camada de Dados** — acesso SQLite minimizado, suíte de avaliação e relatórios de prontidão.

### 3.1 Diagrama de Componentes

```mermaid
flowchart TB
    U[Usuário] --> UI[app.py - Streamlit]
    UI --> SERVICE[assistant_service.py]
    SERVICE --> FOUNDRY[foundry_client.py]
    SERVICE --> PROMPTS[prompts.py]
    SERVICE --> ACCESS[data_access.py]
    SERVICE --> AUDIT[audit.py]
    ACCESS --> DB[(SQLite minimizado)]
    CREATEDB[create_db.py] --> DB
    EVAL[evaluate_solution.py] --> SERVICE
    READY[assess_readiness.py] --> EVAL
    GOV[governance.py] --> SERVICE
    CONFIG[config.py] --> UI
```

### 3.2 Fluxo de Execução

```mermaid
sequenceDiagram
    participant User as Usuário
    participant App as app.py
    participant Service as assistant_service.py
    participant Foundry as foundry_client.py
    participant Data as data_access.py
    participant Audit as audit.py
    participant DB as SQLite

    User->>App: Envia pergunta
    App->>Service: Processa requisição
    Service->>Foundry: Solicita resposta do modelo
    Service->>Data: Executa consulta segura
    Data->>DB: SELECT controlado
    DB-->>Data: Resultado da consulta
    Data-->>Service: Dados formatados
    Service->>Audit: Registra trilha JSONL
    Service-->>App: Resposta consolidada
    App-->>User: Exibe resultado
```

---

## 4. Módulos Documentados

### 4.1 app.py

- **Responsabilidade**: Interface Streamlit e composição da experiência conversacional v6.
- **Linhas analisadas**: 80
- **Imports**: 6
- **Classes**: 0
- **Funções**: 0
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: Nenhuma função declarada

### 4.2 assess_readiness.py

- **Responsabilidade**: Cálculo automatizado de maturidade e prontidão futura para produção.
- **Linhas analisadas**: 118
- **Imports**: 5
- **Classes**: 0
- **Funções**: 3
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: `_has_pytest_suite`, `_compute_dimensions`, `run_readiness_assessment`

### 4.3 assistant_service.py

- **Responsabilidade**: Orquestração da conversa, montagem de contexto e chamadas ao cliente Foundry.
- **Linhas analisadas**: 135
- **Imports**: 7
- **Classes**: 2
- **Funções**: 4
- **Classes identificadas**: `InteractionResult`, `FoundryConversationService`
- **Funções identificadas**: `__init__`, `ask`, `_audit`, `interaction_to_dict`

### 4.4 audit.py

- **Responsabilidade**: Registro rastreável de execução e eventos em trilha JSONL.
- **Linhas analisadas**: 21
- **Imports**: 6
- **Classes**: 0
- **Funções**: 3
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: `new_trace_id`, `utc_now_iso`, `append_audit_record`

### 4.5 config.py

- **Responsabilidade**: Leitura e centralização das configurações da solução.
- **Linhas analisadas**: 62
- **Imports**: 5
- **Classes**: 1
- **Funções**: 4
- **Classes identificadas**: `Settings`
- **Funções identificadas**: `live_mode_enabled`, `live_mode_requested`, `runtime_mode_label`, `get_settings`

### 4.6 create_db.py

- **Responsabilidade**: Criação da base minimizada a partir dos dados legados.
- **Linhas analisadas**: 58
- **Imports**: 5
- **Classes**: 0
- **Funções**: 3
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: `mask_cpf`, `hash_matricula`, `build_database`

### 4.7 data_access.py

- **Responsabilidade**: Acesso controlado ao SQLite com restrição a operações de leitura.
- **Linhas analisadas**: 97
- **Imports**: 5
- **Classes**: 1
- **Funções**: 4
- **Classes identificadas**: `QueryResult`
- **Funções identificadas**: `row_count`, `validate_select_query`, `execute_select_query`, `rows_to_markdown_table`

### 4.8 evaluate_solution.py

- **Responsabilidade**: Suíte local de testes e verificação funcional da v6.
- **Linhas analisadas**: 59
- **Imports**: 5
- **Classes**: 0
- **Funções**: 1
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: `run_evaluation`

### 4.9 foundry_client.py

- **Responsabilidade**: Abstração de acesso ao Azure AI Foundry e fallback controlado.
- **Linhas analisadas**: 177
- **Imports**: 8
- **Classes**: 2
- **Funções**: 9
- **Classes identificadas**: `ModelOutput`, `FoundryClientFacade`
- **Funções identificadas**: `__init__`, `live_mode_enabled`, `generate_sql`, `generate_answer`, `_get_openai_client`, `_generate_sql_live`, `_generate_answer_live`, `_generate_sql_mock`, `_generate_answer_mock`

### 4.10 governance.py

- **Responsabilidade**: Regras e estruturas de governança aplicadas à operação da v6.
- **Linhas analisadas**: 90
- **Imports**: 6
- **Classes**: 1
- **Funções**: 6
- **Classes identificadas**: `QuestionGovernanceAssessment`
- **Funções identificadas**: `redact_sensitive_text`, `assess_question`, `result_requires_local_answer`, `list_active_controls`, `governance_roles_status`, `load_governance_catalog`

### 4.11 prompts.py

- **Responsabilidade**: Definição dos prompts e instruções operacionais do assistente.
- **Linhas analisadas**: 53
- **Imports**: 1
- **Classes**: 0
- **Funções**: 0
- **Classes identificadas**: Nenhuma classe declarada
- **Funções identificadas**: Nenhuma função declarada


## 5. Achados Técnicos Relevantes

1. A v6 troca a dependência direta do legado por uma fachada preparada para Azure AI Foundry.
2. A base operacional foi minimizada antes do uso conversacional.
3. A auditoria técnica foi externalizada em JSONL com trace_id.
4. A solução possui fallback controlado para manter validação local na ausência de endpoint Foundry provisionado.
5. A documentação automatizada agora reflete a arquitetura e os módulos reais da pasta Conversa_Folha_Foundry/.

## 6. Resultado da Execução

| Indicador | Resultado |
| --- | --- |
| Banco v6 | Criado com sucesso |
| Suíte local | 100.0% de aprovação |
| Score ponderado de prontidão | 4.09 |
| Situação para produção futura | Capacitado para futura implementação em produção na Microsoft, com controles formais de LGPD, auditoria, testes automatizados e gating de go-live. Ainda depende de provisioning de recursos Foundry, Entra ID e observabilidade corporativa para producao plena. |

---

## 7. Observações de Governança

1. O código original da pasta `Conversa_Folha/` permanece preservado.
2. A v6 introduz segregação explícita entre legado, implementação nova e artefatos de publicação.
3. O modelo declarado para a solução v6 é GPT-5.4, com fallback formal Claude Opus 4.6.
4. A documentação foi gerada por análise estática e pelos relatórios reais de avaliação/prontidão da solução.
