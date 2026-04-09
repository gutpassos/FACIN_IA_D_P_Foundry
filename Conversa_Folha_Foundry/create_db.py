from __future__ import annotations

import hashlib
import sqlite3

import pandas as pd

from config import get_settings


def mask_cpf(value: str) -> str:
    digits = "".join(ch for ch in str(value) if ch.isdigit())
    if len(digits) < 2:
        return "***.***.***-**"
    return f"***.***.***-{digits[-2:]}"


def hash_matricula(value: str) -> str:
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:16]


def build_database() -> None:
    settings = get_settings()
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)

    if settings.db_path.exists():
        settings.db_path.unlink()

    schema_sql = settings.schema_path.read_text(encoding="utf-8")
    dataframe = pd.read_csv(settings.source_csv_path, encoding="latin-1")
    dataframe["cpf_mascarado"] = dataframe["cpf"].map(mask_cpf)
    dataframe["matricula_hash"] = dataframe["matricula"].map(hash_matricula)

    servidores = (
        dataframe[["nome", "cpf_mascarado", "matricula_hash", "orgao", "cargo"]]
        .drop_duplicates()
        .sort_values(["nome", "orgao"]) 
    )
    folha = dataframe[["matricula_hash", "competencia", "vencimentos", "descontos", "liquido"]].copy()

    conn = sqlite3.connect(settings.db_path)
    try:
        conn.executescript(schema_sql)
        servidores.to_sql("tb_servidores", conn, if_exists="append", index=False)
        folha.to_sql("tb_folha_pagamento", conn, if_exists="append", index=False)
        conn.commit()
    finally:
        conn.close()

    masked_export = dataframe[
        ["nome", "cpf_mascarado", "matricula_hash", "orgao", "cargo", "competencia", "vencimentos", "descontos", "liquido"]
    ]
    masked_export.to_csv(settings.masked_csv_path, index=False, encoding="utf-8")


if __name__ == "__main__":
    build_database()
    print("Banco Foundry criado com sucesso.")