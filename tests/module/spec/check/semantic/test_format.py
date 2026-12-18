from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.check.check import SpecCheck
from tests.module.spec.check.helpers import CheckProject
from tests.module.spec.check.semantic.stand_in_check import StandInCheck


class TestFormat:
    PAGE = "02-functional/f04-specifications/use-cases/uc-f4-09-vérifier-été.md"
    QUESTION_KEYS = [
        "answer",
        "answered-at",
        "applied",
        "check",
        "finding",
        "id",
        "line",
        "mode",
        "options",
        "page",
        "recommended",
        "text-digest",
    ]

    def _console(
        self, monkeypatch: pytest.MonkeyPatch, answers: str = ""
    ) -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO(answers)
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment = {"COLUMNS": "120", "TERM": "xterm-256color"}
        return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys)), out, keys

    def _findings(self, project: CheckProject) -> List[ClarificationFinding]:
        return [
            StandInCheck.a_finding(project.RULE_ONE, project.line_of(project.RULE_ONE, "# "), '"quickly" is vague.'),
            StandInCheck.a_finding(self.PAGE, 3, "« rapide » est vague."),
        ]

    def _json(
        self, project: CheckProject, monkeypatch: pytest.MonkeyPatch, checks: List[StandInCheck]
    ) -> Tuple[ExitCode, str, io.StringIO]:
        console, out, keys = self._console(monkeypatch, answers="1\n1\n")
        flow = SpecCheck(project.roots(), console=console, report_format=SpecReportFormat.JSON, checks=checks)
        return flow.check(), out.getvalue(), keys

    def _break_a_link(self, project: CheckProject) -> None:
        project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")

    def test_the_json_holds_the_findings_and_the_questions_apart(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        self._break_a_link(project)
        _, text = project.run()
        expected = project.findings(text)

        _, raw, _ = self._json(project, monkeypatch, [StandInCheck(self._findings(project))])

        data: Dict[str, List[Dict[str, JsonValue]]] = json.loads(raw)
        assert sorted(data) == ["findings", "questions"]
        assert [(item["page"], item["line"], item["check"], item["message"]) for item in data["findings"]] == expected
        assert all(sorted(item) == ["check", "line", "message", "page"] for item in data["findings"])
        assert len(data["questions"]) == 2
        assert all(sorted(item) == self.QUESTION_KEYS for item in data["questions"])
        assert [item["id"] for item in data["questions"]] == ["Q-001", "Q-002"]
        assert {item["mode"] for item in data["questions"]} == {"warning"}

    def test_the_json_asks_nothing_writes_no_file_and_prints_nothing_but_the_object(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        before = project.snapshot()

        code, raw, keys = self._json(project, monkeypatch, [StandInCheck(self._findings(project))])

        assert code == ExitCode.SUCCESS
        assert keys.tell() == 0
        assert project.snapshot() == before
        assert json.loads(raw)["findings"] == []
        assert raw.lstrip().startswith("{")
        assert raw.rstrip().endswith("}")
        assert "Question" not in raw
        assert "Checking" not in raw

    @pytest.mark.parametrize("broken", [False, True])
    def test_the_code_is_the_same_in_json_as_in_text(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, broken: bool
    ) -> None:
        project = CheckProject(tmp_path)
        if broken:
            self._break_a_link(project)
        text_code, _ = project.run()

        code, _, _ = self._json(project, monkeypatch, [StandInCheck(self._findings(project))])

        assert code == text_code
        assert code == (ExitCode.FAILURE if broken else ExitCode.SUCCESS)

    def test_a_page_name_outside_ascii_survives_in_the_json(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)

        _, raw, _ = self._json(project, monkeypatch, [StandInCheck(self._findings(project))])

        assert "é" not in raw
        pages = [item["page"] for item in json.loads(raw)["questions"]]
        assert self.PAGE in pages
        assert "« rapide » est vague." in [item["finding"] for item in json.loads(raw)["questions"]]

    def test_a_crash_of_a_semantic_check_still_leaves_json_that_parses(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        self._break_a_link(project)
        code, _ = project.run()

        json_code, raw, _ = self._json(project, monkeypatch, [StandInCheck(error=RuntimeError("boom"))])

        data = json.loads(raw)
        assert json_code == code
        assert data["questions"] == []
        assert len(data["findings"]) >= 1

    def test_the_json_is_written_with_sorted_keys_and_an_indent_of_2(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)

        _, raw, _ = self._json(project, monkeypatch, [StandInCheck(self._findings(project))])

        data = json.loads(raw)
        assert raw.strip() == json.dumps(data, sort_keys=True, indent=2, ensure_ascii=True)
