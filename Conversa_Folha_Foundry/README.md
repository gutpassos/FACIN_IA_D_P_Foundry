# Conversa_Folha_Foundry

Versao v6 do sistema Conversa com a Folha, adaptada para Microsoft Foundry com governanca, auditoria e dados minimizados.

## Objetivos

- Executar consultas conversacionais sobre a folha em uma base SQLite minimizada.
- Integrar GPT-5.4 via Azure AI Foundry quando o endpoint estiver provisionado.
- Manter modo controlado local para validacao tecnica e documentacao.
- Bloquear consultas por CPF bruto e sintetizar localmente respostas com dado pessoal.
- Formalizar controles de LGPD, PAT, DPO e aprovacao de go-live.

## Estrutura principal

- app.py: interface Streamlit da versao v6.
- create_db.py: cria a base minimizada a partir do CSV legado.
- assistant_service.py: orquestra SQL, consulta e resposta.
- foundry_client.py: integra Foundry e fallback controlado.
- assess_readiness.py: avalia prontidao para futura implementacao em producao.
- evaluate_solution.py: executa casos de validacao local.
- tests/: suite pytest para controles de governanca e seguranca.

## Como executar no ambiente figmm

1. Gere a base local com `python create_db.py`.
2. Execute a validacao automatizada com `pytest`.
3. Execute a avaliacao com `python evaluate_solution.py`.
4. Gere o parecer de prontidao com `python assess_readiness.py`.
5. Inicie a interface com `streamlit run app.py`.

## Variaveis opcionais

- FOUNDRY_PROJECT_ENDPOINT
- FOUNDRY_MODEL_DEPLOYMENT
- FOUNDRY_FALLBACK_DEPLOYMENT
- FOUNDRY_LIVE_APPROVED
- FOUNDRY_USE_MOCK_MODE

Sem endpoint Foundry provisionado, ou sem aprovacao formal via `FOUNDRY_LIVE_APPROVED=true`, o sistema roda em modo mock-controlado para validacao tecnica local.