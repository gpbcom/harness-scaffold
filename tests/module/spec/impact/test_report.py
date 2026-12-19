from __future__ import annotations

# Standard library imports
import json
import logging
import re
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecImpactFormat
from tests.module.spec.impact.helpers import ImpactProject


class TestReport:
    ID = "BR-F4-01"
    ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
    KEYS = {"kind", "path", "line", "ids", "task"}

    def _project(self, tmp_path: Path) -> ImpactProject:
        """Return a project cited once by each kind."""
        project = ImpactProject(tmp_path)
        project.cite(project.USE_CASE, self.ID)
        project.write_ticket("T1.01", f"# T1.01\n\n{self.ID}\n")
        project.write_plan("T1.01", [{"id": "K02", "title": "Tests", "brief": f"Test {self.ID}."}])
        project.write_file("tests/test_a.py", f"# {self.ID}\n")
        project.write_file("src/a.py", f"# {self.ID}\n")
        return project

    def _raw(self, output: str) -> List[Dict[str, JsonValue]]:
        return json.loads(output)

    def _items(self, output: str) -> List[SpecCitation]:
        return [SpecCitation.model_validate(item) for item in self._raw(output)]

    def _text_of(self, project: ImpactProject, item: SpecCitation) -> str:
        return project.row(item.path, item.line, item.kind.value, ", ".join(item.ids), item.task)

    def test_each_kind_has_its_line_and_the_task_names_its_task(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        plan = "docs/tickets/T1.01/PLAN.md"

        _, output = project.run_impact([self.ID])

        assert output.splitlines() == [
            project.row(
                f"docs/specs/{project.USE_CASE}",
                project.line_of_text(f"docs/specs/{project.USE_CASE}", self.ID),
                "page",
                self.ID,
            ),
            project.row("docs/tickets/T1.01/TICKET.md", 3, "ticket", self.ID),
            project.row(plan, project.line_of_text(plan, f"Test {self.ID}."), "task", self.ID, "K02"),
            project.row("tests/test_a.py", 1, "test", self.ID),
            project.row("src/a.py", 1, "file", self.ID),
        ]
        assert f"line {project.line_of_text(plan, f'Test {self.ID}.')}  task  {self.ID} in K02" in output

    def test_plain_mode_has_no_header(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        _, output = project.run_impact([self.ID])

        assert "Impact of" not in output
        assert output.startswith("docs/specs/")

    @pytest.mark.parametrize("width", [60, 79])
    def test_under_80_columns_the_path_is_alone_and_the_rest_goes_below_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, width: int
    ) -> None:
        project = self._project(tmp_path)
        project.terminal(monkeypatch, width)
        plan = "docs/tickets/T1.01/PLAN.md"
        task_line = project.line_of_text(plan, f"Test {self.ID}.")

        project.run_impact([self.ID])

        assert project.stream.getvalue().splitlines()[2:6] == [
            "docs/tickets/T1.01/TICKET.md",
            f"  line 3  ticket  {self.ID}",
            plan,
            f"  line {task_line}  task  {self.ID} in K02",
        ]

    def test_at_80_columns_a_citation_stays_on_one_line(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path)
        project.terminal(monkeypatch, 80)

        project.run_impact([self.ID])

        assert (
            project.row("docs/tickets/T1.01/TICKET.md", 3, "ticket", self.ID) in project.stream.getvalue().splitlines()
        )

    def test_a_rich_terminal_prints_a_header_with_the_ids_and_the_count(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path)
        project.terminal(monkeypatch, 120, plain=False)

        project.run_impact([self.ID, "BR-F4-02"])

        shown = " ".join(self.ANSI.sub("", project.stream.getvalue()).split())
        assert "Impact of BR-F4-01, BR-F4-02" in shown
        assert "5 citations" in shown

    def test_the_json_holds_the_same_items_as_the_text_in_the_same_order(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        _, text = project.run_impact([self.ID])
        project.console = None

        _, output = project.run_impact([self.ID], SpecImpactFormat.JSON)

        items = self._items(output)
        assert [self._text_of(project, item) for item in items] == text.splitlines()
        assert [item.kind.value for item in items] == ["page", "ticket", "task", "test", "file"]

    def test_each_json_item_has_the_five_keys_and_a_task_only_for_a_task(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        _, output = project.run_impact([self.ID], SpecImpactFormat.JSON)

        for item in self._raw(output):
            assert set(item) == self.KEYS
            assert item["ids"] == [self.ID]
            assert isinstance(item["line"], int)
            assert item["task"] == ("K02" if item["kind"] == "task" else None)

    def test_nothing_cited_gives_an_empty_json_array(self, tmp_path: Path) -> None:
        project = ImpactProject(tmp_path)

        _, output = project.run_impact([self.ID], SpecImpactFormat.JSON)

        assert json.loads(output) == []
        assert output.strip() == "[]"

    def test_an_unreadable_ticket_leaves_valid_json_and_the_warning_only_in_the_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        project = self._project(tmp_path)
        broken = project.write_bytes("docs/tickets/T1.02/TICKET.md", b"# \xff\xfe " + self.ID.encode() + b"\n")

        with caplog.at_level(logging.WARNING):
            _, output = project.run_impact([self.ID], SpecImpactFormat.JSON)

        assert len(self._items(output)) == 5
        assert broken not in output
        assert any(broken in record.getMessage() and record.levelno == logging.WARNING for record in caplog.records)
