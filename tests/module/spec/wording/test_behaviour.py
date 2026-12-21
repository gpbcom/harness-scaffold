from __future__ import annotations

import io
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.wording.selection.selection import WordingSelection
from tests.module.spec.check.helpers import CheckProject


class TestWordingBehaviour:
    TECHNICAL = "03-technical/t01-engine-core"
    REQUIREMENTS = f"{TECHNICAL}/requirements"
    PAGES: Dict[str, Tuple[str, str]] = {
        "req-t01-01-should-respond": ("REQ-T01-01", "The engine SHOULD respond quickly."),
        "req-t01-02-to-be-decided": ("REQ-T01-02", "TBD"),
        "req-t01-03-tool-is-fast": ("REQ-T01-03", "The tool is fast."),
    }
    WARNING = re.compile(r"^WARN {2}(?P<check>wording|measure) {2}(?P<page>\S+):(?P<line>\d+) {2}.+$", re.MULTILINE)

    def _project(self, tmp_path: Path) -> CheckProject:
        project = CheckProject(tmp_path, populate=False)
        project.FOLDERS = {
            **CheckProject.FOLDERS,
            "03-technical": ("🛠️", "Technical capabilities"),
            self.TECHNICAL: ("⚙️", "T1 Engine core"),
            self.REQUIREMENTS: ("📌", "Requirements"),
        }
        for stem, (spec_id, _) in self.PAGES.items():
            name = stem.split("-", 3)[3].replace("-", " ").capitalize()
            project.items.append((f"{self.REQUIREMENTS}/{stem}.md", "requirement", "📌", spec_id, name))
        project._write_tree()
        for item in project.items[-len(self.PAGES) :]:
            stem = item[0].rsplit("/", 1)[1].removesuffix(".md")
            project.write(item[0], project._page(item, self.PAGES[stem][1]))
        return project

    def _console(self, monkeypatch: pytest.MonkeyPatch, tty: bool) -> Tuple[TerminalConsole, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("")
        monkeypatch.setattr(out, "isatty", lambda: tty)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        environment = {"COLUMNS": "120", "TERM": "xterm-256color", "NO_COLOR": "1"}
        return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys)), out, keys

    def _run(
        self,
        project: CheckProject,
        monkeypatch: pytest.MonkeyPatch,
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
        enabled: Optional[List[ClarificationCheck]] = None,
        asking: bool = True,
    ) -> Tuple[ExitCode, str]:
        console, out, _ = self._console(monkeypatch, tty=False)
        checks = [] if not asking else WordingSelection().checks(enabled)
        flow = SpecCheck(project.roots(), console=console, report_format=report_format, checks=checks)
        return flow.check(), out.getvalue()

    def _break_a_link(self, project: CheckProject) -> None:
        project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")

    @pytest.mark.parametrize(("broken", "expected"), [(False, ExitCode.SUCCESS), (True, ExitCode.FAILURE)])
    def test_only_the_structural_findings_decide_the_exit_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, broken: bool, expected: ExitCode
    ) -> None:
        project = self._project(tmp_path)
        if broken:
            self._break_a_link(project)

        without, _ = self._run(project, monkeypatch, asking=False)
        code, text = self._run(project, monkeypatch)

        assert self.WARNING.search(text) is not None
        assert without == expected
        assert code == expected

    def test_no_file_of_the_project_changes(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path)
        before = project.snapshot()

        self._run(project, monkeypatch)
        self._run(project, monkeypatch, report_format=SpecReportFormat.JSON)

        assert project.snapshot() == before

    def test_with_no_terminal_each_question_is_a_warning_line_naming_its_page_and_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)

        code, text = self._run(project, monkeypatch)

        warnings = [(m["check"], m["page"], int(m["line"])) for m in self.WARNING.finditer(text)]
        pages = {page for _, page, _ in warnings}
        assert code == ExitCode.SUCCESS
        assert "Question" not in text
        assert {check for check, _, _ in warnings} == {"wording", "measure"}
        assert all(any(page.endswith(f"{stem}.md") for page in pages) for stem in self.PAGES)
        assert all(line >= 1 for _, _, line in warnings)

    def test_the_json_holds_the_wording_and_measure_questions_apart_from_the_findings(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)

        code, raw = self._run(project, monkeypatch, report_format=SpecReportFormat.JSON)

        data: Dict[str, List[Dict[str, JsonValue]]] = json.loads(raw)
        questions = data["questions"]
        assert code == ExitCode.SUCCESS
        assert sorted(data) == ["findings", "questions"]
        assert data["findings"] == []
        assert {item["check"] for item in questions} == {"wording", "measure"}
        assert all(isinstance(item["page"], str) and isinstance(item["line"], int) for item in questions)
        assert {item["mode"] for item in questions} == {"warning"}

    def test_with_only_the_wording_check_enabled_no_question_has_the_measure_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)

        _, raw = self._run(
            project, monkeypatch, report_format=SpecReportFormat.JSON, enabled=[ClarificationCheck.WORDING]
        )

        questions = json.loads(raw)["questions"]
        assert len(questions) >= 1
        assert {item["check"] for item in questions} == {"wording"}
