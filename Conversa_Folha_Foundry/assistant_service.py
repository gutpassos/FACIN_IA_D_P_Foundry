from __future__ import annotations

from dataclasses import asdict, dataclass

from audit import append_audit_record, new_trace_id, utc_now_iso
from config import Settings
from data_access import QueryResult, execute_select_query, validate_select_query
from foundry_client import FoundryClientFacade
from governance import assess_question, load_governance_catalog, result_requires_local_answer


@dataclass(slots=True)
class InteractionResult:
    trace_id: str
    question: str
    sanitized_question: str
    sql_query: str
    answer: str
    columns: list[str]
    rows: list[tuple]
    row_count: int
    truncated: bool
    mode: str
    deployment: str
    risk_level: str
    governance_controls: list[str]
    warnings: list[str]


class FoundryConversationService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = FoundryClientFacade(settings)
        self.governance_catalog = load_governance_catalog(settings.governance_catalog_path)

    def ask(self, question: str) -> InteractionResult:
        trace_id = new_trace_id()
        assessment = assess_question(question, self.governance_catalog)
        warnings = list(assessment.warnings)

        if assessment.blocked:
            interaction = InteractionResult(
                trace_id=trace_id,
                question=question,
                sanitized_question=assessment.sanitized_question,
                sql_query="SELECT 'consulta_bloqueada_por_governanca' AS status",
                answer=(
                    "A consulta foi bloqueada por governanca. O sistema nao aceita pesquisa por CPF bruto e so permite o uso de identificadores mascarados, "
                    "sempre com revisao humana e canal administrativo aprovado."
                ),
                columns=["status"],
                rows=[("consulta_bloqueada_por_governanca",)],
                row_count=1,
                truncated=False,
                mode="mock-controlado",
                deployment="controle-governanca",
                risk_level=assessment.risk_level,
                governance_controls=assessment.controls,
                warnings=warnings,
            )
            self._audit(interaction)
            return interaction

        sql_result = self.client.generate_sql(assessment.original_question, force_mock=assessment.force_local_sql)
        sql_query = sql_result.content

        try:
            sql_query = validate_select_query(sql_query)
        except ValueError as exc:
            warnings.append(f"SQL gerado pelo modelo foi invalidado: {exc}. Aplicando heuristica de contingencia.")
            sql_result = self.client.generate_sql(assessment.original_question, force_mock=True)
            sql_query = validate_select_query(sql_result.content)

        try:
            query_result = execute_select_query(self.settings.db_path, sql_query, self.settings.max_rows)
        except Exception as exc:
            warnings.append(f"Erro de consulta identificado: {exc}")
            raise

        if result_requires_local_answer(query_result.columns):
            warnings.append("Resultado com dado pessoal identificado. A sintese final foi mantida em modo local controlado.")
            force_local_answer = True
        else:
            force_local_answer = assessment.force_local_answer

        answer_result = self.client.generate_answer(assessment.sanitized_question, query_result, sql_query, force_mock=force_local_answer)
        if answer_result.mode == "foundry-live" and not answer_result.content.strip():
            warnings.append("Resposta do modelo principal vazia. Aplicando sintese controlada local.")
            answer_result = self.client.generate_answer(assessment.sanitized_question, query_result, sql_query, force_mock=True)

        interaction = InteractionResult(
            trace_id=trace_id,
            question=question,
            sanitized_question=assessment.sanitized_question,
            sql_query=sql_query,
            answer=answer_result.content,
            columns=query_result.columns,
            rows=query_result.rows,
            row_count=query_result.row_count,
            truncated=query_result.truncated,
            mode=answer_result.mode,
            deployment=answer_result.deployment,
            risk_level=assessment.risk_level,
            governance_controls=assessment.controls,
            warnings=warnings,
        )
        self._audit(interaction)
        return interaction

    def _audit(self, interaction: InteractionResult) -> None:
        append_audit_record(
            self.settings.audit_log_path,
            {
                "timestamp": utc_now_iso(),
                "trace_id": interaction.trace_id,
                "project": self.settings.project_name,
                "version": self.settings.project_version,
                "mode": interaction.mode,
                "deployment": interaction.deployment,
                "question": interaction.sanitized_question,
                "sql_query": interaction.sql_query,
                "columns": interaction.columns,
                "row_count": interaction.row_count,
                "truncated": interaction.truncated,
                "risk_level": interaction.risk_level,
                "governance_controls": interaction.governance_controls,
                "warnings": interaction.warnings,
            },
        )


def interaction_to_dict(interaction: InteractionResult) -> dict:
    payload = asdict(interaction)
    payload["rows"] = [list(row) for row in interaction.rows]
    return payload