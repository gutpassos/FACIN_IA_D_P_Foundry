from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


@dataclass(slots=True)
class Settings:
    project_name: str = "Conversa_Folha_Foundry"
    project_version: str = "v6"
    app_title: str = "Conversa com a Folha - Foundry"
    foundry_project_endpoint: str | None = None
    foundry_model_deployment: str = "gpt-5.4"
    foundry_fallback_deployment: str | None = "claude-opus-4-6"
    foundry_allow_preview: bool = False
    foundry_live_approved: bool = False
    use_mock_mode: bool = True
    max_rows: int = 20
    sql_temperature: float = 0.0
    answer_temperature: float = 0.2
    db_path: Path = BASE_DIR / "data" / "folha_foundry.db"
    masked_csv_path: Path = BASE_DIR / "data" / "folha_foundry_masked.csv"
    schema_path: Path = BASE_DIR / "schema.sql"
    audit_log_path: Path = BASE_DIR / "logs" / "audit_log.jsonl"
    governance_catalog_path: Path = BASE_DIR / "governance" / "catalogo_artefatos_ia.json"
    evaluation_cases_path: Path = BASE_DIR / "evaluation_cases.json"
    evaluation_report_path: Path = BASE_DIR / "artifacts" / "evaluation_report.json"
    readiness_report_path: Path = BASE_DIR / "artifacts" / "readiness_report.json"
    source_csv_path: Path = BASE_DIR.parent / "Conversa_Folha" / "folha_pe_200linhas.csv"
    legacy_source_dir: Path = BASE_DIR.parent / "Conversa_Folha"

    @property
    def live_mode_enabled(self) -> bool:
        return bool(self.foundry_project_endpoint) and not self.use_mock_mode and self.foundry_live_approved

    @property
    def live_mode_requested(self) -> bool:
        return bool(self.foundry_project_endpoint) and not self.use_mock_mode

    @property
    def runtime_mode_label(self) -> str:
        return "foundry-live" if self.live_mode_enabled else "mock-controlado"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        foundry_project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT"),
        foundry_model_deployment=os.getenv("FOUNDRY_MODEL_DEPLOYMENT", "gpt-5.4"),
        foundry_fallback_deployment=os.getenv("FOUNDRY_FALLBACK_DEPLOYMENT", "claude-opus-4-6"),
        foundry_allow_preview=os.getenv("FOUNDRY_ALLOW_PREVIEW", "false").lower() == "true",
        foundry_live_approved=os.getenv("FOUNDRY_LIVE_APPROVED", "false").lower() == "true",
        use_mock_mode=os.getenv("FOUNDRY_USE_MOCK_MODE", "true").lower() == "true",
        max_rows=int(os.getenv("FOUNDRY_MAX_ROWS", "20")),
        sql_temperature=float(os.getenv("FOUNDRY_SQL_TEMPERATURE", "0.0")),
        answer_temperature=float(os.getenv("FOUNDRY_ANSWER_TEMPERATURE", "0.2")),
    )