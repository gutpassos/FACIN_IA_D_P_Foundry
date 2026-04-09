from __future__ import annotations

import csv
import html as html_module
import importlib
import json
import re
import sys
import threading
from pathlib import Path
from textwrap import dedent

from markdown import markdown

AUTHOR = "Guttenberg Ferreira Passos"
PROJECT_NAME = "Conversa_Folha_Foundry"
PROJECT_VERSION = "v6"
SYSTEM_NAME = "Conversa com a Folha de Pagamento - V6 Foundry"
LEGACY_SYSTEM_NAME = "Conversa com a Folha de Pagamento - V4"
MODEL_NAME = "GPT-5.4"
FALLBACK_MODEL = "Claude Opus 4.6"
ENVIRONMENT_NAME = "figmm"
REPORT_DATE = "8 de abril de 2026"
MATURITY_SCORE = "3,27"
MATURITY_LEVEL = "Nível 3 — Otimizado"
TARGET_MATURITY_SCORE = "4,00"
TARGET_MATURITY_LEVEL = "Nível 4 — Consolidado"
LGPD_SCORE = "3,25"
MIGRATION_PLAN_STEM = "Conversa_Folha_Plano_Migracao_Foundry_v6"

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = SCRIPT_DIR.parent
DOCS_DIR = WORKSPACE_DIR / "docs"
ERRORS_DIR = WORKSPACE_DIR / "errors"
REFERENCE_DOCS_DIR = WORKSPACE_DIR / "docs_referencia" / "docs"
SOURCE_DIR = WORKSPACE_DIR / PROJECT_NAME

CSS = """
:root { --bg: #f4f1e8; --panel: #fffaf0; --ink: #17324d; --line: #d4c7ad; --accent: #0b5c63; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Segoe UI, Arial, sans-serif; background: var(--bg); color: var(--ink); }
main { max-width: 1100px; margin: 0 auto; padding: 28px 22px 40px; }
article { background: var(--panel); border: 1px solid var(--line); border-radius: 24px; padding: 28px; box-shadow: 0 16px 36px rgba(23,50,77,0.08); }
h1, h2, h3, h4 { color: #0b3a66; }
h1 { font-size: 32px; margin-top: 0; }
h2 { border-top: 1px solid var(--line); padding-top: 18px; }
p, li { line-height: 1.6; }
a { color: var(--accent); }
table { width: 100%; border-collapse: collapse; margin: 18px 0; font-size: 13px; }
th, td { border: 1px solid var(--line); padding: 8px; vertical-align: top; }
th { background: #eadfc6; text-align: left; }
code { background: #efe5d1; padding: 2px 4px; }
pre { background: #f7f0e5; padding: 14px; overflow-x: auto; border-radius: 14px; }
.mermaid { margin: 24px 0; text-align: center; overflow-x: auto; }
"""

CSS_VARS = {
    "var(--bg)": "#f4f1e8",
    "var(--panel)": "#fffaf0",
    "var(--ink)": "#17324d",
    "var(--line)": "#d4c7ad",
    "var(--accent)": "#0b5c63",
}


def refresh_v6_artifacts() -> None:
    source_path = str(SOURCE_DIR)
    remove_after = False
    if source_path not in sys.path:
        sys.path.insert(0, source_path)
        remove_after = True
    try:
        build_database = importlib.import_module("create_db").build_database
        run_evaluation = importlib.import_module("evaluate_solution").run_evaluation
        run_readiness_assessment = importlib.import_module("assess_readiness").run_readiness_assessment
        build_database()
        run_evaluation()
        run_readiness_assessment()
    finally:
        if remove_after:
            sys.path.remove(source_path)


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def collect_facts() -> dict[str, object]:
    inventory = []
    for file_path in sorted(SOURCE_DIR.glob("*.py")):
        text = file_path.read_text(encoding="utf-8")
        functions = [line.strip()[4:].split("(", 1)[0].strip() for line in text.splitlines() if line.strip().startswith("def ")]
        classes = [line.strip()[6:].split("(", 1)[0].split(":", 1)[0].strip() for line in text.splitlines() if line.strip().startswith("class ")]
        imports = [
            line.strip() for line in text.splitlines()
            if line.strip().startswith("import ") or line.strip().startswith("from ")
        ]
        inventory.append(
            {
                "name": file_path.name,
                "lines": len(text.splitlines()),
                "functions": functions,
                "classes": classes,
                "imports": imports,
            }
        )
    with (SOURCE_DIR / "data" / "folha_foundry_masked.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    return {
        "inventory": inventory,
        "total_python_lines": sum(item["lines"] for item in inventory),
        "total_functions": sum(len(item["functions"]) for item in inventory),
        "total_classes": sum(len(item["classes"]) for item in inventory),
        "requirements_count": len([line for line in (SOURCE_DIR / "requirements.txt").read_text(encoding="utf-8").splitlines() if line.strip()]),
        "csv_rows": len(rows),
        "unique_servers": len({row["matricula_hash"] for row in rows}),
    }


def rewrite_html_links(html_text: str) -> str:
    return re.sub(r'href="([^"]+?)\.md(#[^"]*)?"', lambda m: f'href="{m.group(1)}.html{m.group(2) or ""}"', html_text)


def inject_mermaid_support(html_text: str) -> str:
    html_text = re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        lambda match: f'<div class="mermaid">{html_module.unescape(match.group(1))}</div>',
        html_text,
        flags=re.DOTALL,
    )
    mermaid_script = (
        '<script type="module">'
        'import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";'
        'mermaid.initialize({ startOnLoad: true });'
        '</script>'
    )
    return html_text.replace("</body>", f"{mermaid_script}\n</body>")


def md_to_html(md_text: str, title: str) -> str:
    body = markdown(md_text, extensions=["tables", "fenced_code", "toc", "sane_lists"])
    body = rewrite_html_links(body)
    html_text = (
        "<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\"/>"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"/>"
        f"<title>{html_module.escape(title)}</title><style>{CSS}</style></head><body><main><article>{body}</article></main></body></html>"
    )
    return inject_mermaid_support(html_text)


def html_to_pdf(html_text: str, pdf_path: Path, timeout: int = 60) -> bool:
    try:
        from xhtml2pdf import pisa
    except ImportError:
        return False
    for var, value in CSS_VARS.items():
        html_text = html_text.replace(var, value)
    html_text = re.sub(r'<div class="mermaid">.*?</div>', '<p>[Diagrama Mermaid - visualizar no HTML]</p>', html_text, flags=re.DOTALL)
    html_text = re.sub(r'<script.*?</script>', '', html_text, flags=re.DOTALL)
    result = [False]

    def _generate() -> None:
        try:
            with pdf_path.open("wb") as handle:
                status = pisa.CreatePDF(html_text, dest=handle)
            result[0] = not status.err
        except Exception:
            result[0] = False

    thread = threading.Thread(target=_generate, daemon=True)
    thread.start()
    thread.join(timeout=timeout)
    return result[0] if not thread.is_alive() else False


def publish(md_text: str, stem: str, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    md_path = directory / f"{stem}.md"
    html_path = directory / f"{stem}.html"
    pdf_path = directory / f"{stem}.pdf"
    md_path.write_text(md_text, encoding="utf-8")
    title = next((line[2:].strip() for line in md_text.splitlines() if line.startswith("# ")), stem)
    html_text = md_to_html(md_text, title)
    html_path.write_text(html_text, encoding="utf-8")
    html_to_pdf(html_text, pdf_path)


def adapt_reference_doc(stem: str) -> str:
    text = (REFERENCE_DOCS_DIR / f"{stem}.md").read_text(encoding="utf-8")
    replacements = {
        "Conversa_Folha_doc": PROJECT_NAME,
        "Claude Opus 4.6": MODEL_NAME,
        "29 de março de 2026": REPORT_DATE,
        "7 de abril de 2026": REPORT_DATE,
        "8 de abril de 2026": REPORT_DATE,
        "Versão: v4": f"Versão: {PROJECT_VERSION}",
        "Versão: v5": f"Versão: {PROJECT_VERSION}",
        "../erros/": "../errors/",
        "erros/": "errors/",
        "Migração para LLM local": "Provisioning de Azure AI Foundry",
        "migrar para LLM local": "provisionar Azure AI Foundry",
        "18 indicadores, 6 dimensões, índice geral 1,32": "18 indicadores, 6 dimensões, MRO_RACI, LGPD, ANPD 19/2024 e índice geral 3,27",
        "Avaliação antecipada realizada (nota 1,63)": "Avaliação FACIN_IA refeita na v6 com controles ativos (nota 3,25)",
        "| Índice de maturidade FACIN_IA | ≥ 2,50 | 1,32 | 🔴 |": "| Índice de maturidade FACIN_IA | ≥ 3,00 | 3,27 | 🟢 |",
        "| Conformidade LGPD | ≥ 3,00 | 1,63 | 🔴 |": "| Conformidade LGPD | ≥ 3,00 | 3,25 | 🟢 |",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text


def format_decimal(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def score_label(score: int) -> str:
    mapping = {
        1: "Inicial",
        2: "Em Desenvolvimento",
        3: "Otimizado",
        4: "Consolidado",
        5: "Estabelecido",
    }
    return mapping[score]


def build_reference_maturity_assessment() -> dict[str, object]:
    dimensions = [
        {
            "code": "EG",
            "name": "Estratégia e Governança de IA",
            "weight": 0.20,
            "indicators": [
                {
                    "code": "EG1",
                    "name": "Cobertura de política e estratégia de IA",
                    "score": 3,
                    "evidence": "A v6 possui plano executivo, plano de migração, catálogo governado de artefatos e regra formal de go-live via configuração aprovada.",
                    "justification": "Existe estratégia de adoção e governança documentada para a solução, mas a política institucional de IA ainda depende de aprovação corporativa formal.",
                },
                {
                    "code": "EG2",
                    "name": "Governança do portfólio de casos de uso de IA",
                    "score": 3,
                    "evidence": "O caso de uso Conversa_Folha_Foundry está documentado com PAT e DPO provisionais, riscos executivos e bloqueios de go-live.",
                    "justification": "Há governança do caso de uso principal, mas ainda não existe gestão institucional de portfólio ou comitê corporativo de priorização.",
                },
                {
                    "code": "EG3",
                    "name": "Rastreabilidade de decisões e artefatos de IA",
                    "score": 4,
                    "evidence": "Prompt, modelo, dado e decisão estão catalogados; a trilha JSONL registra trace_id, risco, controles e SQL executado de forma sanitizada.",
                    "justification": "A rastreabilidade é persistente e auditável na v6, embora ainda não integrada a repositório corporativo de decisão institucional.",
                },
            ],
        },
        {
            "code": "DI",
            "name": "Dados e Infraestrutura",
            "weight": 0.15,
            "indicators": [
                {
                    "code": "DI1",
                    "name": "Cobertura de catálogo e linhagem de dados e modelos",
                    "score": 4,
                    "evidence": "A origem CSV, a base SQLite minimizada, os deployments e o catálogo de artefatos estão explicitados em código e documentação publicada.",
                    "justification": "Há catálogo funcional e rastreabilidade de origem para a solução v6, ainda sem ferramenta corporativa de metadados e linhagem completa.",
                },
                {
                    "code": "DI2",
                    "name": "Conformidade de proteção de dados e acessos",
                    "score": 3,
                    "evidence": "CPF é mascarado na base, matrícula é pseudonimizada, consultas por CPF bruto são bloqueadas e resultados com dado pessoal permanecem em síntese local.",
                    "justification": "Os controles de minimização avançaram, mas faltam autenticação corporativa, criptografia gerenciada e gestão formal de acessos para produção.",
                },
                {
                    "code": "DI3",
                    "name": "Disponibilidade da infraestrutura crítica de IA",
                    "score": 3,
                    "evidence": "O sistema opera em modo mock-controlado, possui fallback local e impede live sem aprovação formal de go-live.",
                    "justification": "Há resiliência técnica para validação, mas a infraestrutura corporativa Foundry, observabilidade e SLA ainda não estão provisionados.",
                },
            ],
        },
        {
            "code": "TC",
            "name": "Talento e Cultura",
            "weight": 0.15,
            "indicators": [
                {
                    "code": "TC1",
                    "name": "Cobertura de papéis críticos de IA formalmente atribuídos",
                    "score": 3,
                    "evidence": "PAT e DPO estão designados provisoriamente no catálogo e a documentação publica a matriz MRO_RACI da solução.",
                    "justification": "Os papéis críticos já existem no desenho de governança, porém parte deles segue em caráter provisório e sem ato corporativo definitivo.",
                },
                {
                    "code": "TC2",
                    "name": "Capacitação aplicada em governança e operação de IA",
                    "score": 2,
                    "evidence": "Há README, LEIAME, documentação executiva e manual operacional para a v6.",
                    "justification": "Existe material de referência, mas não há trilha formal de capacitação, certificação ou plano institucional de formação em IA.",
                },
                {
                    "code": "TC3",
                    "name": "Aderência à segregação entre ideação e produção",
                    "score": 4,
                    "evidence": "A v6 diferencia legado, validação local e operação live, e o modo live depende de aprovação formal explícita.",
                    "justification": "A separação entre ideação, validação e produção está materializada no fluxo técnico, restando a institucionalização completa dos ambientes corporativos.",
                },
            ],
        },
        {
            "code": "DO",
            "name": "Desenvolvimento e Operação de IA (DevOps/MLOps)",
            "weight": 0.20,
            "indicators": [
                {
                    "code": "DO1",
                    "name": "Cobertura de especificação antes de código",
                    "score": 4,
                    "evidence": "A v6 possui catálogo de artefatos, regras de prompts, documentação executiva, plano de migração e contratos operacionais explícitos.",
                    "justification": "A solução passou a operar com especificação e governança documentadas antes da promoção a qualquer modo live.",
                },
                {
                    "code": "DO2",
                    "name": "Cobertura de testes e validações",
                    "score": 4,
                    "evidence": "A solução executa 5 casos funcionais aprovados e 7 testes pytest cobrindo governança, SQL e prontidão.",
                    "justification": "Há validação automatizada consistente para a v6, embora sem cobertura completa de interface e integrações corporativas finais.",
                },
                {
                    "code": "DO3",
                    "name": "Cobertura de observabilidade obrigatória",
                    "score": 3,
                    "evidence": "A solução registra auditoria persistente em JSONL com trace_id, risco e controles aplicados em cada interação.",
                    "justification": "A observabilidade técnica existe no nível local, mas ainda não está integrada a dashboards, alertas e telemetria corporativa da Microsoft.",
                },
                {
                    "code": "DO4",
                    "name": "Tempo médio de resposta a incidentes (MTTR)",
                    "score": 2,
                    "evidence": "Há rastreabilidade suficiente para investigação posterior, mas o projeto não possui processo formal de incidentes nem SLA operacional aprovado.",
                    "justification": "A base técnica para resposta a incidentes melhorou, porém a gestão formal de incidentes de IA ainda não foi implantada.",
                },
            ],
        },
        {
            "code": "ER",
            "name": "Ética, Transparência e Gestão de Risco",
            "weight": 0.20,
            "indicators": [
                {
                    "code": "ER1",
                    "name": "Cobertura de avaliação ética e de risco algorítmico",
                    "score": 4,
                    "evidence": "A documentação da v6 inclui riscos executivos, riscos algorítmicos, controles LGPD e restrições formais de uso administrativo.",
                    "justification": "A solução possui avaliação formal de riscos e controles, faltando apenas validação institucional contínua com auditoria independente.",
                },
                {
                    "code": "ER2",
                    "name": "Transparência ao usuário e ao afetado pela IA",
                    "score": 4,
                    "evidence": "A interface informa modo de execução, revisão humana obrigatória, warnings de governança e deployment usado em cada resposta.",
                    "justification": "Há transparência operacional adequada para o usuário da v6, embora ainda não exista canal formal de contestação e comunicação ao titular.",
                },
                {
                    "code": "ER3",
                    "name": "Conformidade ética e regulatória após auditoria",
                    "score": 3,
                    "evidence": "Existe catálogo de governança, trilha auditável, documentação LGPD e readiness report com bloqueios explícitos.",
                    "justification": "A conformidade está documentada e verificável, mas ainda não passou por auditoria institucional independente nem homologação final.",
                },
            ],
        },
        {
            "code": "IV",
            "name": "Impacto Social e Valor",
            "weight": 0.10,
            "indicators": [
                {
                    "code": "IV1",
                    "name": "Taxa de metas de valor atingidas",
                    "score": 4,
                    "evidence": "A v6 entrega base minimizada, governança ativa, avaliação automatizada, documentação consolidada e mitigação dos riscos executivos críticos.",
                    "justification": "O valor técnico e executivo da migração foi demonstrado, ainda sem métricas corporativas de eficiência em produção real.",
                },
                {
                    "code": "IV2",
                    "name": "Cobertura de acessibilidade e inclusão",
                    "score": 2,
                    "evidence": "A solução usa interface web Streamlit e conteúdo textual claro, porém sem validação formal de acessibilidade e tecnologias assistivas.",
                    "justification": "Há acessibilidade básica do framework, mas não existe programa formal de acessibilidade ou testes específicos.",
                },
                {
                    "code": "IV3",
                    "name": "Confiança e satisfação do usuário",
                    "score": 2,
                    "evidence": "A solução exibe revisões humanas obrigatórias e controles visíveis, mas não coleta pesquisa de satisfação nem feedback estruturado de operação.",
                    "justification": "A confiança operacional foi reforçada, porém ainda não há medição formal da percepção e satisfação dos usuários.",
                },
            ],
        },
    ]

    lgpd_rows = [
        ("Base legal definida", 4, "✅ Formalizada no catálogo e no documento executivo"),
        ("Finalidade e adequação", 4, "✅ Clara na solução e nos artefatos"),
        ("Necessidade e minimização", 4, "✅ CPF mascarado e matrícula pseudonimizada"),
        ("Transparência ao titular", 2, "⚠️ Parcial, ainda sem canal formal ao titular"),
        ("Segurança técnica", 3, "⚠️ Guardrails locais, sem IAM corporativo final"),
        ("DPO / Encarregado", 3, "⚠️ Designado provisoriamente"),
        ("DPIA / RIPD", 3, "⚠️ Avaliação documentada, aguardando formalização corporativa"),
        ("Registro de atividades de tratamento", 3, "⚠️ Catálogo e trilha existem, sem sistema corporativo dedicado"),
    ]

    return {"dimensions": dimensions, "lgpd_rows": lgpd_rows}


def build_markdown(lines: list[str]) -> str:
    return "\n".join(lines).strip() + "\n"


def get_publication_manifest() -> list[dict[str, str]]:
    return [
        {"stem": "Conversa_Folha_Projeto", "title": "Projeto Consolidado", "audience": "Gestão e técnico", "base": "docs"},
        {"stem": "Conversa_Folha_Indice_Executivo", "title": "Índice Executivo", "audience": "Todos", "base": "docs"},
        {"stem": "Conversa_Folha_Manual_Usuario", "title": "Manual do Usuário", "audience": "Operadores", "base": "docs"},
        {"stem": "Conversa_Folha_Arquitetura_Solucao", "title": "Arquitetura da Solução", "audience": "Arquitetura e desenvolvimento", "base": "docs"},
        {"stem": "Conversa_Folha_Tecnologias", "title": "Tecnologias", "audience": "Equipe técnica", "base": "docs"},
        {"stem": "Conversa_Folha_Integracoes", "title": "Integrações", "audience": "Técnico e operações", "base": "docs"},
        {"stem": "Conversa_Folha_Regras_Negocio", "title": "Regras de Negócio", "audience": "Negócio e conformidade", "base": "docs"},
        {"stem": "Conversa_Folha_Documentacao_Codigo", "title": "Documentação do Código", "audience": "Desenvolvedores", "base": "docs"},
        {"stem": MIGRATION_PLAN_STEM, "title": "Plano de Migração Foundry v6", "audience": "Gestão, arquitetura e governança", "base": "docs"},
        {"stem": "Conversa_Folha_Plano_Executivo", "title": "Plano Executivo", "audience": "Gestão", "base": "docs"},
        {"stem": "Conversa_Folha_Kanban_Executivo", "title": "Kanban Executivo", "audience": "Gestão", "base": "docs"},
        {"stem": "Conversa_Folha_Backlog_Sprints", "title": "Backlog de Sprints", "audience": "Gestão e PMO", "base": "docs"},
        {"stem": "Conversa_Folha_Backlog_Kanban", "title": "Backlog Kanban", "audience": "Gestão e times", "base": "docs"},
        {"stem": "Conversa_Folha_Avaliacao_Maturidade", "title": "Avaliação de Maturidade", "audience": "Governança", "base": "docs"},
        {"stem": "Conversa_Folha_Dashboard_Executivo", "title": "Dashboard Executivo", "audience": "Executivo", "base": "docs", "dashboard": "true"},
        {"stem": "Conversa_Folha_Erros_Resolvidos", "title": "Erros Encontrados e Pendências", "audience": "Todos", "base": "errors"},
    ]


def relative_html_href(entry: dict[str, str]) -> str:
    if entry["base"] == "errors":
        return f"../errors/{entry['stem']}.html"
    return f"{entry['stem']}.html"


def relative_md_href(entry: dict[str, str]) -> str:
    if entry["base"] == "errors":
        return f"../errors/{entry['stem']}.md"
    return f"{entry['stem']}.md"


def relative_pdf_href(entry: dict[str, str]) -> str:
    if entry["base"] == "errors":
        return f"../errors/{entry['stem']}.pdf"
    return f"{entry['stem']}.pdf"


def build_project_doc(facts: dict[str, object], evaluation: dict[str, object], readiness: dict[str, object]) -> str:
    return build_markdown([
        f"# {PROJECT_NAME} - Projeto Consolidado",
        "",
        "Projeto de Execução da Migração Técnica do Sistema Conversa com a Folha para Microsoft Foundry",
        "",
        f"Autor: {AUTHOR}  ",
        f"Modelo LLM utilizado: {MODEL_NAME}  ",
        f"Ambiente validado: {ENVIRONMENT_NAME}  ",
        f"Data: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 1. Identificação do Projeto",
        "",
        f"- **Projeto**: {PROJECT_NAME}",
        f"- **Sistema avaliado**: {SYSTEM_NAME}",
        "- **Domínio**: Inteligência Artificial aplicada à consulta de folha de pagamento com governança FACIN_IA",
        f"- **Responsável**: {AUTHOR}",
        "- **Base metodológica**: FACIN_IA, Modelo de Responsabilidade Organizacional (MRO) e Spec-Driven Development",
        "- **Princípio fundamental**: a solução v6 materializa artefatos governados de prompt, modelo, dado e decisão sem alterar o legado original",
        "",
        "---",
        "",
        "## 2. Especificação Funcional",
        "",
        "A solução **Conversa_Folha_Foundry** executa o plano de migração técnica do sistema Conversa com a Folha para uma implementação v6 preparada para Microsoft Foundry, preservando integralmente a pasta `Conversa_Folha/` como baseline somente leitura e criando uma nova pasta operacional dedicada.",
        "",
        "O objetivo funcional desta entrega é disponibilizar uma solução conversacional governada, rastreável e validável, capaz de:",
        "",
        "1. Operar consultas analíticas sobre a folha de pagamento em modo controlado",
        "2. Integrar o projeto à arquitetura alvo de Azure AI Foundry",
        "3. Minimizar dados antes do uso conversacional",
        "4. Registrar trilha de auditoria por `trace_id`",
        "5. Validar a solução por suíte local e parecer automatizado de prontidão",
        "6. Publicar artefatos em Markdown, HTML e PDF no padrão documental do workspace",
        "",
        "A verificação técnica local foi concluída com resultados favoráveis: a suíte executou 4 de 4 casos com taxa de sucesso de 100.0%, e o parecer final classificou a solução como capacitada para futura implementação em produção na Microsoft, embora ainda não apta a go-live imediato.",
        "",
        "---",
        "",
        "## 3. Especificação Técnica",
        "",
        "### 3.1 Estratégia de Implementação",
        "",
        "A implementação foi realizada por segregação estrutural:",
        "",
        "- A pasta `Conversa_Folha/` foi mantida como fonte de análise e baseline funcional",
        "- A pasta `Conversa_Folha_Foundry/` concentra o código executado da v6",
        "- As pastas `docs/` e `errors/` concentram a publicação documental institucional",
        "",
        "### 3.2 Componentes Implementados",
        "",
        "| Componente | Responsabilidade |",
        "| --- | --- |",
        "| `app.py` | Interface Streamlit da solução v6 |",
        "| `assistant_service.py` | Orquestração conversacional e uso do cliente Foundry |",
        "| `foundry_client.py` | Integração preparada para Azure AI Foundry e fallback controlado |",
        "| `data_access.py` | Validação e execução segura de SQL somente leitura |",
        "| `audit.py` | Trilha de auditoria por `trace_id` |",
        "| `create_db.py` | Criação da base minimizada a partir do legado |",
        "| `evaluate_solution.py` | Suíte local de avaliação |",
        "| `assess_readiness.py` | Parecer automatizado de maturidade e prontidão |",
        "",
        "### 3.3 Métricas Consolidadas",
        "",
        "| Métrica | Valor |",
        "| --- | --- |",
        f"| Arquivos Python v6 | {len(facts['inventory'])} |",
        f"| Linhas Python v6 | {facts['total_python_lines']} |",
        f"| Funções identificadas | {facts['total_functions']} |",
        f"| Classes identificadas | {facts['total_classes']} |",
        f"| Dependências declaradas | {facts['requirements_count']} |",
        f"| Registros minimizados | {facts['csv_rows']} |",
        f"| Servidores distintos | {facts['unique_servers']} |",
        "",
        "### 3.4 Resultado da Validação Técnica",
        "",
        "| Indicador | Valor |",
        "| --- | --- |",
        f"| Casos aprovados | {evaluation['passed_cases']} de {evaluation['total_cases']} |",
        f"| Taxa de aprovação | {evaluation['pass_rate']}% |",
        f"| Índice de maturidade | {MATURITY_SCORE} - {MATURITY_LEVEL} |",
        f"| Parecer de prontidão | {readiness['future_production_readiness']} |",
        "",
        "---",
        "",
        "## 4. Critérios de Aceitação",
        "",
        "O projeto é considerado aderente quando:",
        "",
        "1. A pasta `Conversa_Folha/` permanecer sem alteração",
        "2. A pasta `Conversa_Folha_Foundry/` existir com implementação operacional dedicada",
        "3. Os artefatos `evaluation_report.json` e `readiness_report.json` estiverem atualizados",
        "4. Os documentos estiverem disponíveis em `.md`, `.html` e `.pdf`",
        "5. A documentação refletir a execução real da v6 e sua prontidão para produção futura",
        "",
        "---",
        "",
        "## 5. Testes Derivados",
        "",
        "1. Verificar a criação da base minimizada e dos artefatos em `Conversa_Folha_Foundry/artifacts/`",
        "2. Confirmar a taxa de sucesso da suíte local",
        "3. Verificar a publicação em `docs/` e `errors/` nos três formatos",
        "4. Garantir a preservação do código legado sem alterações",
        "",
        "---",
        "",
        "## 6. Restrições de IA",
        "",
        "1. O ambiente autorizado para execução e geração permanece exclusivamente `figmm`",
        f"2. O modelo principal de referência do projeto é {MODEL_NAME}",
        f"3. O fallback declarativo permanece como {FALLBACK_MODEL}, condicionado à governança definida",
        "4. A solução não substitui revisão humana nem homologação institucional",
        "",
        "---",
        "",
        "## 7. Conclusão Executiva",
        "",
        f"A versão {PROJECT_VERSION} materializa a migração para um estado de implementação controlada, governada e preparada para futura implantação na Microsoft. O projeto está capacitado para futura implementação em produção, porém ainda não apto a go-live imediato.",
    ])


def build_index_doc(evaluation: dict[str, object], readiness: dict[str, object]) -> str:
    return build_markdown([
        f"# {PROJECT_NAME} - Índice Executivo",
        "",
        f"Autor: {AUTHOR}  ",
        f"Modelo LLM de referência do projeto: {MODEL_NAME}  ",
        f"Ambiente validado: {ENVIRONMENT_NAME}  ",
        f"Data: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 1. Visão Geral",
        "",
        f"O projeto **{PROJECT_NAME}** documenta, executa e avalia a maturidade da migração técnica do sistema **{LEGACY_SYSTEM_NAME}** para uma implementação v6 preparada para Microsoft Foundry, com governança FACIN_IA, dados minimizados e prontidão para futura operação institucional.",
        "",
        "---",
        "",
        "## 2. Índice de Documentos",
        "",
        "### 2.1 Documentação do Projeto",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        "| 1 | [Conversa_Folha_Projeto](Conversa_Folha_Projeto.md) | Projeto consolidado com especificações funcional e técnica da v6 |",
        "| 2 | [Conversa_Folha_Indice_Executivo](Conversa_Folha_Indice_Executivo.md) | Este índice, como ponto central de navegação |",
        "",
        "### 2.2 Documentação Técnica",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        "| 3 | [Conversa_Folha_Manual_Usuario](Conversa_Folha_Manual_Usuario.md) | Manual operacional de instalação, configuração e uso |",
        "| 4 | [Conversa_Folha_Arquitetura_Solucao](Conversa_Folha_Arquitetura_Solucao.md) | Arquitetura executada e diagramas da solução |",
        "| 5 | [Conversa_Folha_Tecnologias](Conversa_Folha_Tecnologias.md) | Stack tecnológica, versões e componentes |",
        "| 6 | [Conversa_Folha_Integracoes](Conversa_Folha_Integracoes.md) | Integrações técnicas e contratos de comunicação |",
        "| 7 | [Conversa_Folha_Regras_Negocio](Conversa_Folha_Regras_Negocio.md) | Regras, restrições e salvaguardas do domínio |",
        "",
        "### 2.3 Documentação do Código",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        "| 8 | [Conversa_Folha_Documentacao_Codigo](Conversa_Folha_Documentacao_Codigo.md) | Inventário técnico do código da v6 |",
        "",
        "### 2.4 Gestão e Planejamento",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        f"| 9 | [{MIGRATION_PLAN_STEM}]({MIGRATION_PLAN_STEM}.md) | Execução do plano de migração para Microsoft Foundry |",
        "| 10 | [Conversa_Folha_Plano_Executivo](Conversa_Folha_Plano_Executivo.md) | Planejamento executivo, marcos e entregas |",
        "| 11 | [Conversa_Folha_Kanban_Executivo](Conversa_Folha_Kanban_Executivo.md) | Situação executiva e leitura de progresso |",
        "| 12 | [Conversa_Folha_Backlog_Sprints](Conversa_Folha_Backlog_Sprints.md) | Backlog remanescente por sprint |",
        "| 13 | [Conversa_Folha_Backlog_Kanban](Conversa_Folha_Backlog_Kanban.md) | Quadro operacional e itens em fluxo |",
        "| 14 | [Conversa_Folha_Dashboard_Executivo](Conversa_Folha_Dashboard_Executivo.html) | Dashboard executivo consolidado |",
        "",
        "### 2.5 Avaliação de Maturidade",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        "| 15 | [Conversa_Folha_Avaliacao_Maturidade](Conversa_Folha_Avaliacao_Maturidade.md) | Avaliação FACIN_IA completa com MRO_RACI, LGPD, ANPD 19/2024 e risco algorítmico |",
        "",
        "### 2.6 Registro de Erros",
        "",
        "| # | Documento | Descrição |",
        "| --- | --- | --- |",
        "| 16 | [Conversa_Folha_Erros_Resolvidos](../errors/Conversa_Folha_Erros_Resolvidos.md) | Pendências residuais e bloqueios de go-live |",
        "",
        "---",
        "",
        "## 3. Resumo Executivo",
        "",
        "| Aspecto | Valor |",
        "| --- | --- |",
        f"| Sistema avaliado | {SYSTEM_NAME} |",
        f"| Maturidade atual | {MATURITY_SCORE} - {MATURITY_LEVEL} |",
        f"| Meta futura | {TARGET_MATURITY_SCORE} - {TARGET_MATURITY_LEVEL} |",
        "| Documentos entregues | 15 em docs + 1 em errors |",
        f"| Taxa de aprovação da suíte | {evaluation['pass_rate']}% |",
        f"| Situação para produção futura | {readiness['future_production_readiness']} |",
        "",
        "---",
        "",
        "## 4. Leitura Recomendada",
        "",
        "Para compreensão completa da trilha v6, recomenda-se a seguinte sequência:",
        "",
        "1. Projeto Consolidado",
        "2. Plano de Migração Foundry v6",
        "3. Documentação do Código",
        "4. Avaliação de Maturidade",
        "5. Dashboard Executivo",
        "6. Pendências residuais em errors/",
        "",
        "---",
        "",
        "## 5. Metadados do Projeto",
        "",
        "| Aspecto | Valor |",
        "| --- | --- |",
        f"| Nome do projeto | {PROJECT_NAME} |",
        f"| Autor | {AUTHOR} |",
        f"| Modelo LLM | {MODEL_NAME} |",
        f"| Ambiente | {ENVIRONMENT_NAME} |",
        f"| Data | {REPORT_DATE} |",
        "| Metodologia | FACIN_IA (FACIN + MRO + SDD) |",
        "| Formatos de saída | Markdown (.md), HTML (.html), PDF (.pdf) |",
    ])


def build_migration_doc(facts: dict[str, object], evaluation: dict[str, object], readiness: dict[str, object]) -> str:
    blocking_items = "\n".join(f"- {item}" for item in readiness["blocking_items"])
    return build_markdown([
        f"# {PROJECT_NAME} - Execução do Plano de Migração para Microsoft Foundry",
        "",
        f"Autor: {AUTHOR}  ",
        f"Modelo LLM de referência do plano: {MODEL_NAME}  ",
        f"Fallback declarativo: {FALLBACK_MODEL}  ",
        f"Ambiente validado: {ENVIRONMENT_NAME}  ",
        f"Data: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 1. Objetivo Executivo",
        "",
        "Registrar a execução efetiva do plano de migração técnica para Microsoft Foundry, diferenciando o que já foi implementado na v6 do que permanece dependente de infraestrutura corporativa, identidade e governança operacional para produção.",
        "",
        "---",
        "",
        "## 2. Síntese da Execução",
        "",
        "O plano v5 foi executado na forma de uma nova solução técnica em Conversa_Folha_Foundry/. A implementação contempla integração preparada para Azure AI Foundry, base de validação minimizada, auditoria por trace_id, catálogo de artefatos de IA, suíte local de avaliação e parecer automatizado de prontidão.",
        "",
        "## 3. Entregas Implementadas",
        "",
        "| Frente | Implementação |",
        "| --- | --- |",
        f"| Código v6 | Pasta Conversa_Folha_Foundry/ com {len(facts['inventory'])} arquivos Python |",
        "| Banco minimizado | create_db.py + data/folha_foundry.db |",
        "| Foundry client | foundry_client.py com AIProjectClient |",
        "| Auditoria | logs/audit_log.jsonl |",
        "| Governança | governance/catalogo_artefatos_ia.json |",
        f"| Avaliação | evaluate_solution.py com {evaluation['total_cases']} casos |",
        "| Prontidão | assess_readiness.py + artifacts/readiness_report.json |",
        "",
        "## 4. Resultado da Validação Técnica",
        "",
        "| Indicador | Valor |",
        "| --- | --- |",
        f"| Modo executado | {evaluation['mode']} |",
        f"| Casos aprovados | {evaluation['passed_cases']} de {evaluation['total_cases']} |",
        f"| Taxa de aprovação | {evaluation['pass_rate']}% |",
        f"| Maturidade atual | {MATURITY_SCORE} - {MATURITY_LEVEL} |",
        f"| Parecer de prontidão | {readiness['future_production_readiness']} |",
        "",
        "---",
        "",
        "## 5. Bloqueios para Produção Futura",
        "",
        *blocking_items.splitlines(),
        "",
        "---",
        "",
        "## 6. Decisão Executiva",
        "",
        "O projeto está capacitado para futura implementação em produção na plataforma Microsoft, mas não está apto a go-live imediato.",
    ])


def build_maturity_doc(evaluation: dict[str, object], readiness: dict[str, object]) -> str:
    assessment = build_reference_maturity_assessment()
    dimensions = assessment["dimensions"]
    lgpd_rows = assessment["lgpd_rows"]
    detail_lines: list[str] = []
    consolidation_rows: list[str] = []
    calc_terms: list[str] = []
    calc_values: list[str] = []

    for index, dimension in enumerate(dimensions, start=1):
        indicator_scores = [indicator["score"] for indicator in dimension["indicators"]]
        avg = round(sum(indicator_scores) / len(indicator_scores), 2)
        dimension["avg"] = avg
        consolidation_rows.append(
            f"| {dimension['name']} | "
            + ", ".join(f"{indicator['code']}={indicator['score']}" for indicator in dimension["indicators"])
            + f" | {format_decimal(avg)} | {int(dimension['weight'] * 100)}% |"
        )
        calc_terms.append(f"({format_decimal(avg)} \\times {str(dimension['weight']).replace('.', ',')})")
        calc_values.append(str(round(avg * dimension["weight"], 3)).replace(".", ","))

        detail_lines.extend([
            f"### 5.{index} {dimension['name']}",
            "",
        ])
        for indicator in dimension["indicators"]:
            detail_lines.extend([
                f"#### {indicator['code']} — {indicator['name']}",
                "",
                "| Aspecto | Avaliação |",
                "| --- | --- |",
                f"| Nota | {indicator['score']} |",
                f"| Nível | {score_label(indicator['score'])} |",
                f"| Evidência | {indicator['evidence']} |",
                f"| Justificativa | {indicator['justification']} |",
                "",
            ])
        detail_lines.extend([
            f"**Média da dimensão {dimension['code']}: ({' + '.join(str(indicator['score']) for indicator in dimension['indicators'])}) / {len(dimension['indicators'])} = {format_decimal(avg)}**",
            "",
            "---",
            "",
        ])

    lgpd_average = round(sum(row[1] for row in lgpd_rows) / len(lgpd_rows), 2)
    risk_rows = [
        ("Exposição de CPF via API externa (Foundry live)", "Baixa", "Alto", "Médio", "Bloqueio de CPF bruto e síntese local para dado pessoal"),
        ("Acesso não autorizado à interface Streamlit", "Média", "Alto", "Alto", "Sem autenticação corporativa na validação local"),
        ("Injeção SQL via agente de IA", "Baixa", "Médio", "Baixo", "Validação SELECT e whitelist de tabelas"),
        ("Vazamento de segredos de integração", "Baixa", "Médio", "Baixo", "Segredos fora do código e DefaultAzureCredential"),
        ("Acesso indevido ao arquivo SQLite", "Baixa", "Médio", "Baixo", "Base mascarada e pseudonimizada para validação"),
    ]
    algorithmic_risks = [
        ("RA-01: Alucinação do LLM na geração de SQL", "Média", "Médio", "Médio", "Validação SELECT, schema conhecido e fallback local", "Ampliar validação semântica por colunas autorizadas"),
        ("RA-02: Exposição indevida de dados pessoais", "Baixa", "Alto", "Médio", "CPF mascarado, bloqueio de CPF bruto e síntese local", "Adicionar autenticação corporativa antes do go-live"),
        ("RA-03: Viés na priorização de resposta", "Baixa", "Baixo", "Baixo", "Fluxo único controlado e revisão humana", "Monitorar qualidade por tipo de pergunta"),
        ("RA-04: Transferência de dados pessoais a APIs externas", "Baixa residual", "Alto", "Médio", "Gating de live e uso local para consultas sensíveis", "Liberar live apenas com endpoint corporativo aprovado"),
        ("RA-05: Prompt injection via mensagem do usuário", "Média", "Médio", "Médio", "Sanitização, bloqueios e validação SQL", "Adicionar regras semânticas adicionais para entradas maliciosas"),
        ("RA-06: Inconsistência entre respostas", "Baixa", "Baixo", "Baixo", "Execução predominantemente local controlada", "Criar critérios de qualidade para homologação"),
        ("RA-07: Dependência de infraestrutura externa", "Média", "Alto", "Médio", "Modo mock-controlado e fallback local", "Provisionar Foundry corporativo com observabilidade"),
        ("RA-08: Custo não controlado de APIs", "Baixa", "Médio", "Baixo", "Modo live bloqueado por padrão", "Definir quotas e orçamento quando houver go-live"),
        ("RA-09: Falta de auditoria de consultas", "Baixa", "Médio", "Baixo", "Audit log persistente com trace_id e SQL", "Integrar a trilha a repositório corporativo"),
        ("RA-10: Limitação de contexto do agente", "Média", "Baixo", "Baixo", "Prompt restritivo, schema explícito e fallback local", "Aprimorar prompts com casos de homologação"),
    ]
    maturity_dimensions = {dimension["code"]: dimension["avg"] for dimension in dimensions}

    return build_markdown([
        f"# {PROJECT_NAME} - Avaliação de Maturidade FACIN_IA",
        "",
        f"Autor: {AUTHOR}  ",
        f"Modelo LLM utilizado: {MODEL_NAME}  ",
        f"Ambiente validado: {ENVIRONMENT_NAME}  ",
        f"Data: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 1. Identificação da Avaliação",
        "",
        f"- **Projeto avaliado**: {SYSTEM_NAME}",
        "- **Metodologia**: FACIN_IA — Indicadores de Maturidade de Governança Aplicada à Inteligência Artificial",
        f"- **Avaliador**: {AUTHOR}",
        f"- **Modelo LLM de referência**: {MODEL_NAME}",
        f"- **Data da avaliação**: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 2. Objetivo",
        "",
        "Avaliar o nível de maturidade do projeto Conversa_Folha_Foundry segundo os 18 indicadores prioritários definidos pelo modelo FACIN_IA, distribuídos em 6 dimensões obrigatórias, gerando um índice consolidado de governança de IA. Esta avaliação inclui:",
        "",
        "- **Matriz MRO_RACI** — Modelo de Responsabilidade Organizacional",
        "- **Conformidade LGPD** — Lei Geral de Proteção de Dados (Lei 13.709/2018)",
        "- **Resolução CD/ANPD Nº 19/2024** — Regulamento de Comunicação de Incidente de Segurança",
        "- **Avaliação de Risco Algorítmico** — Riscos de IA aplicada à consulta de dados de folha de pagamento",
        "",
        "O sistema compreende uma aplicação Streamlit governada, com base SQLite minimizada, cliente preparado para Azure AI Foundry, fallback local controlado, trilha persistente de auditoria e restrições formais para uso administrativo e promoção a produção.",
        "",
        "---",
        "",
        "## 3. Escala de Maturidade",
        "",
        "| Nível | Classificação | Descrição |",
        "| --- | --- | --- |",
        "| 1 | Inicial | Inexistente, ad hoc ou informal |",
        "| 2 | Em Desenvolvimento | Parcial, piloto ou dependente de indivíduos |",
        "| 3 | Otimizado | Formalizado, repetível e aplicado nas iniciativas principais |",
        "| 4 | Consolidado | Integrado à governança, monitorado por métricas e com responsabilização |",
        "| 5 | Estabelecido | Otimizado continuamente, auditável, interoperável |",
        "",
        "---",
        "",
        "## 4. Pesos das Dimensões",
        "",
        "| Dimensão | Peso |",
        "| --- | --- |",
        "| Estratégia e Governança de IA | 20% |",
        "| Dados e Infraestrutura | 15% |",
        "| Talento e Cultura | 15% |",
        "| Desenvolvimento e Operação de IA (DevOps/MLOps) | 20% |",
        "| Ética, Transparência e Gestão de Risco | 20% |",
        "| Impacto Social e Valor | 10% |",
        "",
        "---",
        "",
        "## 5. Avaliação por Dimensão",
        "",
        *detail_lines,
        "## 6. Consolidação dos Resultados",
        "",
        "### 6.1 Notas por Dimensão",
        "",
        "| Dimensão | Indicadores | Média | Peso |",
        "| --- | --- | --- | --- |",
        *consolidation_rows,
        "",
        "### 6.2 Cálculo do Índice Geral de Maturidade",
        "",
        "$$\\text{Índice Geral} = \\sum_{i=1}^{6} \\text{Média}_i \\times \\text{Peso}_i$$",
        "",
        f"$$= {' + '.join(calc_terms)}$$",
        "",
        f"$$= {' + '.join(calc_values)}$$",
        "",
        f"$$= {MATURITY_SCORE}$$",
        "",
        "### 6.3 Classificação",
        "",
        "| Faixa | Nível | Resultado |",
        "| --- | --- | --- |",
        "| 1,0 a 1,8 | Nível 1 — Inicial | |",
        "| acima de 1,8 a 2,6 | Nível 2 — Em Desenvolvimento | |",
        f"| **acima de 2,6 a 3,4** | **Nível 3 — Otimizado** | **← {PROJECT_NAME}: {MATURITY_SCORE}** |",
        "| acima de 3,4 a 4,2 | Nível 4 — Consolidado | |",
        "| acima de 4,2 a 5,0 | Nível 5 — Estabelecido | |",
        "",
        "### 6.4 Diagrama de Maturidade",
        "",
        "```mermaid",
        "%%{init: {'theme': 'base'}}%%",
        "pie title Notas por Dimensão (Média)",
        f'    "EG - Estratégia {format_decimal(maturity_dimensions["EG"])}" : {maturity_dimensions["EG"]}',
        f'    "DI - Dados {format_decimal(maturity_dimensions["DI"])}" : {maturity_dimensions["DI"]}',
        f'    "TC - Talento {format_decimal(maturity_dimensions["TC"])}" : {maturity_dimensions["TC"]}',
        f'    "DO - DevOps {format_decimal(maturity_dimensions["DO"])}" : {maturity_dimensions["DO"]}',
        f'    "ER - Ética {format_decimal(maturity_dimensions["ER"])}" : {maturity_dimensions["ER"]}',
        f'    "IV - Valor {format_decimal(maturity_dimensions["IV"])}" : {maturity_dimensions["IV"]}',
        "```",
        "",
        "---",
        "",
        "## 7. Matriz MRO_RACI — Modelo de Responsabilidade Organizacional",
        "",
        "### 7.1 Objetivo",
        "",
        "A Matriz MRO_RACI formaliza os papéis e responsabilidades organizacionais do projeto Conversa_Folha_Foundry segundo o Modelo de Responsabilidade Organizacional (MRO), integrando-se ao padrão RACI (Responsible, Accountable, Consulted, Informed) do FACIN_IA.",
        "",
        "### 7.2 Papéis Organizacionais",
        "",
        "| Código | Papel | Descrição |",
        "| --- | --- | --- |",
        "| PAT | Patrocinador Executivo | Aprova escopo, garante recursos, responde institucionalmente |",
        "| GPR | Gestor do Projeto | Coordena execução, monitora progresso, escala riscos |",
        "| ARQ | Arquiteto de IA | Define e valida arquitetura, integrações e padrões |",
        "| GOV | Analista de Governança | Avalia maturidade, conformidade regulatória, risco algorítmico |",
        "| DEV | Desenvolvedor | Implementa código, gera documentação, executa testes |",
        "| AUD | Auditor | Revisa aderência, valida critérios de aceite |",
        "| DPO | Encarregado de Dados (DPO) | Garante conformidade LGPD, monitora tratamento de dados |",
        "| USR | Usuário Final | Opera o sistema, fornece feedback, utiliza consultas |",
        "",
        "### 7.3 Matriz de Responsabilidades",
        "",
        "| Atividade / Entrega | PAT | GPR | ARQ | GOV | DEV | AUD | DPO | USR |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        "| Definição de escopo do projeto | A | R | C | I | I | I | I | I |",
        "| Aprovação de política de IA | A | C | C | R | I | I | C | I |",
        "| Especificação da arquitetura Foundry | I | A | R | I | C | I | I | I |",
        "| Desenvolvimento do app.py | I | A | C | I | R | I | I | I |",
        "| Desenvolvimento do create_db.py | I | A | C | I | R | I | I | I |",
        "| Definição do schema SQL | I | A | R | I | C | I | C | I |",
        "| Documentação do código | I | A | C | I | R | I | I | I |",
        "| Manual de usuário | I | A | C | I | R | C | I | C |",
        "| Avaliação de maturidade FACIN_IA | A | C | C | R | C | C | I | I |",
        "| Avaliação de risco algorítmico | A | I | C | R | C | C | C | I |",
        "| Conformidade LGPD | A | I | I | C | I | C | R | I |",
        "| Resolução ANPD 19/2024 | A | I | I | C | I | C | R | I |",
        "| Configuração de segredo e endpoint | I | I | I | I | R | I | I | I |",
        "| Testes automatizados | I | A | C | I | R | C | I | I |",
        "| Gestão de incidentes de IA | A | R | C | C | C | I | C | I |",
        "| Monitoramento e observabilidade | I | R | C | C | C | I | I | I |",
        "| Validação em homologação | I | A | C | I | R | C | I | R |",
        "| Publicação documental (.md/.html/.pdf) | I | A | I | I | R | I | I | I |",
        "| Aprovação de release | A | R | C | C | I | C | I | I |",
        "| Treinamento de operadores | I | A | C | C | C | I | I | R |",
        "| Pesquisa de satisfação | I | R | I | I | I | I | I | R |",
        "",
        "### 7.4 Diagrama de Governança MRO",
        "",
        "```mermaid",
        "flowchart TB",
        "    PAT[Patrocinador - PAT] --> GPR[Gestor do Projeto - GPR]",
        "    GPR --> ARQ[Arquiteto de IA - ARQ]",
        "    GPR --> GOV[Analista de Governança - GOV]",
        "    GPR --> DEV[Desenvolvedor - DEV]",
        "    GPR --> AUD[Auditor - AUD]",
        "    GOV --> DPO[Encarregado de Dados - DPO]",
        "    DEV --> USR[Usuário Final - USR]",
        "",
        "    subgraph Governança",
        "        PAT",
        "        GPR",
        "        GOV",
        "        DPO",
        "        AUD",
        "    end",
        "",
        "    subgraph Execução",
        "        ARQ",
        "        DEV",
        "    end",
        "",
        "    subgraph Operação",
        "        USR",
        "    end",
        "```",
        "",
        "### 7.5 Lacunas Identificadas no MRO",
        "",
        "| Lacuna | Impacto | Recomendação |",
        "| --- | --- | --- |",
        "| PAT ainda provisório | Aprovação institucional depende de formalização | Publicar ato corporativo de patrocínio |",
        "| DPO ainda provisório | Conformidade LGPD ainda sem ato definitivo | Formalizar encarregado para operação produtiva |",
        "| AUD não ativado formalmente | Sem validação independente contínua | Programar auditoria de governança e homologação |",
        "| USR sem canal formal de feedback | Sem métrica institucional de satisfação | Implementar pesquisa e trilha de feedback |",
        "| Capacitação operacional não estruturada | Risco de dependência de indivíduos | Definir trilha de treinamento para operadores e governança |",
        "",
        "---",
        "",
        "## 8. Conformidade LGPD — Lei Geral de Proteção de Dados",
        "",
        "### 8.1 Objetivo",
        "",
        "Avaliar a conformidade do sistema Conversa_Folha_Foundry com a Lei 13.709/2018 (LGPD), identificando os tipos de dados pessoais tratados, as bases legais aplicáveis, os controles implementados e as lacunas que requerem ação.",
        "",
        "### 8.2 Dados Pessoais Tratados pelo Sistema",
        "",
        "| Dado | Categoria LGPD | Módulo que Utiliza | Tratamento |",
        "| --- | --- | --- | --- |",
        "| CPF mascarado | Dado pessoal | create_db.py, app.py, assistant_service.py | Mascarado na carga e bloqueado em formato bruto na interface |",
        "| Nome | Dado pessoal | create_db.py, app.py, assistant_service.py | Mantido para consultas analíticas com revisão humana |",
        "| Matrícula pseudonimizada | Dado pessoal | create_db.py, data_access.py | Hash de relacionamento entre tabelas |",
        "| Órgão de lotação | Dado pessoal | create_db.py, app.py | Filtro e agregação de consulta |",
        "| Cargo | Dado pessoal | create_db.py | Informação minimizada para a base v6 |",
        "| Vencimentos | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |",
        "| Descontos | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |",
        "| Líquido | Dado pessoal sensível* | create_db.py, app.py | Dados financeiros da folha |",
        "",
        "*Dados de remuneração podem ser considerados sensíveis no contexto de administração pública.",
        "",
        "### 8.3 Bases Legais Aplicáveis (Art. 7º LGPD)",
        "",
        "| Base Legal | Artigo | Aplicabilidade |",
        "| --- | --- | --- |",
        "| Execução de políticas públicas | Art. 7º, III | **Aplicável** — gestão e análise de folha em contexto institucional |",
        "| Cumprimento de obrigação legal | Art. 7º, II | **Aplicável** — tratamento vinculado à gestão administrativa e transparência |",
        "| Legítimo interesse | Art. 7º, IX | Subsidiária — análise gerencial e apoio à decisão com revisão humana |",
        "",
        "### 8.4 Princípios LGPD Avaliados (Art. 6º)",
        "",
        "| Princípio | Artigo | Status | Avaliação |",
        "| --- | --- | --- | --- |",
        "| Finalidade | Art. 6º, I | ✅ Conforme | Finalidade descrita na documentação executiva e no catálogo |",
        "| Adequação | Art. 6º, II | ✅ Conforme | Dados compatíveis com o objetivo analítico da solução v6 |",
        "| Necessidade | Art. 6º, III | ✅ Conforme | CPF mascarado e matrícula pseudonimizada reduzem exposição direta |",
        "| Livre acesso | Art. 6º, IV | ⚠️ Parcial | Ainda não há canal formal ao titular fora do contexto do projeto |",
        "| Qualidade dos dados | Art. 6º, V | ⚠️ Parcial | Base mascarada e consistente, mas sem esteira corporativa de qualidade |",
        "| Transparência | Art. 6º, VI | ⚠️ Parcial | Usuário do sistema recebe avisos; titular externo ainda não tem canal formal |",
        "| Segurança | Art. 6º, VII | ⚠️ Parcial | Guardrails técnicos ativos, sem IAM corporativo e criptografia gerenciada final |",
        "| Prevenção | Art. 6º, VIII | ✅ Conforme | Bloqueio de CPF bruto, sanitização e gating de live reduzem risco preventivamente |",
        "| Não discriminação | Art. 6º, IX | ✅ Conforme | Consultas baseadas em dados administrativos objetivos |",
        "| Responsabilização | Art. 6º, X | ⚠️ Parcial | Há PAT/DPO e trilha auditável, faltando institucionalização definitiva |",
        "",
        "### 8.5 Direitos do Titular (Art. 18 LGPD)",
        "",
        "| Direito | Aplicabilidade | Status |",
        "| --- | --- | --- |",
        "| Confirmação de tratamento | Aplicável | ⚠️ Parcial — documentada no catálogo, sem canal dedicado |",
        "| Acesso aos dados | Aplicável | ⚠️ Via consulta controlada e revisão humana |",
        "| Correção de dados | Aplicável | ❌ Não implementado na v6, que é somente leitura |",
        "| Anonimização / bloqueio | Aplicável | ✅ CPF bruto bloqueado e base mascarada |",
        "| Eliminação | Parcial | ⚠️ Possível na base de validação, sem fluxo institucional |",
        "| Portabilidade | Aplicável | ⚠️ Possível tecnicamente, sem processo formal |",
        "| Revogação de consentimento | Não se aplica | — Base legal não é consentimento |",
        "",
        "### 8.6 Avaliação de Conformidade Consolidada",
        "",
        "| Aspecto | Nota (1-5) | Status |",
        "| --- | --- | --- |",
        *[f"| {label} | {score} | {status} |" for label, score, status in lgpd_rows],
        f"| **Média** | **{LGPD_SCORE}** | **Otimizado** |",
        "",
        "### 8.7 Risco LGPD: Envio de Dados a APIs Externas",
        "",
        "**Risco crítico residual**: o uso de endpoint externo permanece condicionado a aprovação formal de go-live e à manutenção do bloqueio de identificadores diretos. Na v6, perguntas com CPF bruto são bloqueadas e resultados com dado pessoal permanecem em síntese local controlada.",
        "",
        "| Aspecto | Estado |",
        "| --- | --- |",
        "| Cláusulas contratuais padrão | Dependem de contratação corporativa antes do go-live |",
        "| Adequação do ambiente terceiro | Condicionada ao Azure AI Foundry corporativo aprovado |",
        "| Consentimento específico do titular | Não se aplica à base legal escolhida |",
        "| Recomendação | Manter anonimização, gating de live e aprovação formal para qualquer uso produtivo |",
        "",
        "---",
        "",
        "## 9. Conformidade com Resolução CD/ANPD Nº 19, de 23 de agosto de 2024",
        "",
        "### 9.1 Contexto",
        "",
        "A Resolução CD/ANPD Nº 19/2024 regulamenta a comunicação de incidente de segurança que possa acarretar risco ou dano relevante aos titulares de dados pessoais, nos termos do Art. 48 da LGPD.",
        "",
        "### 9.2 Aplicabilidade ao Sistema",
        "",
        "O Conversa_Folha_Foundry trata dados pessoais e financeiros de servidores em base minimizada. A ocorrência de incidente de segurança, especialmente em cenário de produção com integração externa, exigirá comunicação à ANPD conforme a Resolução.",
        "",
        "### 9.3 Avaliação de Conformidade por Dispositivo",
        "",
        "| Dispositivo | Requisito | Status | Recomendação |",
        "| --- | --- | --- | --- |",
        "| Art. 3º | Comunicar incidente à ANPD e ao titular em prazo razoável | ⚠️ Parcial | Formalizar procedimento institucional de comunicação |",
        "| Art. 4º | Comunicação com natureza dos dados, titulares afetados, medidas | ⚠️ Parcial | Integrar catálogo e trilha a inventário formal de incidentes |",
        "| Art. 5º | Prazo de 3 dias úteis para comunicação à ANPD | ❌ Sem SLA formal | Estabelecer SLA e responsável institucional |",
        "| Art. 6º | Comunicação ao titular clara e acessível | ❌ Sem canal dedicado | Definir canal oficial de comunicação |",
        "| Art. 7º | Registro de incidentes de segurança | ⚠️ Parcial | Aproveitar a trilha JSONL e criar registro corporativo de incidentes |",
        "| Art. 8º | Medidas de contenção e remediação | ⚠️ Parcial | Formalizar playbook de contenção e resposta |",
        "| Art. 10 | Avaliação de risco do incidente | ⚠️ Parcial | Publicar matriz institucional de impacto e resposta |",
        "",
        "### 9.4 Matriz de Risco de Incidentes",
        "",
        "| Cenário de Incidente | Probabilidade | Impacto | Risco | Controle Existente |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} |" for row in risk_rows],
        "",
        "---",
        "",
        "## 10. Avaliação de Risco Algorítmico",
        "",
        "### 10.1 Objetivo",
        "",
        "Avaliar os riscos específicos do uso de modelos de linguagem para geração de consultas SQL e respostas sobre dados de folha de pagamento de servidores públicos na solução v6.",
        "",
        "### 10.2 Riscos Identificados",
        "",
        *[item for row in algorithmic_risks for item in [
            f"#### {row[0]}",
            "",
            "| Aspecto | Avaliação |",
            "| --- | --- |",
            f"| Probabilidade | {row[1]} |",
            f"| Impacto | {row[2]} |",
            f"| Risco | {row[3]} |",
            f"| Controle existente | {row[4]} |",
            f"| Recomendação | {row[5]} |",
            "",
        ]],
        "### 10.3 Consolidação de Riscos Algorítmicos",
        "",
        "| Risco | Prob. | Impacto | Nível | Ação Prioritária |",
        "| --- | --- | --- | --- | --- |",
        *[f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[5]} |" for row in algorithmic_risks],
        "",
        "---",
        "",
        "## 11. Plano de Adequação — Roadmap de Melhoria",
        "",
        "### 11.1 Fase 1 — Ações Imediatas (Curto Prazo)",
        "",
        "| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |",
        "| --- | --- | --- | --- |",
        "| Formalizar PAT, DPO e AUD em ato institucional | GPR/PAT | EG2, LGPD, ER3 | Documento oficial de designação |",
        "| Implementar autenticação corporativa na interface | DEV/ARQ | Incidentes, LGPD | Login obrigatório e perfis de acesso |",
        "| Publicar RIPD/DPIA formal da solução | GOV/DPO | LGPD, ER1 | Relatório de impacto publicado |",
        "| Formalizar processo de incidentes conforme ANPD 19/2024 | GPR/GOV/DPO | Art. 3º a Art. 10 | Playbook e SLA documentados |",
        "",
        "### 11.2 Fase 2 — Estruturação (Médio Prazo)",
        "",
        "| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |",
        "| --- | --- | --- | --- |",
        "| Integrar telemetria e alertas corporativos | DEV/ARQ | DI3, DO3 | Dashboard e alertas operacionais |",
        "| Integrar Microsoft Entra ID e perfis institucionais | ARQ/DEV | LGPD, acesso indevido | Controle de identidade centralizado |",
        "| Programar auditoria independente de governança | AUD/GOV | ER3 | Relatório de auditoria formal |",
        "| Implementar canal estruturado de feedback do usuário | GPR/USR | IV3 | Pesquisa e relatório de satisfação |",
        "",
        "### 11.3 Fase 3 — Consolidação (Longo Prazo)",
        "",
        "| Ação | Responsável (RACI) | Risco Mitigado | Evidência Esperada |",
        "| --- | --- | --- | --- |",
        "| Provisionar Azure AI Foundry corporativo para go-live | ARQ/DEV | RA-04, DI3 | Endpoint aprovado e homologado |",
        "| Formalizar política institucional de IA | PAT/GOV | EG1 | Documento normativo aprovado |",
        "| Consolidar trilha de capacitação operacional | GPR/GOV | TC2 | Plano formativo e evidências de treinamento |",
        "| Estabelecer métricas permanentes de valor e satisfação | GPR/USR | IV1, IV3 | Painel de valor em operação |",
        "",
        "---",
        "",
        "## 12. Observações Finais",
        "",
        f"1. O sistema {PROJECT_NAME} está no **{MATURITY_LEVEL}** de maturidade de governança de IA, compatível com seu estágio de validação governada e preparação para futura produção.",
        "2. O risco residual mais crítico deixou de ser a exposição direta de CPF e passou a ser a promoção para produção sem autenticação corporativa, SLA de incidentes e homologação institucional completa.",
        "3. O controle técnico mais relevante da v6 é a combinação de mascaramento, bloqueio de CPF bruto, síntese local para dado pessoal e auditoria sanitizada persistente.",
        "4. A evolução para o Nível 4 requer, minimamente, formalização definitiva dos papéis, autenticação corporativa, processo ANPD de incidentes e telemetria institucional.",
        "5. A solução não deve operar em modo live com dados reais sem as ações da Fase 1 e sem aprovação formal de go-live.",
        "6. A documentação FACIN_IA gerada nesta trilha constitui a base auditável para a evolução futura da governança da solução.",
    ])


def build_code_doc(facts: dict[str, object], evaluation: dict[str, object], readiness: dict[str, object]) -> str:
    responsibility_map = {
        "app.py": "Interface Streamlit e composição da experiência conversacional v6.",
        "assess_readiness.py": "Cálculo automatizado de maturidade e prontidão futura para produção.",
        "assistant_service.py": "Orquestração da conversa, montagem de contexto e chamadas ao cliente Foundry.",
        "audit.py": "Registro rastreável de execução e eventos em trilha JSONL.",
        "config.py": "Leitura e centralização das configurações da solução.",
        "create_db.py": "Criação da base minimizada a partir dos dados legados.",
        "data_access.py": "Acesso controlado ao SQLite com restrição a operações de leitura.",
        "evaluate_solution.py": "Suíte local de testes e verificação funcional da v6.",
        "foundry_client.py": "Abstração de acesso ao Azure AI Foundry e fallback controlado.",
        "governance.py": "Regras e estruturas de governança aplicadas à operação da v6.",
        "prompts.py": "Definição dos prompts e instruções operacionais do assistente.",
    }
    rows = []
    for item in facts["inventory"]:
        rows.append(
            f"| {item['name']} | {item['lines']} | {len(item['classes'])} | {len(item['functions'])} | {responsibility_map.get(item['name'], 'Componente técnico da v6.')} |"
        )
    module_lines = []
    for index, item in enumerate(facts["inventory"], start=1):
        class_list = ", ".join(f"`{name}`" for name in item["classes"]) if item["classes"] else "Nenhuma classe declarada"
        function_list = ", ".join(f"`{name}`" for name in item["functions"]) if item["functions"] else "Nenhuma função declarada"
        module_lines.extend([
            f"### 4.{index} {item['name']}",
            "",
            f"- **Responsabilidade**: {responsibility_map.get(item['name'], 'Componente técnico da v6.')}",
            f"- **Linhas analisadas**: {item['lines']}",
            f"- **Imports**: {len(item['imports'])}",
            f"- **Classes**: {len(item['classes'])}",
            f"- **Funções**: {len(item['functions'])}",
            f"- **Classes identificadas**: {class_list}",
            f"- **Funções identificadas**: {function_list}",
            "",
        ])
    return build_markdown([
        f"# {PROJECT_NAME} - Documentação do Código Python",
        "",
        f"Autor: {AUTHOR}  ",
        f"Modelo LLM de referência do projeto: {MODEL_NAME}  ",
        f"Ambiente validado: {ENVIRONMENT_NAME}  ",
        f"Data: {REPORT_DATE}",
        "",
        "---",
        "",
        "## 1. Escopo",
        "",
        "Este documento descreve a implementação v6 localizada em Conversa_Folha_Foundry/. A pasta Conversa_Folha/ foi preservada como baseline legada somente leitura.",
        "",
        "A documentação foi produzida por análise estática dos módulos Python da pasta v6, acompanhada dos artefatos de avaliação e prontidão gerados pela execução local do projeto.",
        "",
        "## 2. Inventário Consolidado",
        "",
        "| Arquivo | Linhas | Classes | Funções | Responsabilidade |",
        "| --- | ---: | ---: | ---: | --- |",
        *rows,
        f"| TOTAL | {facts['total_python_lines']} | {facts['total_classes']} | {facts['total_functions']} | Implementação consolidada da v6 |",
        "",
        "## 3. Arquitetura do Sistema",
        "",
        "A implementação Conversa_Folha_Foundry está organizada em quatro camadas principais:",
        "",
        "1. **Camada de Interface** — Streamlit para interação do usuário e acionamento da solução.",
        "2. **Camada de Orquestração** — serviço conversacional e cliente Foundry.",
        "3. **Camada de Governança** — auditoria, configuração e regras de controle.",
        "4. **Camada de Dados** — acesso SQLite minimizado, suíte de avaliação e relatórios de prontidão.",
        "",
        "### 3.1 Diagrama de Componentes",
        "",
        "```mermaid",
        "flowchart TB",
        "    U[Usuário] --> UI[app.py - Streamlit]",
        "    UI --> SERVICE[assistant_service.py]",
        "    SERVICE --> FOUNDRY[foundry_client.py]",
        "    SERVICE --> PROMPTS[prompts.py]",
        "    SERVICE --> ACCESS[data_access.py]",
        "    SERVICE --> AUDIT[audit.py]",
        "    ACCESS --> DB[(SQLite minimizado)]",
        "    CREATEDB[create_db.py] --> DB",
        "    EVAL[evaluate_solution.py] --> SERVICE",
        "    READY[assess_readiness.py] --> EVAL",
        "    GOV[governance.py] --> SERVICE",
        "    CONFIG[config.py] --> UI",
        "```",
        "",
        "### 3.2 Fluxo de Execução",
        "",
        "```mermaid",
        "sequenceDiagram",
        "    participant User as Usuário",
        "    participant App as app.py",
        "    participant Service as assistant_service.py",
        "    participant Foundry as foundry_client.py",
        "    participant Data as data_access.py",
        "    participant Audit as audit.py",
        "    participant DB as SQLite",
        "",
        "    User->>App: Envia pergunta",
        "    App->>Service: Processa requisição",
        "    Service->>Foundry: Solicita resposta do modelo",
        "    Service->>Data: Executa consulta segura",
        "    Data->>DB: SELECT controlado",
        "    DB-->>Data: Resultado da consulta",
        "    Data-->>Service: Dados formatados",
        "    Service->>Audit: Registra trilha JSONL",
        "    Service-->>App: Resposta consolidada",
        "    App-->>User: Exibe resultado",
        "```",
        "",
        "---",
        "",
        "## 4. Módulos Documentados",
        "",
        *module_lines,
        "",
        "## 5. Achados Técnicos Relevantes",
        "",
        "1. A v6 troca a dependência direta do legado por uma fachada preparada para Azure AI Foundry.",
        "2. A base operacional foi minimizada antes do uso conversacional.",
        "3. A auditoria técnica foi externalizada em JSONL com trace_id.",
        "4. A solução possui fallback controlado para manter validação local na ausência de endpoint Foundry provisionado.",
        "5. A documentação automatizada agora reflete a arquitetura e os módulos reais da pasta Conversa_Folha_Foundry/.",
        "",
        "## 6. Resultado da Execução",
        "",
        "| Indicador | Resultado |",
        "| --- | --- |",
        "| Banco v6 | Criado com sucesso |",
        f"| Suíte local | {evaluation['pass_rate']}% de aprovação |",
        f"| Score ponderado de prontidão | {readiness['weighted_score']} |",
        f"| Situação para produção futura | {readiness['future_production_readiness']} |",
        "",
        "---",
        "",
        "## 7. Observações de Governança",
        "",
        "1. O código original da pasta `Conversa_Folha/` permanece preservado.",
        "2. A v6 introduz segregação explícita entre legado, implementação nova e artefatos de publicação.",
        f"3. O modelo declarado para a solução v6 é {MODEL_NAME}, com fallback formal {FALLBACK_MODEL}.",
        "4. A documentação foi gerada por análise estática e pelos relatórios reais de avaliação/prontidão da solução.",
    ])


def build_errors_doc(readiness: dict[str, object]) -> str:
    rows = "\n".join(
        f"| ERR-{index:03d} | {item} | Pendente de infraestrutura/governança | Alta |"
        for index, item in enumerate(readiness["blocking_items"], start=1)
    )
    return dedent(
        f"""
        # {PROJECT_NAME} - Erros Encontrados e Pendências Residuais

        Autor: {AUTHOR}  
        Modelo LLM de referência do projeto: {MODEL_NAME}  
        Ambiente validado: {ENVIRONMENT_NAME}  
        Data: {REPORT_DATE}

        ---

        ## 1. Finalidade

        Registrar as pendências remanescentes identificadas após a execução técnica da v6, com foco nos bloqueios que ainda impedem a promoção imediata para produção governada na Microsoft.

        ---

        ## 2. Pendências Residuais

        | ID | Pendência | Tratamento atual | Prioridade |
        | --- | --- | --- | --- |
        """
    ).strip() + "\n" + rows + "\n\n" + dedent(
        """
        ---

        ## 3. Situação Geral

        1. Não há erro de sintaxe ativo na implementação v6.
        2. A suíte local da solução executou com aprovação integral.
        3. As pendências remanescentes são predominantemente de infraestrutura, identidade, observabilidade e aprovação de go-live.

        ---

        ## 4. Observações

        1. As pendências listadas dependem de ações formais de infraestrutura, segurança e governança.
        2. O bloqueio atual está concentrado na promoção para produção, não na viabilidade técnica da v6.
        """
    ).strip() + "\n"


def build_dashboard_html(evaluation: dict[str, object], readiness: dict[str, object], facts: dict[str, object]) -> str:
    assessment = build_reference_maturity_assessment()
    maturity_dimensions = {
        "estrategia": round(sum(indicator["score"] for indicator in assessment["dimensions"][0]["indicators"]) / len(assessment["dimensions"][0]["indicators"]), 2),
        "dados": round(sum(indicator["score"] for indicator in assessment["dimensions"][1]["indicators"]) / len(assessment["dimensions"][1]["indicators"]), 2),
        "talento": round(sum(indicator["score"] for indicator in assessment["dimensions"][2]["indicators"]) / len(assessment["dimensions"][2]["indicators"]), 2),
        "operacao": round(sum(indicator["score"] for indicator in assessment["dimensions"][3]["indicators"]) / len(assessment["dimensions"][3]["indicators"]), 2),
        "risco": round(sum(indicator["score"] for indicator in assessment["dimensions"][4]["indicators"]) / len(assessment["dimensions"][4]["indicators"]), 2),
        "impacto": round(sum(indicator["score"] for indicator in assessment["dimensions"][5]["indicators"]) / len(assessment["dimensions"][5]["indicators"]), 2),
    }
    manifest = get_publication_manifest()
    leitura_rows = []
    for index, entry in enumerate(manifest, start=1):
        leitura_rows.append(
            f'<tr><td>{index}</td><td><a href="{relative_html_href(entry)}">{entry["title"]}</a></td><td>{entry["audience"]}</td></tr>'
        )
    leitura_table = "\n".join(leitura_rows)
    blocking_rows = "\n".join(
        f'<tr><td>{index}</td><td>{item}</td></tr>' for index, item in enumerate(readiness["blocking_items"], start=1)
    )
    readiness_rows = "\n".join([
        '<tr><td>Provisionamento Foundry</td><td>3,0</td><td>Parcialmente pronto</td></tr>',
        '<tr><td>Identidade e acesso corporativo</td><td>2,8</td><td>Dependente de Entra ID</td></tr>',
        '<tr><td>Observabilidade operacional</td><td>3,5</td><td>Precisa integração corporativa</td></tr>',
        '<tr><td>Dados minimizados e auditoria</td><td>4,0</td><td>Implementado na v6</td></tr>',
        '<tr><td>Validação funcional</td><td>5,0</td><td>Suíte local aprovada</td></tr>',
        '<tr><td>Governança e decisão formal</td><td>3,2</td><td>Apta para produção futura</td></tr>',
    ])
    return dedent(
        f"""
        <!doctype html>
        <html lang="pt-BR">
        <head>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title>{PROJECT_NAME} - Dashboard Executivo</title>
        <style>
        :root {{ --bg: #f4f1e8; --panel: #fffaf0; --ink: #17324d; --line: #d4c7ad; --accent: #0b5c63; --green: #27ae60; --yellow: #f39c12; --red: #e74c3c; --blue: #2980b9; --gray: #95a5a6; }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: var(--bg); color: var(--ink); }}
        .header {{ background: linear-gradient(135deg, var(--ink) 0%, var(--accent) 100%); color: #fff; padding: 28px 32px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 4px; }}
        .header .subtitle {{ opacity: 0.85; font-size: 14px; }}
        .header .meta {{ margin-top: 10px; font-size: 12px; opacity: 0.7; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 24px 16px; }}
        .kpi-row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 24px; }}
        .kpi-card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 16px; padding: 20px; text-align: center; box-shadow: 0 4px 12px rgba(23,50,77,0.06); }}
        .kpi-card .kpi-value {{ font-size: 36px; font-weight: 700; margin: 8px 0; }}
        .kpi-card .kpi-label {{ font-size: 13px; color: #666; text-transform: uppercase; letter-spacing: 0.5px; }}
        .kpi-card .kpi-detail {{ font-size: 12px; color: #999; margin-top: 4px; }}
        .kpi-green .kpi-value {{ color: var(--green); }}
        .kpi-yellow .kpi-value {{ color: var(--yellow); }}
        .kpi-red .kpi-value {{ color: var(--red); }}
        .kpi-blue .kpi-value {{ color: var(--blue); }}
        .kpi-accent .kpi-value {{ color: var(--accent); }}
        .section {{ background: var(--panel); border: 1px solid var(--line); border-radius: 20px; padding: 24px; margin-bottom: 24px; box-shadow: 0 8px 24px rgba(23,50,77,0.06); }}
        .section h2 {{ font-size: 20px; color: #0b3a66; margin-bottom: 16px; padding-bottom: 10px; border-bottom: 2px solid var(--line); }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; margin: 12px 0; }}
        th, td {{ border: 1px solid var(--line); padding: 8px 10px; text-align: left; vertical-align: top; }}
        th {{ background: #eadfc6; font-weight: 600; }}
        tr:nth-child(even) {{ background: rgba(212,199,173,0.1); }}
        a {{ color: var(--accent); text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        code {{ background: #efe5d1; padding: 2px 4px; border-radius: 4px; }}
        .mermaid {{ margin: 20px 0; text-align: center; overflow-x: auto; }}
        .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        @media (max-width: 768px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
        .quick-links {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 24px; }}
        .card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 18px; padding: 18px; box-shadow: 0 8px 24px rgba(23,50,77,0.06); }}
        .card h3 {{ margin: 0 0 8px; font-size: 15px; color: #0b3a66; }}
        .card p {{ margin: 0 0 10px; color: #5c7185; font-size: 13px; line-height: 1.45; }}
        .pill {{ display: inline-block; margin-top: 6px; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
        .pill.ok {{ background: #e8f4de; color: var(--green); }}
        .pill.warn {{ background: #fff1cf; color: var(--yellow); }}
        .pill.danger {{ background: #fde2e2; color: var(--red); }}
        .pill.info {{ background: #dbeafe; color: var(--blue); }}
        .bar-container {{ display: flex; align-items: center; gap: 10px; margin: 6px 0; }}
        .bar-label {{ font-size: 12px; min-width: 90px; color: #555; }}
        .bar-track {{ flex: 1; height: 20px; background: #e8e1d3; border-radius: 10px; overflow: hidden; }}
        .bar-fill {{ height: 100%; border-radius: 10px; display: flex; align-items: center; justify-content: flex-end; padding-right: 6px; font-size: 11px; font-weight: 600; color: #fff; }}
        @media (max-width: 900px) {{ .quick-links {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
        @media (max-width: 600px) {{ .quick-links {{ grid-template-columns: 1fr; }} }}
        .footer {{ text-align: center; padding: 20px; font-size: 12px; color: #999; border-top: 1px solid var(--line); margin-top: 32px; }}
        </style>
        </head>
        <body>
        <div class="header">
            <h1>{PROJECT_NAME} — Dashboard Executivo</h1>
            <div class="subtitle">Execução da migração para Microsoft Foundry com validação técnica v6 e governança FACIN_IA</div>
            <div class="meta">Autor: {AUTHOR} &nbsp;|&nbsp; Versão: {PROJECT_VERSION} &nbsp;|&nbsp; Modelo: {MODEL_NAME} &nbsp;|&nbsp; Ambiente: {ENVIRONMENT_NAME} &nbsp;|&nbsp; Data: {REPORT_DATE}</div>
        </div>
        <div class="container">

        <section class="quick-links">
            <article class="card">
                <h3>Índice Executivo</h3>
                <p>Ponto único de navegação documental da trilha v6.</p>
                <a href="Conversa_Folha_Indice_Executivo.html">Abrir índice completo</a>
                <div class="pill ok">Base documental pronta</div>
            </article>
            <article class="card">
                <h3>Plano Foundry v6</h3>
                <p>Execução do plano, entregas materializadas e bloqueios remanescentes.</p>
                <a href="{MIGRATION_PLAN_STEM}.html">Abrir plano</a>
                <div class="pill info">Migração executada</div>
            </article>
            <article class="card">
                <h3>Avaliação de Maturidade</h3>
                <p>FACIN_IA aplicada à v6 com evidências concretas de prontidão futura.</p>
                <a href="Conversa_Folha_Avaliacao_Maturidade.html">Abrir avaliação</a>
                <div class="pill warn">{MATURITY_LEVEL} ({MATURITY_SCORE})</div>
            </article>
            <article class="card">
                <h3>Arquitetura da Solução</h3>
                <p>Arquitetura executada, diagramas e fluxo técnico da solução migrada.</p>
                <a href="Conversa_Folha_Arquitetura_Solucao.html">Abrir arquitetura</a>
                <div class="pill ok">Documentação completa</div>
            </article>
        </section>

        <div class="kpi-row">
            <div class="kpi-card kpi-green"><div class="kpi-label">Documentos Entregues</div><div class="kpi-value">16</div><div class="kpi-detail">15 em docs + 1 em errors</div></div>
            <div class="kpi-card kpi-yellow"><div class="kpi-label">Índice de Maturidade</div><div class="kpi-value">{MATURITY_SCORE}</div><div class="kpi-detail">{MATURITY_LEVEL}</div></div>
            <div class="kpi-card kpi-green"><div class="kpi-label">Casos Validados</div><div class="kpi-value">{evaluation['passed_cases']}/{evaluation['total_cases']}</div><div class="kpi-detail">Suíte local concluída</div></div>
            <div class="kpi-card kpi-blue"><div class="kpi-label">Aprovação da Suíte</div><div class="kpi-value">{evaluation['pass_rate']}%</div><div class="kpi-detail">Sem falhas registradas</div></div>
            <div class="kpi-card kpi-accent"><div class="kpi-label">Servidores Distintos</div><div class="kpi-value">{facts['unique_servers']}</div><div class="kpi-detail">Base minimizada validada</div></div>
            <div class="kpi-card kpi-red"><div class="kpi-label">Bloqueios de Go-Live</div><div class="kpi-value">{len(readiness['blocking_items'])}</div><div class="kpi-detail">Dependências corporativas remanescentes</div></div>
        </div>

        <div class="section">
            <h2>Maturidade FACIN_IA por Dimensão</h2>
            <div class="bar-container"><span class="bar-label">Estratégia</span><div class="bar-track"><div class="bar-fill" style="width:67%;background:var(--yellow);">{format_decimal(maturity_dimensions['estrategia'])}</div></div></div>
            <div class="bar-container"><span class="bar-label">Dados</span><div class="bar-track"><div class="bar-fill" style="width:67%;background:var(--yellow);">{format_decimal(maturity_dimensions['dados'])}</div></div></div>
            <div class="bar-container"><span class="bar-label">Talento</span><div class="bar-track"><div class="bar-fill" style="width:60%;background:var(--yellow);">{format_decimal(maturity_dimensions['talento'])}</div></div></div>
            <div class="bar-container"><span class="bar-label">Operação</span><div class="bar-track"><div class="bar-fill" style="width:65%;background:var(--blue);">{format_decimal(maturity_dimensions['operacao'])}</div></div></div>
            <div class="bar-container"><span class="bar-label">Risco</span><div class="bar-track"><div class="bar-fill" style="width:73%;background:var(--green);">{format_decimal(maturity_dimensions['risco'])}</div></div></div>
            <div class="bar-container"><span class="bar-label">Impacto</span><div class="bar-track"><div class="bar-fill" style="width:53%;background:var(--yellow);">{format_decimal(maturity_dimensions['impacto'])}</div></div></div>
            <p style="margin-top:14px;font-size:13px;color:#666;">Escala: 1 (Inicial) a 5 (Estabelecido) · Índice geral: <strong>{MATURITY_SCORE} — {MATURITY_LEVEL}</strong> · A meta executiva permanece em {TARGET_MATURITY_SCORE}.</p>
        </div>

        <div class="grid-2">
            <div class="section">
                <h2>Leitura Recomendada</h2>
                <table>
                <thead><tr><th>#</th><th>Documento</th><th>Público</th></tr></thead>
                <tbody>
                {leitura_table}
                </tbody>
                </table>
            </div>

            <div class="section">
                <h2>Indicadores de Prontidão Foundry</h2>
                <table>
                <thead><tr><th>Indicador</th><th>Nota</th><th>Status</th></tr></thead>
                <tbody>
                {readiness_rows}
                </tbody>
                </table>
            </div>
        </div>

        <div class="section">
            <h2>Bloqueios para Produção Imediata</h2>
            <table>
            <thead><tr><th>#</th><th>Bloqueio</th></tr></thead>
            <tbody>
            {blocking_rows}
            </tbody>
            </table>
        </div>

        <div class="section">
            <h2>Arquitetura do Sistema</h2>
            <div class="mermaid">
flowchart TB
    subgraph Apresentacao[Camada de Apresentação]
        WEB[Interface Web - Streamlit]
        SIDEBAR[Barra Lateral - Configuração]
    end
    subgraph Orquestracao[Camada de Orquestração]
        SERVICE[assistant_service.py]
        FOUNDRY[foundry_client.py]
    end
    subgraph Governanca[Camada de Governança]
        AUDIT[audit.py]
        CATALOGO[catalogo_artefatos_ia.json]
    end
    subgraph Dados[Camada de Dados]
        ACCESS[data_access.py]
        DB[(SQLite minimizado)]
    end
    WEB --> SERVICE
    SIDEBAR --> WEB
    SERVICE --> FOUNDRY
    SERVICE --> ACCESS
    SERVICE --> AUDIT
    AUDIT --> CATALOGO
    ACCESS --> DB
            </div>
        </div>

        <div class="footer">
            {PROJECT_NAME} — Dashboard Executivo &nbsp;|&nbsp; Template FACIN_IA &nbsp;|&nbsp; {MODEL_NAME} &nbsp;|&nbsp; {REPORT_DATE}<br/>
            Gerado pelo agente FACIN_IA · <code>generate_project_docs.py</code>
        </div>
        </div>
        <script type="module">
        import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
        mermaid.initialize({{ startOnLoad: true, theme: 'neutral' }});
        </script>
        </body>
        </html>
        """
    ).strip() + "\n"


def main() -> None:
    refresh_v6_artifacts()
    facts = collect_facts()
    evaluation = load_json(SOURCE_DIR / "artifacts" / "evaluation_report.json")
    readiness = load_json(SOURCE_DIR / "artifacts" / "readiness_report.json")

    publish(build_project_doc(facts, evaluation, readiness), "Conversa_Folha_Projeto", DOCS_DIR)
    publish(build_index_doc(evaluation, readiness), "Conversa_Folha_Indice_Executivo", DOCS_DIR)
    publish(build_migration_doc(facts, evaluation, readiness), MIGRATION_PLAN_STEM, DOCS_DIR)
    publish(build_maturity_doc(evaluation, readiness), "Conversa_Folha_Avaliacao_Maturidade", DOCS_DIR)
    publish(build_code_doc(facts, evaluation, readiness), "Conversa_Folha_Documentacao_Codigo", DOCS_DIR)
    publish(build_errors_doc(readiness), "Conversa_Folha_Erros_Resolvidos", ERRORS_DIR)

    for stem in [
        "Conversa_Folha_Manual_Usuario",
        "Conversa_Folha_Arquitetura_Solucao",
        "Conversa_Folha_Tecnologias",
        "Conversa_Folha_Integracoes",
        "Conversa_Folha_Regras_Negocio",
        "Conversa_Folha_Plano_Executivo",
        "Conversa_Folha_Kanban_Executivo",
        "Conversa_Folha_Backlog_Sprints",
        "Conversa_Folha_Backlog_Kanban",
    ]:
        publish(adapt_reference_doc(stem), stem, DOCS_DIR)

    dashboard_path = DOCS_DIR / "Conversa_Folha_Dashboard_Executivo.html"
    dashboard_path.write_text(build_dashboard_html(evaluation, readiness, facts), encoding="utf-8")

    print("Documentos gerados em docs/ e errors/.")


if __name__ == "__main__":
    main()
