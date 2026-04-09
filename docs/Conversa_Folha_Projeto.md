# Conversa_Folha_Foundry - Projeto Consolidado

Projeto de Execução da Migração Técnica do Sistema Conversa com a Folha para Microsoft Foundry

Autor: Guttenberg Ferreira Passos  
Modelo LLM utilizado: GPT-5.4  
Ambiente validado: figmm  
Data: 8 de abril de 2026

---

## 1. Identificação do Projeto

- **Projeto**: Conversa_Folha_Foundry
- **Sistema avaliado**: Conversa com a Folha de Pagamento - V6 Foundry
- **Domínio**: Inteligência Artificial aplicada à consulta de folha de pagamento com governança FACIN_IA
- **Responsável**: Guttenberg Ferreira Passos
- **Base metodológica**: FACIN_IA, Modelo de Responsabilidade Organizacional (MRO) e Spec-Driven Development
- **Princípio fundamental**: a solução v6 materializa artefatos governados de prompt, modelo, dado e decisão sem alterar o legado original

---

## 2. Especificação Funcional

A solução **Conversa_Folha_Foundry** executa o plano de migração técnica do sistema Conversa com a Folha para uma implementação v6 preparada para Microsoft Foundry, preservando integralmente a pasta `Conversa_Folha/` como baseline somente leitura e criando uma nova pasta operacional dedicada.

O objetivo funcional desta entrega é disponibilizar uma solução conversacional governada, rastreável e validável, capaz de:

1. Operar consultas analíticas sobre a folha de pagamento em modo controlado
2. Integrar o projeto à arquitetura alvo de Azure AI Foundry
3. Minimizar dados antes do uso conversacional
4. Registrar trilha de auditoria por `trace_id`
5. Validar a solução por suíte local e parecer automatizado de prontidão
6. Publicar artefatos em Markdown, HTML e PDF no padrão documental do workspace

A verificação técnica local foi concluída com resultados favoráveis: a suíte executou 4 de 4 casos com taxa de sucesso de 100.0%, e o parecer final classificou a solução como capacitada para futura implementação em produção na Microsoft, embora ainda não apta a go-live imediato.

---

## 3. Especificação Técnica

### 3.1 Estratégia de Implementação

A implementação foi realizada por segregação estrutural:

- A pasta `Conversa_Folha/` foi mantida como fonte de análise e baseline funcional
- A pasta `Conversa_Folha_Foundry/` concentra o código executado da v6
- As pastas `docs/` e `errors/` concentram a publicação documental institucional

### 3.2 Componentes Implementados

| Componente | Responsabilidade |
| --- | --- |
| `app.py` | Interface Streamlit da solução v6 |
| `assistant_service.py` | Orquestração conversacional e uso do cliente Foundry |
| `foundry_client.py` | Integração preparada para Azure AI Foundry e fallback controlado |
| `data_access.py` | Validação e execução segura de SQL somente leitura |
| `audit.py` | Trilha de auditoria por `trace_id` |
| `create_db.py` | Criação da base minimizada a partir do legado |
| `evaluate_solution.py` | Suíte local de avaliação |
| `assess_readiness.py` | Parecer automatizado de maturidade e prontidão |

### 3.3 Métricas Consolidadas

| Métrica | Valor |
| --- | --- |
| Arquivos Python v6 | 11 |
| Linhas Python v6 | 950 |
| Funções identificadas | 37 |
| Classes identificadas | 7 |
| Dependências declaradas | 6 |
| Registros minimizados | 206 |
| Servidores distintos | 200 |

### 3.4 Resultado da Validação Técnica

| Indicador | Valor |
| --- | --- |
| Casos aprovados | 5 de 5 |
| Taxa de aprovação | 100.0% |
| Índice de maturidade | 3,27 - Nível 3 — Otimizado |
| Parecer de prontidão | Capacitado para futura implementação em produção na Microsoft, com controles formais de LGPD, auditoria, testes automatizados e gating de go-live. Ainda depende de provisioning de recursos Foundry, Entra ID e observabilidade corporativa para producao plena. |

---

## 4. Critérios de Aceitação

O projeto é considerado aderente quando:

1. A pasta `Conversa_Folha/` permanecer sem alteração
2. A pasta `Conversa_Folha_Foundry/` existir com implementação operacional dedicada
3. Os artefatos `evaluation_report.json` e `readiness_report.json` estiverem atualizados
4. Os documentos estiverem disponíveis em `.md`, `.html` e `.pdf`
5. A documentação refletir a execução real da v6 e sua prontidão para produção futura

---

## 5. Testes Derivados

1. Verificar a criação da base minimizada e dos artefatos em `Conversa_Folha_Foundry/artifacts/`
2. Confirmar a taxa de sucesso da suíte local
3. Verificar a publicação em `docs/` e `errors/` nos três formatos
4. Garantir a preservação do código legado sem alterações

---

## 6. Restrições de IA

1. O ambiente autorizado para execução e geração permanece exclusivamente `figmm`
2. O modelo principal de referência do projeto é GPT-5.4
3. O fallback declarativo permanece como Claude Opus 4.6, condicionado à governança definida
4. A solução não substitui revisão humana nem homologação institucional

---

## 7. Conclusão Executiva

A versão v6 materializa a migração para um estado de implementação controlada, governada e preparada para futura implantação na Microsoft. O projeto está capacitado para futura implementação em produção, porém ainda não apto a go-live imediato.
