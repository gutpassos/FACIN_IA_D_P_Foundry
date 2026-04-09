# Conversa_Folha_Foundry - Avaliação de Maturidade FACIN_IA

Autor: Guttenberg Ferreira Passos  
Modelo LLM utilizado: GPT-5.4  
Ambiente validado: figmm  
Data: 8 de abril de 2026

---

## 1. Identificação da Avaliação

- **Projeto avaliado**: Conversa com a Folha de Pagamento - V6 Foundry
- **Metodologia**: FACIN_IA — Indicadores de Maturidade de Governança Aplicada à Inteligência Artificial
- **Avaliador**: Guttenberg Ferreira Passos
- **Modelo LLM de referência**: GPT-5.4
- **Data da avaliação**: 8 de abril de 2026

---

## 2. Objetivo

Avaliar o nível de maturidade do projeto Conversa_Folha_Foundry segundo os 18 indicadores prioritários definidos pelo modelo FACIN_IA, distribuídos em 6 dimensões obrigatórias, gerando um índice consolidado de governança de IA. Esta avaliação inclui:

- **Matriz MRO_RACI** — Modelo de Responsabilidade Organizacional
- **Conformidade LGPD** — Lei Geral de Proteção de Dados (Lei 13.709/2018)
- **Resolução CD/ANPD Nº 19/2024** — Regulamento de Comunicação de Incidente de Segurança
- **Avaliação de Risco Algorítmico** — Riscos de IA aplicada à consulta de dados de folha de pagamento

O sistema compreende uma aplicação Streamlit governada, com base SQLite minimizada, cliente preparado para Azure AI Foundry, fallback local controlado, trilha persistente de auditoria e restrições formais para uso administrativo e promoção a produção.

---

## 3. Escala de Maturidade

| Nível | Classificação | Descrição |
| --- | --- | --- |
| 1 | Inicial | Inexistente, ad hoc ou informal |
| 2 | Em Desenvolvimento | Parcial, piloto ou dependente de indivíduos |
| 3 | Otimizado | Formalizado, repetível e aplicado nas iniciativas principais |
| 4 | Consolidado | Integrado à governança, monitorado por métricas e com responsabilização |
| 5 | Estabelecido | Otimizado continuamente, auditável, interoperável |

---

## 4. Pesos das Dimensões

| Dimensão | Peso |
| --- | --- |
| Estratégia e Governança de IA | 20% |
| Dados e Infraestrutura | 15% |
| Talento e Cultura | 15% |
| Desenvolvimento e Operação de IA (DevOps/MLOps) | 20% |
| Ética, Transparência e Gestão de Risco | 20% |
| Impacto Social e Valor | 10% |

---

## 5. Avaliação por Dimensão

### 5.1 Estratégia e Governança de IA

#### EG1 — Cobertura de política e estratégia de IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | A v6 possui plano executivo, plano de migração, catálogo governado de artefatos e regra formal de go-live via configuração aprovada. |
| Justificativa | Existe estratégia de adoção e governança documentada para a solução, mas a política institucional de IA ainda depende de aprovação corporativa formal. |

#### EG2 — Governança do portfólio de casos de uso de IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | O caso de uso Conversa_Folha_Foundry está documentado com PAT e DPO provisionais, riscos executivos e bloqueios de go-live. |
| Justificativa | Há governança do caso de uso principal, mas ainda não existe gestão institucional de portfólio ou comitê corporativo de priorização. |

#### EG3 — Rastreabilidade de decisões e artefatos de IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | Prompt, modelo, dado e decisão estão catalogados; a trilha JSONL registra trace_id, risco, controles e SQL executado de forma sanitizada. |
| Justificativa | A rastreabilidade é persistente e auditável na v6, embora ainda não integrada a repositório corporativo de decisão institucional. |

**Média da dimensão EG: (3 + 3 + 4) / 3 = 3,33**

---

### 5.2 Dados e Infraestrutura

#### DI1 — Cobertura de catálogo e linhagem de dados e modelos

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A origem CSV, a base SQLite minimizada, os deployments e o catálogo de artefatos estão explicitados em código e documentação publicada. |
| Justificativa | Há catálogo funcional e rastreabilidade de origem para a solução v6, ainda sem ferramenta corporativa de metadados e linhagem completa. |

#### DI2 — Conformidade de proteção de dados e acessos

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | CPF é mascarado na base, matrícula é pseudonimizada, consultas por CPF bruto são bloqueadas e resultados com dado pessoal permanecem em síntese local. |
| Justificativa | Os controles de minimização avançaram, mas faltam autenticação corporativa, criptografia gerenciada e gestão formal de acessos para produção. |

#### DI3 — Disponibilidade da infraestrutura crítica de IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | O sistema opera em modo mock-controlado, possui fallback local e impede live sem aprovação formal de go-live. |
| Justificativa | Há resiliência técnica para validação, mas a infraestrutura corporativa Foundry, observabilidade e SLA ainda não estão provisionados. |

**Média da dimensão DI: (4 + 3 + 3) / 3 = 3,33**

---

### 5.3 Talento e Cultura

#### TC1 — Cobertura de papéis críticos de IA formalmente atribuídos

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | PAT e DPO estão designados provisoriamente no catálogo e a documentação publica a matriz MRO_RACI da solução. |
| Justificativa | Os papéis críticos já existem no desenho de governança, porém parte deles segue em caráter provisório e sem ato corporativo definitivo. |

#### TC2 — Capacitação aplicada em governança e operação de IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 2 |
| Nível | Em Desenvolvimento |
| Evidência | Há README, LEIAME, documentação executiva e manual operacional para a v6. |
| Justificativa | Existe material de referência, mas não há trilha formal de capacitação, certificação ou plano institucional de formação em IA. |

#### TC3 — Aderência à segregação entre ideação e produção

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A v6 diferencia legado, validação local e operação live, e o modo live depende de aprovação formal explícita. |
| Justificativa | A separação entre ideação, validação e produção está materializada no fluxo técnico, restando a institucionalização completa dos ambientes corporativos. |

**Média da dimensão TC: (3 + 2 + 4) / 3 = 3,00**

---

### 5.4 Desenvolvimento e Operação de IA (DevOps/MLOps)

#### DO1 — Cobertura de especificação antes de código

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A v6 possui catálogo de artefatos, regras de prompts, documentação executiva, plano de migração e contratos operacionais explícitos. |
| Justificativa | A solução passou a operar com especificação e governança documentadas antes da promoção a qualquer modo live. |

#### DO2 — Cobertura de testes e validações

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A solução executa 5 casos funcionais aprovados e 7 testes pytest cobrindo governança, SQL e prontidão. |
| Justificativa | Há validação automatizada consistente para a v6, embora sem cobertura completa de interface e integrações corporativas finais. |

#### DO3 — Cobertura de observabilidade obrigatória

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | A solução registra auditoria persistente em JSONL com trace_id, risco e controles aplicados em cada interação. |
| Justificativa | A observabilidade técnica existe no nível local, mas ainda não está integrada a dashboards, alertas e telemetria corporativa da Microsoft. |

#### DO4 — Tempo médio de resposta a incidentes (MTTR)

| Aspecto | Avaliação |
| --- | --- |
| Nota | 2 |
| Nível | Em Desenvolvimento |
| Evidência | Há rastreabilidade suficiente para investigação posterior, mas o projeto não possui processo formal de incidentes nem SLA operacional aprovado. |
| Justificativa | A base técnica para resposta a incidentes melhorou, porém a gestão formal de incidentes de IA ainda não foi implantada. |

**Média da dimensão DO: (4 + 4 + 3 + 2) / 4 = 3,25**

---

### 5.5 Ética, Transparência e Gestão de Risco

#### ER1 — Cobertura de avaliação ética e de risco algorítmico

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A documentação da v6 inclui riscos executivos, riscos algorítmicos, controles LGPD e restrições formais de uso administrativo. |
| Justificativa | A solução possui avaliação formal de riscos e controles, faltando apenas validação institucional contínua com auditoria independente. |

#### ER2 — Transparência ao usuário e ao afetado pela IA

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A interface informa modo de execução, revisão humana obrigatória, warnings de governança e deployment usado em cada resposta. |
| Justificativa | Há transparência operacional adequada para o usuário da v6, embora ainda não exista canal formal de contestação e comunicação ao titular. |

#### ER3 — Conformidade ética e regulatória após auditoria

| Aspecto | Avaliação |
| --- | --- |
| Nota | 3 |
| Nível | Otimizado |
| Evidência | Existe catálogo de governança, trilha auditável, documentação LGPD e readiness report com bloqueios explícitos. |
| Justificativa | A conformidade está documentada e verificável, mas ainda não passou por auditoria institucional independente nem homologação final. |

**Média da dimensão ER: (4 + 4 + 3) / 3 = 3,67**

---

### 5.6 Impacto Social e Valor

#### IV1 — Taxa de metas de valor atingidas

| Aspecto | Avaliação |
| --- | --- |
| Nota | 4 |
| Nível | Consolidado |
| Evidência | A v6 entrega base minimizada, governança ativa, avaliação automatizada, documentação consolidada e mitigação dos riscos executivos críticos. |
| Justificativa | O valor técnico e executivo da migração foi demonstrado, ainda sem métricas corporativas de eficiência em produção real. |

#### IV2 — Cobertura de acessibilidade e inclusão

| Aspecto | Avaliação |
| --- | --- |
| Nota | 2 |
| Nível | Em Desenvolvimento |
| Evidência | A solução usa interface web Streamlit e conteúdo textual claro, porém sem validação formal de acessibilidade e tecnologias assistivas. |
| Justificativa | Há acessibilidade básica do framework, mas não existe programa formal de acessibilidade ou testes específicos. |

#### IV3 — Confiança e satisfação do usuário

| Aspecto | Avaliação |
| --- | --- |
| Nota | 2 |
| Nível | Em Desenvolvimento |
| Evidência | A solução exibe revisões humanas obrigatórias e controles visíveis, mas não coleta pesquisa de satisfação nem feedback estruturado de operação. |
| Justificativa | A confiança operacional foi reforçada, porém ainda não há medição formal da percepção e satisfação dos usuários. |

**Média da dimensão IV: (4 + 2 + 2) / 3 = 2,67**

---

## 6. Consolidação dos Resultados

### 6.1 Notas por Dimensão

| Dimensão | Indicadores | Média | Peso |
| --- | --- | --- | --- |
| Estratégia e Governança de IA | EG1=3, EG2=3, EG3=4 | 3,33 | 20% |
| Dados e Infraestrutura | DI1=4, DI2=3, DI3=3 | 3,33 | 15% |
| Talento e Cultura | TC1=3, TC2=2, TC3=4 | 3,00 | 15% |
| Desenvolvimento e Operação de IA (DevOps/MLOps) | DO1=4, DO2=4, DO3=3, DO4=2 | 3,25 | 20% |
| Ética, Transparência e Gestão de Risco | ER1=4, ER2=4, ER3=3 | 3,67 | 20% |
| Impacto Social e Valor | IV1=4, IV2=2, IV3=2 | 2,67 | 10% |

### 6.2 Cálculo do Índice Geral de Maturidade

$$\text{Índice Geral} = \sum_{i=1}^{6} \text{Média}_i \times \text{Peso}_i$$

$$= (3,33 \times 0,2) + (3,33 \times 0,15) + (3,00 \times 0,15) + (3,25 \times 0,2) + (3,67 \times 0,2) + (2,67 \times 0,1)$$

$$= 0,666 + 0,499 + 0,45 + 0,65 + 0,734 + 0,267$$

$$= 3,27$$

### 6.3 Classificação

| Faixa | Nível | Resultado |
| --- | --- | --- |
| 1,0 a 1,8 | Nível 1 — Inicial | |
| acima de 1,8 a 2,6 | Nível 2 — Em Desenvolvimento | |
| **acima de 2,6 a 3,4** | **Nível 3 — Otimizado** | **← Conversa_Folha_Foundry: 3,27** |
| acima de 3,4 a 4,2 | Nível 4 — Consolidado | |
| acima de 4,2 a 5,0 | Nível 5 — Estabelecido | |

### 6.4 Diagrama de Maturidade

```mermaid
%%{init: {'theme': 'base'}}%%
pie title Notas por Dimensão (Média)
    "EG - Estratégia 3,33" : 3.33
    "DI - Dados 3,33" : 3.33
    "TC - Talento 3,00" : 3.0
    "DO - DevOps 3,25" : 3.25
    "ER - Ética 3,67" : 3.67
    "IV - Valor 2,67" : 2.67
```

---

## 7. Matriz MRO_RACI — Modelo de Responsabilidade Organizacional

### 7.1 Objetivo

A Matriz MRO_RACI formaliza os papéis e responsabilidades organizacionais do projeto Conversa_Folha_Foundry segundo o Modelo de Responsabilidade Organizacional (MRO), integrando-se ao padrão RACI (Responsible, Accountable, Consulted, Informed) do FACIN_IA.

### 7.2 Papéis Organizacionais

| Código | Papel | Descrição |
| --- | --- | --- |
| PAT | Patrocinador Executivo | Aprova escopo, garante recursos, responde institucionalmente |
| GPR | Gestor do Projeto | Coordena execução, monitora progresso, escala riscos |
| ARQ | Arquiteto de IA | Define e valida arquitetura, integrações e padrões |
| GOV | Analista de Governança | Avalia maturidade, conformidade regulatória, risco algorítmico |
| DEV | Desenvolvedor | Implementa código, gera documentação, executa testes |
| AUD | Auditor | Revisa aderência, valida critérios de aceite |
| DPO | Encarregado de Dados (DPO) | Garante conformidade LGPD, monitora tratamento de dados |
| USR | Usuário Final | Opera o sistema, fornece feedback, utiliza consultas |

### 7.3 Matriz de Responsabilidades

| Atividade / Entrega | PAT | GPR | ARQ | GOV | DEV | AUD | DPO | USR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Definição de escopo do projeto | A | R | C | I | I | I | I | I |
| Aprovação de política de IA | A | C | C | R | I | I | C | I |
| Especificação da arquitetura Foundry | I | A | R | I | C | I | I | I |
| Desenvolvimento do app.py | I | A | C | I | R | I | I | I |
| Desenvolvimento do create_db.py | I | A | C | I | R | I | I | I |
| Definição do schema SQL | I | A | R | I | C | I | C | I |
| Documentação do código | I | A | C | I | R | I | I | I |
| Manual de usuário | I | A | C | I | R | C | I | C |
| Avaliação de maturidade FACIN_IA | A | C | C | R | C | C | I | I |
| Avaliação de risco algorítmico | A | I | C | R | C | C | C | I |
| Conformidade LGPD | A | I | I | C | I | C | R | I |
| Resolução ANPD 19/2024 | A | I | I | C | I | C | R | I |
| Configuração de segredo e endpoint | I | I | I | I | R | I | I | I |
| Testes automatizados | I | A | C | I | R | C | I | I |
| Gestão de incidentes de IA | A | R | C | C | C | I | C | I |
| Monitoramento e observabilidade | I | R | C | C | C | I | I | I |
| Validação em homologação | I | A | C | I | R | C | I | R |
| Publicação documental (.md/.html/.pdf) | I | A | I | I | R | I | I | I |
| Aprovação de release | A | R | C | C | I | C | I | I |
| Treinamento de operadores | I | A | C | C | C | I | I | R |
| Pesquisa de satisfação | I | R | I | I | I | I | I | R |

### 7.4 Diagrama de Governança MRO

```mermaid
flowchart TB
    PAT[Patrocinador - PAT] --> GPR[Gestor do Projeto - GPR]
    GPR --> ARQ[Arquiteto de IA - ARQ]
    GPR --> GOV[Analista de Governança - GOV]
    GPR --> DEV[Desenvolvedor - DEV]
    GPR --> AUD[Auditor - AUD]
    GOV --> DPO[Encarregado de Dados - DPO]
    DEV --> USR[Usuário Final - USR]

    subgraph Governança
        PAT
        GPR
        GOV
        DPO
        AUD
    end

    subgraph Execução
        ARQ
        DEV
    end

    subgraph Operação
        USR
    end
```

### 7.5 Lacunas Identificadas no MRO

| Lacuna | Impacto | Recomendação |
| --- | --- | --- |
| PAT ainda provisório | Aprovação institucional depende de formalização | Publicar ato corporativo de patrocínio |
| DPO ainda provisório | Conformidade LGPD ainda sem ato definitivo | Formalizar encarregado para operação produtiva |
| AUD não ativado formalmente | Sem validação independente contínua | Programar auditoria de governança e homologação |
| USR sem canal formal de feedback | Sem métrica institucional de satisfação | Implementar pesquisa e trilha de feedback |
| Capacitação operacional não estruturada | Risco de dependência de indivíduos | Definir trilha de treinamento para operadores e governança |

---

## 8. Conformidade LGPD — Lei Geral de Proteção de Dados

### 8.1 Objetivo

Avaliar a conformidade do sistema Conversa_Folha_Foundry com a Lei 13.709/2018 (LGPD), identificando os tipos de dados pessoais tratados, as bases legais aplicáveis, os controles implementados e as lacunas que requerem ação.

### 8.2 Dados Pessoais Tratados pelo Sistema

| Dado | Categoria LGPD | Módulo que Utiliza | Tratamento |
| --- | --- | --- | --- |
| CPF mascarado | Dado pessoal | create_db.py, app.py, assistant_service.py | Mascarado na carga e bloqueado em formato bruto na interface |
| Nome | Dado pessoal | create_db.py, app.py, assistant_service.py | Mantido para consultas analíticas com revisão humana |
| Matrícula pseudonimizada | Dado pessoal | create_db.py, data_access.py | Hash de relacionamento entre tabelas |
| Órgão de lotação | Dado pessoal | create_db.py, app.py | Filtro e agregação de consulta |
| Cargo | Dado pessoal | create_db.py | Informação minimizada para a base v6 |
| Vencimentos | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |
| Descontos | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |
| Líquido | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |

*Dados de remuneração podem ser considerados sensíveis no contexto de administração pública.

### 8.3 Bases Legais Aplicáveis (Art. 7º LGPD)

| Base Legal | Artigo | Aplicabilidade |
| --- | --- | --- |
| Execução de políticas públicas | Art. 7º, III | **Aplicável** — gestão e análise de folha em contexto institucional |
| Cumprimento de obrigação legal | Art. 7º, II | **Aplicável** — tratamento vinculado à gestão administrativa e transparência |
| Legítimo interesse | Art. 7º, IX | Subsidiária — análise gerencial e apoio à decisão com revisão humana |

### 8.4 Princípios LGPD Avaliados (Art. 6º)

| Princípio | Artigo | Status | Avaliação |
| --- | --- | --- | --- |
| Finalidade | Art. 6º, I | ✅ Conforme | Finalidade descrita na documentação executiva e no catálogo |
| Adequação | Art. 6º, II | ✅ Conforme | Dados compatíveis com o objetivo analítico da solução v6 |
| Necessidade | Art. 6º, III | ✅ Conforme | CPF mascarado e matrícula pseudonimizada reduzem exposição direta |
| Livre acesso | Art. 6º, IV | ⚠️ Parcial | Ainda não há canal formal ao titular fora do contexto do projeto |
| Qualidade dos dados | Art. 6º, V | ⚠️ Parcial | Base mascarada e consistente, mas sem esteira corporativa de qualidade |
| Transparência | Art. 6º, VI | ⚠️ Parcial | Usuário do sistema recebe avisos; titular externo ainda não tem canal formal |
| Segurança | Art. 6º, VII | ⚠️ Parcial | Guardrails técnicos ativos, sem IAM corporativo e criptografia gerenciada final |
| Prevenção | Art. 6º, VIII | ✅ Conforme | Bloqueio de CPF bruto, sanitização e gating de live reduzem risco preventivamente |
| Não discriminação | Art. 6º, IX | ✅ Conforme | Consultas baseadas em dados administrativos objetivos |
| Responsabilização | Art. 6º, X | ⚠️ Parcial | Há PAT/DPO e trilha auditável, faltando institucionalização definitiva |

### 8.5 Direitos do Titular (Art. 18 LGPD)

| Direito | Aplicabilidade | Status |
| --- | --- | --- |
| Confirmação de tratamento | Aplicável | ⚠️ Parcial — documentada no catálogo, sem canal dedicado |
| Acesso aos dados | Aplicável | ⚠️ Via consulta controlada e revisão humana |
| Correção de dados | Aplicável | ❌ Não implementado na v6, que é somente leitura |
| Anonimização / bloqueio | Aplicável | ✅ CPF bruto bloqueado e base mascarada |
| Eliminação | Parcial | ⚠️ Possível na base de validação, sem fluxo institucional |
| Portabilidade | Aplicável | ⚠️ Possível tecnicamente, sem processo formal |
| Revogação de consentimento | Não se aplica | — Base legal não é consentimento |

### 8.6 Avaliação de Conformidade Consolidada

| Aspecto | Nota (1-5) | Status |
| --- | --- | --- |
| Base legal definida | 4 | ✅ Formalizada no catálogo e no documento executivo |
| Finalidade e adequação | 4 | ✅ Clara na solução e nos artefatos |
| Necessidade e minimização | 4 | ✅ CPF mascarado e matrícula pseudonimizada |
| Transparência ao titular | 2 | ⚠️ Parcial, ainda sem canal formal ao titular |
| Segurança técnica | 3 | ⚠️ Guardrails locais, sem IAM corporativo final |
| DPO / Encarregado | 3 | ⚠️ Designado provisoriamente |
| DPIA / RIPD | 3 | ⚠️ Avaliação documentada, aguardando formalização corporativa |
| Registro de atividades de tratamento | 3 | ⚠️ Catálogo e trilha existem, sem sistema corporativo dedicado |
| **Média** | **3,25** | **Otimizado** |

### 8.7 Risco LGPD: Envio de Dados a APIs Externas

**Risco crítico residual**: o uso de endpoint externo permanece condicionado a aprovação formal de go-live e à manutenção do bloqueio de identificadores diretos. Na v6, perguntas com CPF bruto são bloqueadas e resultados com dado pessoal permanecem em síntese local controlada.

| Aspecto | Estado |
| --- | --- |
| Cláusulas contratuais padrão | Dependem de contratação corporativa antes do go-live |
| Adequação do ambiente terceiro | Condicionada ao Azure AI Foundry corporativo aprovado |
| Consentimento específico do titular | Não se aplica à base legal escolhida |
| Recomendação | Manter anonimização, gating de live e aprovação formal para qualquer uso produtivo |

---

## 9. Conformidade com Resolução CD/ANPD Nº 19, de 23 de agosto de 2024

### 9.1 Contexto

A Resolução CD/ANPD Nº 19/2024 regulamenta a comunicação de incidente de segurança que possa acarretar risco ou dano relevante aos titulares de dados pessoais, nos termos do Art. 48 da LGPD.

### 9.2 Aplicabilidade ao Sistema

O Conversa_Folha_Foundry trata dados pessoais e financeiros de servidores em base minimizada. A ocorrência de incidente de segurança, especialmente em cenário de produção com integração externa, exigirá comunicação à ANPD conforme a Resolução.

### 9.3 Avaliação de Conformidade por Dispositivo

| Dispositivo | Requisito | Status | Recomendação |
| --- | --- | --- | --- |
| Art. 3º | Comunicar incidente à ANPD e ao titular em prazo razoável | ⚠️ Parcial | Formalizar procedimento institucional de comunicação |
| Art. 4º | Comunicação com natureza dos dados, titulares afetados, medidas | ⚠️ Parcial | Integrar catálogo e trilha a inventário formal de incidentes |
| Art. 5º | Prazo de 3 dias úteis para comunicação à ANPD | ❌ Sem SLA formal | Estabelecer SLA e responsável institucional |
| Art. 6º | Comunicação ao titular clara e acessível | ❌ Sem canal dedicado | Definir canal oficial de comunicação |
| Art. 7º | Registro de incidentes de segurança | ⚠️ Parcial | Aproveitar a trilha JSONL e criar registro corporativo de incidentes |
| Art. 8º | Medidas de contenção e remediação | ⚠️ Parcial | Formalizar playbook de contenção e resposta |
| Art. 10 | Avaliação de risco do incidente | ⚠️ Parcial | Publicar matriz institucional de impacto e resposta |

### 9.4 Matriz de Risco de Incidentes

| Cenário de Incidente | Probabilidade | Impacto | Risco | Controle Existente |
| --- | --- | --- | --- | --- |
| Exposição de CPF via API externa (Foundry live) | Baixa | Alto | Médio | Bloqueio de CPF bruto e síntese local para dado pessoal |
| Acesso não autorizado à interface Streamlit | Média | Alto | Alto | Sem autenticação corporativa na validação local |
| Injeção SQL via agente de IA | Baixa | Médio | Baixo | Validação SELECT e whitelist de tabelas |
| Vazamento de segredos de integração | Baixa | Médio | Baixo | Segredos fora do código e DefaultAzureCredential |
| Acesso indevido ao arquivo SQLite | Baixa | Médio | Baixo | Base mascarada e pseudonimizada para validação |

---

## 10. Avaliação de Risco Algorítmico

### 10.1 Objetivo

Avaliar os riscos específicos do uso de modelos de linguagem para geração de consultas SQL e respostas sobre dados de folha de pagamento de servidores públicos na solução v6.

### 10.2 Riscos Identificados

#### RA-01: Alucinação do LLM na geração de SQL

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Média |
| Impacto | Médio |
| Risco | Médio |
| Controle existente | Validação SELECT, schema conhecido e fallback local |
| Recomendação | Ampliar validação semântica por colunas autorizadas |

#### RA-02: Exposição indevida de dados pessoais

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa |
| Impacto | Alto |
| Risco | Médio |
| Controle existente | CPF mascarado, bloqueio de CPF bruto e síntese local |
| Recomendação | Adicionar autenticação corporativa antes do go-live |

#### RA-03: Viés na priorização de resposta

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa |
| Impacto | Baixo |
| Risco | Baixo |
| Controle existente | Fluxo único controlado e revisão humana |
| Recomendação | Monitorar qualidade por tipo de pergunta |

#### RA-04: Transferência de dados pessoais a APIs externas

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa residual |
| Impacto | Alto |
| Risco | Médio |
| Controle existente | Gating de live e uso local para consultas sensíveis |
| Recomendação | Liberar live apenas com endpoint corporativo aprovado |

#### RA-05: Prompt injection via mensagem do usuário

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Média |
| Impacto | Médio |
| Risco | Médio |
| Controle existente | Sanitização, bloqueios e validação SQL |
| Recomendação | Adicionar regras semânticas adicionais para entradas maliciosas |

#### RA-06: Inconsistência entre respostas

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa |
| Impacto | Baixo |
| Risco | Baixo |
| Controle existente | Execução predominantemente local controlada |
| Recomendação | Criar critérios de qualidade para homologação |

#### RA-07: Dependência de infraestrutura externa

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Média |
| Impacto | Alto |
| Risco | Médio |
| Controle existente | Modo mock-controlado e fallback local |
| Recomendação | Provisionar Foundry corporativo com observabilidade |

#### RA-08: Custo não controlado de APIs

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa |
| Impacto | Médio |
| Risco | Baixo |
| Controle existente | Modo live bloqueado por padrão |
| Recomendação | Definir quotas e orçamento quando houver go-live |

#### RA-09: Falta de auditoria de consultas

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Baixa |
| Impacto | Médio |
| Risco | Baixo |
| Controle existente | Audit log persistente com trace_id e SQL |
| Recomendação | Integrar a trilha a repositório corporativo |

#### RA-10: Limitação de contexto do agente

| Aspecto | Avaliação |
| --- | --- |
| Probabilidade | Média |
| Impacto | Baixo |
| Risco | Baixo |
| Controle existente | Prompt restritivo, schema explícito e fallback local |
| Recomendação | Aprimorar prompts com casos de homologação |

### 10.3 Consolidação de Riscos Algorítmicos

| Risco | Prob. | Impacto | Nível | Ação Prioritária |
| --- | --- | --- | --- | --- |
| RA-01: Alucinação do LLM na geração de SQL | Média | Médio | Médio | Ampliar validação semântica por colunas autorizadas |
| RA-02: Exposição indevida de dados pessoais | Baixa | Alto | Médio | Adicionar autenticação corporativa antes do go-live |
| RA-03: Viés na priorização de resposta | Baixa | Baixo | Baixo | Monitorar qualidade por tipo de pergunta |
| RA-04: Transferência de dados pessoais a APIs externas | Baixa residual | Alto | Médio | Liberar live apenas com endpoint corporativo aprovado |
| RA-05: Prompt injection via mensagem do usuário | Média | Médio | Médio | Adicionar regras semânticas adicionais para entradas maliciosas |
| RA-06: Inconsistência entre respostas | Baixa | Baixo | Baixo | Criar critérios de qualidade para homologação |
| RA-07: Dependência de infraestrutura externa | Média | Alto | Médio | Provisionar Foundry corporativo com observabilidade |
| RA-08: Custo não controlado de APIs | Baixa | Médio | Baixo | Definir quotas e orçamento quando houver go-live |
| RA-09: Falta de auditoria de consultas | Baixa | Médio | Baixo | Integrar a trilha a repositório corporativo |
| RA-10: Limitação de contexto do agente | Média | Baixo | Baixo | Aprimorar prompts com casos de homologação |

---

## 11. Plano de Adequação — Roadmap de Melhoria

### 11.1 Fase 1 — Ações Imediatas (Curto Prazo)

| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |
| --- | --- | --- | --- |
| Formalizar PAT, DPO e AUD em ato institucional | GPR/PAT | EG2, LGPD, ER3 | Documento oficial de designação |
| Implementar autenticação corporativa na interface | DEV/ARQ | Incidentes, LGPD | Login obrigatório e perfis de acesso |
| Publicar RIPD/DPIA formal da solução | GOV/DPO | LGPD, ER1 | Relatório de impacto publicado |
| Formalizar processo de incidentes conforme ANPD 19/2024 | GPR/GOV/DPO | Art. 3º a Art. 10 | Playbook e SLA documentados |

### 11.2 Fase 2 — Estruturação (Médio Prazo)

| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |
| --- | --- | --- | --- |
| Integrar telemetria e alertas corporativos | DEV/ARQ | DI3, DO3 | Dashboard e alertas operacionais |
| Integrar Microsoft Entra ID e perfis institucionais | ARQ/DEV | LGPD, acesso indevido | Controle de identidade centralizado |
| Programar auditoria independente de governança | AUD/GOV | ER3 | Relatório de auditoria formal |
| Implementar canal estruturado de feedback do usuário | GPR/USR | IV3 | Pesquisa e relatório de satisfação |

### 11.3 Fase 3 — Consolidação (Longo Prazo)

| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |
| --- | --- | --- | --- |
| Provisionar Azure AI Foundry corporativo para go-live | ARQ/DEV | RA-04, DI3 | Endpoint aprovado e homologado |
| Formalizar política institucional de IA | PAT/GOV | EG1 | Documento normativo aprovado |
| Consolidar trilha de capacitação operacional | GPR/GOV | TC2 | Plano formativo e evidências de treinamento |
| Estabelecer métricas permanentes de valor e satisfação | GPR/USR | IV1, IV3 | Painel de valor em operação |

---

## 12. Observações Finais

1. O sistema Conversa_Folha_Foundry está no **Nível 3 — Otimizado** de maturidade de governança de IA, compatível com seu estágio de validação governada e preparação para futura produção.
2. O risco residual mais crítico deixou de ser a exposição direta de CPF e passou a ser a promoção para produção sem autenticação corporativa, SLA de incidentes e homologação institucional completa.
3. O controle técnico mais relevante da v6 é a combinação de mascaramento, bloqueio de CPF bruto, síntese local para dado pessoal e auditoria sanitizada persistente.
4. A evolução para o Nível 4 requer, minimamente, formalização definitiva dos papéis, autenticação corporativa, processo ANPD de incidentes e telemetria institucional.
5. A solução não deve operar em modo live com dados reais sem as ações da Fase 1 e sem aprovação formal de go-live.
6. A documentação FACIN_IA gerada nesta trilha constitui a base auditável para a evolução futura da governança da solução.
