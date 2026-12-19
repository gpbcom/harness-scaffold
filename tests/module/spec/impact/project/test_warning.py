from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import List, Union

import pytest

from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.project.project import ProjectCitations
from hscaffold.module.spec.impact.search.search import IdSearch


class TestWarning:
    SPEC_ID = "BR-F4-01"

    def _write(self, root: Path, relative: str, data: Union[str, bytes]) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))

    def _broken_plan(self, line: str) -> str:
        return f"# Plan\n\n{line}\n\n```json\n[ {{ broken\n```\n"

    def _project(self, root: Path) -> ProjectCitations:
        return ProjectCitations(root, "docs/specs", IdSearch([self.SPEC_ID]))

    def _paths(self, citations: List[SpecCitation]) -> List[str]:
        return sorted(c.path for c in citations)

    def test_a_ticket_file_that_is_not_utf8_adds_one_warning_and_the_rest_is_listed(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/TICKET.md", b"\xff\xfe " + self.SPEC_ID.encode("utf-8") + b"\n")
        self._write(tmp_path, "docs/tickets/T1.02/TICKET.md", f"{self.SPEC_ID}\n")
        self._write(tmp_path, "src/a.py", f"{self.SPEC_ID}\n")
        project = self._project(tmp_path)
        citations = project.of_project()
        assert self._paths(citations) == ["docs/tickets/T1.02/TICKET.md", "src/a.py"]
        assert project.warnings == ["Cannot read docs/tickets/T1.01/TICKET.md. Its citations are not listed."]

    def test_a_broken_plan_holding_the_id_adds_one_warning_and_its_lines_are_tickets(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/PLAN.md", self._broken_plan(f"About {self.SPEC_ID}."))
        project = self._project(tmp_path)
        citations = project.of_project()
        assert [(c.kind, c.path, c.line) for c in citations] == [
            (SpecCitationKind.TICKET, "docs/tickets/T1.01/PLAN.md", 3)
        ]
        assert project.warnings == [
            "Cannot read the tasks of docs/tickets/T1.01/PLAN.md. Its lines are listed as the ticket's."
        ]

    def test_a_broken_plan_without_the_id_adds_no_warning(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/PLAN.md", self._broken_plan("Nothing cited."))
        project = self._project(tmp_path)
        assert project.of_project() == []
        assert project.warnings == []

    @pytest.mark.skipif(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), reason="Needs rights.")
    def test_a_ticket_folder_without_the_read_right_adds_one_warning_and_the_rest_is_listed(
        self, tmp_path: Path
    ) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/TICKET.md", f"{self.SPEC_ID}\n")
        self._write(tmp_path, "src/a.py", f"{self.SPEC_ID}\n")
        locked = tmp_path / "docs" / "tickets" / "T1.01"
        locked.chmod(0)
        try:
            project = self._project(tmp_path)
            citations = project.of_project()
        finally:
            locked.chmod(0o755)
        assert self._paths(citations) == ["src/a.py"]
        assert project.warnings == ["Cannot read docs/tickets/T1.01. Its citations are not listed."]

    def test_the_warnings_are_empty_when_all_is_read(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/a.py", f"{self.SPEC_ID}\n")
        project = self._project(tmp_path)
        project.of_project()
        assert project.warnings == []

    def test_the_warnings_are_sorted(self, tmp_path: Path) -> None:
        for ticket in ("T1.03", "T1.01", "T1.02"):
            self._write(tmp_path, f"docs/tickets/{ticket}/TICKET.md", b"\xff\xfe\n")
        project = self._project(tmp_path)
        project.of_project()
        assert len(project.warnings) == 3
        assert project.warnings == sorted(project.warnings)

    def test_the_warnings_are_reset_by_each_walk(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/TICKET.md", b"\xff\xfe\n")
        project = self._project(tmp_path)
        project.of_project()
        project.of_project()
        assert len(project.warnings) == 1

    def test_each_warning_is_logged_at_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        self._write(tmp_path, "docs/tickets/T1.01/TICKET.md", b"\xff\xfe\n")
        project = self._project(tmp_path)
        with caplog.at_level(logging.DEBUG):
            project.of_project()
        records = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert [r.getMessage() for r in records] == project.warnings
