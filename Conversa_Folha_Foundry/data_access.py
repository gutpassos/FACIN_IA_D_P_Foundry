from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path


ALLOWED_TABLES = {"tb_servidores", "tb_folha_pagamento"}
FORBIDDEN_SQL_TOKENS = {
    " insert ",
    " update ",
    " delete ",
    " drop ",
    " alter ",
    " pragma ",
    " attach ",
    " detach ",
    " create ",
    " replace ",
    " truncate ",
}


@dataclass(slots=True)
class QueryResult:
    sql_query: str
    columns: list[str]
    rows: list[tuple]
    truncated: bool

    @property
    def row_count(self) -> int:
        return len(self.rows)


def validate_select_query(sql_query: str) -> str:
    normalized = " ".join(sql_query.strip().split())
    lowered = f" {normalized.lower().rstrip(';')} "

    if not normalized:
        raise ValueError("SQL vazio.")
    if not lowered.startswith(" select "):
        raise ValueError("Somente consultas SELECT sao permitidas.")
    if "--" in lowered or "/*" in lowered or "*/" in lowered:
        raise ValueError("Comentarios SQL nao sao permitidos.")
    if ";" in normalized.rstrip(";"):
        raise ValueError("Multiplas instrucoes SQL nao sao permitidas.")

    for token in FORBIDDEN_SQL_TOKENS:
        if token in lowered:
            raise ValueError(f"Token SQL bloqueado detectado: {token.strip()}.")

    referenced_tables = set(re.findall(r"(?:from|join)\s+([a-zA-Z_][\w]*)", lowered))
    if not referenced_tables:
        raise ValueError("Nenhuma tabela valida foi identificada na consulta.")
    if not referenced_tables.issubset(ALLOWED_TABLES):
        raise ValueError("A consulta referencia tabelas nao autorizadas.")

    return normalized.rstrip(";")


def execute_select_query(db_path: Path, sql_query: str, max_rows: int) -> QueryResult:
    if not db_path.exists():
        raise FileNotFoundError(f"Banco de dados nao encontrado em {db_path}.")

    validated_query = validate_select_query(sql_query)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()
        cursor.execute(validated_query)
        fetched_rows = cursor.fetchmany(max_rows + 1)
        truncated = len(fetched_rows) > max_rows
        effective_rows = fetched_rows[:max_rows]
        columns = [description[0] for description in cursor.description or []]
        rows = [tuple(row[column] for column in columns) for row in effective_rows]
        return QueryResult(
            sql_query=validated_query,
            columns=columns,
            rows=rows,
            truncated=truncated,
        )
    finally:
        conn.close()


def rows_to_markdown_table(result: QueryResult) -> str:
    if not result.rows:
        return "Nenhum registro retornado pela consulta."

    header = " | ".join(result.columns)
    divider = " | ".join(["---"] * len(result.columns))
    body = [" | ".join(map(str, row)) for row in result.rows]
    suffix = ["... resultado truncado para controle operacional."] if result.truncated else []
    return "\n".join([header, divider, *body, *suffix])