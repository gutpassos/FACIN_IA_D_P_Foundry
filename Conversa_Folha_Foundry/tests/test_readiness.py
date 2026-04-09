from __future__ import annotations

import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from assess_readiness import run_readiness_assessment


def test_readiness_report_reflects_controls() -> None:
    report = run_readiness_assessment()
    assert report["weighted_score"] >= 4.0
    assert report["checks"]["bloqueio_cpf_bruto"] is True
    assert report["checks"]["suite_pytest"] is True