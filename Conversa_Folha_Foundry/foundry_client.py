from __future__ import annotations

import re
from dataclasses import dataclass

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

from config import Settings
from data_access import QueryResult, rows_to_markdown_table
from prompts import ANSWER_SYSTEM_PROMPT, SQL_SYSTEM_PROMPT


@dataclass(slots=True)
class ModelOutput:
    content: str
    deployment: str
    mode: str


class FoundryClientFacade:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._project_client: AIProjectClient | None = None
        self._openai_client = None

    @property
    def live_mode_enabled(self) -> bool:
        return self.settings.live_mode_enabled

    def generate_sql(self, question: str, force_mock: bool = False) -> ModelOutput:
        if self.live_mode_enabled and not force_mock:
            return self._generate_sql_live(question)
        return ModelOutput(
            content=self._generate_sql_mock(question),
            deployment="heuristica-local",
            mode="mock-controlado",
        )

    def generate_answer(
        self,
        question: str,
        query_result: QueryResult,
        sql_query: str,
        force_mock: bool = False,
    ) -> ModelOutput:
        if self.live_mode_enabled and not force_mock:
            return self._generate_answer_live(question, query_result, sql_query)
        return ModelOutput(
            content=self._generate_answer_mock(question, query_result),
            deployment="heuristica-local",
            mode="mock-controlado",
        )

    def _get_openai_client(self):
        if self._openai_client is not None:
            return self._openai_client

        if not self.settings.foundry_project_endpoint:
            raise ValueError("FOUNDRY_PROJECT_ENDPOINT nao configurado.")

        self._project_client = AIProjectClient(
            endpoint=self.settings.foundry_project_endpoint,
            credential=DefaultAzureCredential(),
            allow_preview=self.settings.foundry_allow_preview,
        )
        self._openai_client = self._project_client.get_openai_client()
        return self._openai_client

    def _generate_sql_live(self, question: str) -> ModelOutput:
        client = self._get_openai_client()
        response = client.chat.completions.create(
            model=self.settings.foundry_model_deployment,
            temperature=self.settings.sql_temperature,
            messages=[
                {"role": "system", "content": SQL_SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ],
        )
        sql_query = response.choices[0].message.content.strip()
        return ModelOutput(
            content=sql_query,
            deployment=self.settings.foundry_model_deployment,
            mode="foundry-live",
        )

    def _generate_answer_live(self, question: str, query_result: QueryResult, sql_query: str) -> ModelOutput:
        client = self._get_openai_client()
        response = client.chat.completions.create(
            model=self.settings.foundry_model_deployment,
            temperature=self.settings.answer_temperature,
            messages=[
                {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Pergunta: {question}\n"
                        f"SQL executado: {sql_query}\n"
                        f"Resultados:\n{rows_to_markdown_table(query_result)}"
                    ),
                },
            ],
        )
        answer_text = response.choices[0].message.content.strip()
        return ModelOutput(
            content=answer_text,
            deployment=self.settings.foundry_model_deployment,
            mode="foundry-live",
        )

    def _generate_sql_mock(self, question: str) -> str:
        lowered = question.lower()
        person_match = re.search(r"servidor\s+\d+", lowered)
        known_name = person_match.group(0).title() if person_match else None

        if any(token in lowered for token in ["quantos", "total"]) and "servidor" in lowered:
            return (
                "SELECT COUNT(*) AS total_servidores "
                "FROM tb_servidores"
            )

        if known_name and "cpf" in lowered:
            return (
                "SELECT s.nome, s.cpf_mascarado, s.orgao "
                "FROM tb_servidores s "
                f"WHERE lower(s.nome) = lower('{known_name}')"
            )

        if known_name and any(token in lowered for token in ["liquido", "remuneracao", "remunera", "vencimento", "desconto"]):
            return (
                "SELECT s.nome, f.competencia, f.vencimentos, f.descontos, f.liquido "
                "FROM tb_servidores s "
                "JOIN tb_folha_pagamento f ON s.matricula_hash = f.matricula_hash "
                f"WHERE lower(s.nome) = lower('{known_name}') "
                "ORDER BY f.competencia DESC"
            )

        if "orgao" in lowered and any(token in lowered for token in ["media", "média", "liquido"]):
            return (
                "SELECT s.orgao, ROUND(AVG(f.liquido), 2) AS media_liquido "
                "FROM tb_servidores s "
                "JOIN tb_folha_pagamento f ON s.matricula_hash = f.matricula_hash "
                "GROUP BY s.orgao "
                "ORDER BY media_liquido DESC"
            )

        if any(token in lowered for token in ["maiores", "top", "ranking"]):
            return (
                "SELECT s.nome, s.orgao, f.competencia, f.liquido "
                "FROM tb_servidores s "
                "JOIN tb_folha_pagamento f ON s.matricula_hash = f.matricula_hash "
                "ORDER BY f.liquido DESC "
                "LIMIT 10"
            )

        return (
            "SELECT s.nome, s.orgao, f.competencia, f.vencimentos, f.descontos, f.liquido "
            "FROM tb_servidores s "
            "JOIN tb_folha_pagamento f ON s.matricula_hash = f.matricula_hash "
            "ORDER BY f.competencia DESC, s.nome ASC "
            "LIMIT 10"
        )

    def _generate_answer_mock(self, question: str, query_result: QueryResult) -> str:
        if not query_result.rows:
            return (
                "Nenhum dado retornou para a pergunta informada. "
                "A resposta deve ser revisada por operador humano antes de uso administrativo."
            )

        preview = rows_to_markdown_table(query_result)
        return (
            f"Pergunta processada em modo controlado ({self.settings.runtime_mode_label}).\n\n"
            f"SQL executado com sucesso e {query_result.row_count} linha(s) retornada(s).\n\n"
            f"Resumo dos dados:\n{preview}\n\n"
            "Resposta de apoio analitico. Exige revisao humana antes de qualquer uso administrativo."
        )