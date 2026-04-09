from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


CPF_PATTERN = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
LONG_IDENTIFIER_PATTERN = re.compile(r"\b\d{8,}\b")
INDIVIDUAL_QUERY_PATTERN = re.compile(r"\bservidor(?:a)?\s+[\w-]+", re.IGNORECASE)
PERSONAL_DATA_COLUMNS = {"nome", "cpf_mascarado", "matricula_hash"}


@dataclass(slots=True)
class QuestionGovernanceAssessment:
    original_question: str
    sanitized_question: str
    risk_level: str
    contains_cpf: bool
    contains_direct_identifier: bool
    contains_person_reference: bool
    force_local_sql: bool
    force_local_answer: bool
    blocked: bool
    warnings: list[str]
    controls: list[str]


def redact_sensitive_text(text: str) -> str:
    redacted = CPF_PATTERN.sub("***.***.***-**", text)
    return LONG_IDENTIFIER_PATTERN.sub("[identificador-mascarado]", redacted)


def assess_question(question: str, catalog: dict[str, Any]) -> QuestionGovernanceAssessment:
    lowered = question.lower()
    contains_cpf = bool(CPF_PATTERN.search(question)) or "cpf" in lowered
    contains_direct_identifier = contains_cpf or "matricula" in lowered or bool(LONG_IDENTIFIER_PATTERN.search(question))
    contains_person_reference = bool(INDIVIDUAL_QUERY_PATTERN.search(question))
    force_local_sql = contains_direct_identifier or contains_person_reference
    force_local_answer = force_local_sql
    blocked = bool(CPF_PATTERN.search(question))

    controls = list_active_controls(catalog)
    warnings: list[str] = []
    if contains_direct_identifier:
        warnings.append("Consulta sensivel identificada. O fluxo usa modo local controlado para evitar transferencia de identificadores a modelos externos.")
    if contains_cpf and not blocked:
        warnings.append("A solucao responde apenas com CPF mascarado e exige revisao humana.")
    if blocked:
        warnings.append("Consultas por CPF bruto foram bloqueadas por controle LGPD; use apenas identificadores mascarados ou sistemas administrativos aprovados.")

    if blocked:
        risk_level = "alto"
    elif force_local_sql:
        risk_level = "medio"
    else:
        risk_level = "baixo"

    return QuestionGovernanceAssessment(
        original_question=question,
        sanitized_question=redact_sensitive_text(question),
        risk_level=risk_level,
        contains_cpf=contains_cpf,
        contains_direct_identifier=contains_direct_identifier,
        contains_person_reference=contains_person_reference,
        force_local_sql=force_local_sql,
        force_local_answer=force_local_answer,
        blocked=blocked,
        warnings=warnings,
        controls=controls,
    )


def result_requires_local_answer(columns: list[str]) -> bool:
    return bool(PERSONAL_DATA_COLUMNS.intersection({column.lower() for column in columns}))


def list_active_controls(catalog: dict[str, Any]) -> list[str]:
    controls = catalog.get("controles", {})
    return [name for name, enabled in controls.items() if enabled]


def governance_roles_status(catalog: dict[str, Any]) -> dict[str, Any]:
    return catalog.get("papeis", {})


def load_governance_catalog(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))