# FACIN_IA_D_P_Foundry

Workspace do projeto Conversa com a Folha, contendo a base legada, a implementação migrada para Foundry e os artefatos documentais publicados com o método FACIN_IA.

## Visão Geral

Este repositório está organizado para separar claramente:

- o sistema legado original em Conversa_Folha/
- a implementação v6 preparada para Microsoft Foundry em Conversa_Folha_Foundry/
- a documentação executiva e técnica publicada em docs/
- os registros de pendências e bloqueios em errors/
- os insumos e templates de referência em docs_referencia/

O objetivo do workspace é permitir evolução governada da solução, com rastreabilidade de artefatos de IA, avaliação de maturidade FACIN_IA, conformidade LGPD e preparação para futura operação institucional.

## Estrutura Principal

| Caminho | Finalidade |
| --- | --- |
| Conversa_Folha/ | Implementação legada preservada como baseline somente leitura |
| Conversa_Folha_Foundry/ | Solução v6 com Streamlit, base minimizada, auditoria e integração preparada para Foundry |
| docs/ | Documentação publicada em Markdown, HTML e PDF |
| errors/ | Pendências residuais e bloqueios de go-live |
| docs_referencia/ | Modelos e documentos de referência utilizados na geração documental |
| scripts/ | Automação para geração e atualização dos documentos do projeto |
| plugins/ | Artefatos complementares do plugin FACIN_IA |

## Componentes Mais Importantes

### Solução v6

- Conversa_Folha_Foundry/app.py: interface Streamlit da solução
- Conversa_Folha_Foundry/assistant_service.py: orquestração das interações e aplicação dos controles de governança
- Conversa_Folha_Foundry/foundry_client.py: integração preparada para Azure AI Foundry e fallback local controlado
- Conversa_Folha_Foundry/create_db.py: geração da base SQLite minimizada
- Conversa_Folha_Foundry/evaluate_solution.py: avaliação funcional automatizada
- Conversa_Folha_Foundry/assess_readiness.py: parecer de prontidão operacional

### Documentação executiva

- docs/Conversa_Folha_Indice_Executivo.md: ponto central de navegação
- docs/Conversa_Folha_Avaliacao_Maturidade.md: avaliação FACIN_IA completa
- docs/Conversa_Folha_Plano_Executivo.md: visão executiva, riscos e indicadores
- docs/Conversa_Folha_Dashboard_Executivo.html: painel consolidado para leitura gerencial

## Como Executar

### Requisitos

- Python configurado no ambiente do workspace
- dependências do módulo Conversa_Folha_Foundry instaladas

### Fluxo recomendado

1. Acesse a pasta Conversa_Folha_Foundry/.
2. Gere a base minimizada com python create_db.py.
3. Execute os testes com pytest.
4. Gere a avaliação funcional com python evaluate_solution.py.
5. Gere o parecer de prontidão com python assess_readiness.py.
6. Inicie a interface com streamlit run app.py.

## Governança e Situação Atual

- Maturidade FACIN_IA atual: 3,27
- Classificação atual: Nível 3 — Otimizado
- Conformidade LGPD consolidada: 3,25
- Suíte funcional: 5 de 5 casos aprovados
- Testes automatizados: 7 testes aprovados

A solução está capacitada para futura implementação em produção na Microsoft, mas ainda depende de provisioning corporativo de Azure AI Foundry, integração com Entra ID, telemetria operacional e homologação formal de go-live.

## Navegação Recomendada

Para entender o projeto de forma rápida, a sequência mais útil é:

1. docs/Conversa_Folha_Indice_Executivo.md
2. docs/Conversa_Folha_Projeto.md
3. docs/Conversa_Folha_Plano_Migracao_Foundry_v6.md
4. docs/Conversa_Folha_Avaliacao_Maturidade.md
5. docs/Conversa_Folha_Documentacao_Codigo.md
6. docs/Conversa_Folha_Dashboard_Executivo.html

## Observações

- A pasta Conversa_Folha/ deve ser tratada como baseline legada e preservada.
- A implementação ativa e evolutiva do projeto está em Conversa_Folha_Foundry/.
- A documentação publicada em docs/ é o retrato oficial do estado atual da solução.