from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Union

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer
from tests.module.spec.check.refusal.helpers import RefusalProject


class TestJsonRefusal:
    def test_json_asks_nothing_lists_both_questions_and_fails(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, persona=True, pair=True)
        before = project.snapshot()

        code, raw, keys = project.session(monkeypatch, answers="k\nk\n", report_format=SpecReportFormat.JSON)

        data: Dict[str, List[Dict[str, JsonValue]]] = json.loads(raw)
        assert code == ExitCode.FAILURE
        assert sorted(data) == ["findings", "questions"]
        assert data["findings"] == []
        assert sorted((item["check"], item["page"], item["finding"]) for item in data["questions"]) == [
            ("duplicate", project.CUSTOMER, project.DUPLICATE_FINDING),
            ("usage", project.UNCITED, project.USAGE_FINDING),
        ]
        assert keys.tell() == 0
        assert project.snapshot() == before
        assert "Result" not in raw
        assert raw.strip() == json.dumps(data, sort_keys=True, indent=2, ensure_ascii=True)

    @pytest.mark.parametrize(
        ("answers", "expected", "listed"),
        [
            ({"usage": ClarificationAnswer.KEEP}, ExitCode.FAILURE, ["duplicate"]),
            ({"duplicate": 2}, ExitCode.FAILURE, ["usage"]),
            ({"usage": ClarificationAnswer.KEEP, "duplicate": 2}, ExitCode.SUCCESS, []),
        ],
    )
    def test_json_fails_while_one_question_has_no_option_picked(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        answers: Dict[str, Union[int, ClarificationAnswer]],
        expected: ExitCode,
        listed: List[str],
    ) -> None:
        project = RefusalProject(tmp_path, persona=True, pair=True)
        project.record(monkeypatch, answers)

        code, raw, _ = project.session(monkeypatch, interactive=False, report_format=SpecReportFormat.JSON)

        assert code == expected
        assert [item["check"] for item in json.loads(raw)["questions"]] == listed
