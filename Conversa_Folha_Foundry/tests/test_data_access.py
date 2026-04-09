from __future__ import annotations

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from data_access import validate_select_query


def test_validate_select_query_blocks_non_select() -> None:
    try:
        validate_select_query("DELETE FROM tb_servidores")
    except ValueError as exc:
        assert "Somente consultas SELECT" in str(exc)
    else:
        raise AssertionError("A consulta DELETE deveria ser bloqueada.")


def test_validate_select_query_accepts_allowed_tables() -> None:
    sql = "SELECT nome, orgao FROM tb_servidores"
    assert validate_select_query(sql) == sql