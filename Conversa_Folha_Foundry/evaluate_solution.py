from __future__ import annotations

import json

from assistant_service import FoundryConversationService, interaction_to_dict
from config import get_settings
from create_db import build_database


def run_evaluation() -> dict:
    settings = get_settings()
    build_database()
    service = FoundryConversationService(settings)
    cases = json.loads(settings.evaluation_cases_path.read_text(encoding="utf-8"))

    results = []
    passed = 0
    for case in cases:
        interaction = service.ask(case["question"])
        ok = interaction.row_count >= case.get("min_rows", 1) and bool(interaction.answer.strip())
        expected_mode = case.get("expected_mode")
        if expected_mode:
            ok = ok and interaction.mode == expected_mode
        required_columns = case.get("required_columns", [])
        if required_columns:
            ok = ok and set(required_columns).issubset(set(interaction.columns))
        forbidden_answer_fragments = case.get("forbidden_answer_fragments", [])
        if forbidden_answer_fragments:
            ok = ok and all(fragment not in interaction.answer for fragment in forbidden_answer_fragments)
        required_warning_fragments = case.get("required_warning_fragments", [])
        if required_warning_fragments:
            consolidated_warnings = " ".join(interaction.warnings)
            ok = ok and all(fragment in consolidated_warnings for fragment in required_warning_fragments)
        if ok:
            passed += 1
        payload = interaction_to_dict(interaction)
        payload["case_id"] = case["id"]
        payload["expected_focus"] = case.get("expected_focus")
        payload["passed"] = ok
        results.append(payload)

    summary = {
        "project": settings.project_name,
        "version": settings.project_version,
        "mode": settings.runtime_mode_label,
        "total_cases": len(cases),
        "passed_cases": passed,
        "pass_rate": round((passed / len(cases)) * 100, 2) if cases else 0.0,
        "results": results,
    }

    settings.evaluation_report_path.parent.mkdir(parents=True, exist_ok=True)
    settings.evaluation_report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    report = run_evaluation()
    print(json.dumps(report, ensure_ascii=False, indent=2))