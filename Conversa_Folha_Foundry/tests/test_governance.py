from __future__ import annotations

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from governance import assess_question, load_governance_catalog, redact_sensitive_text, result_requires_local_answer


def _catalog() -> dict:
    return load_governance_catalog(PROJECT_DIR / "governance" / "catalogo_artefatos_ia.json")


def test_redact_sensitive_text_masks_cpf() -> None:
    assert redact_sensitive_text("CPF 123.456.789-10") == "CPF ***.***.***-**"


def test_assess_question_blocks_raw_cpf() -> None:
    assessment = assess_question("O CPF 123.456.789-10 pertence a qual servidor?", _catalog())
    assert assessment.blocked is True
    assert assessment.force_local_sql is True
    assert assessment.risk_level == "alto"


def test_result_requires_local_answer_for_personal_columns() -> None:
    assert result_requires_local_answer(["nome", "liquido"]) is True
    assert result_requires_local_answer(["orgao", "media_liquido"]) is False


def test_catalog_has_pat_and_dpo() -> None:
    catalog = _catalog()
    assert "pat" in catalog["papeis"]
    assert "dpo" in catalog["papeis"]