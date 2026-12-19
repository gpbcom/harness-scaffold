from __future__ import annotations

import json
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.project.project import ProjectCitations
from hscaffold.module.spec.impact.search.search import IdSearch


class TestProjectCitations:
    SPEC_ID = "BR-F4-01"

    def _write(self, root: Path, relative: str, text: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def _plan(self, brief: str) -> str:
        tasks = [{"id": "A1", "title": "Task", "agent": "sonnet", "depends_on": [], "files": [], "brief": brief}]
        return "# Plan\n\n```json\n" + json.dumps(tasks, indent=2) + "\n```\n"

    def _project(self, root: Path) -> ProjectCitations:
        return ProjectCitations(root, "docs/specs", IdSearch([self.SPEC_ID]))

    def _citations(self, root: Path) -> List[SpecCitation]:
        return self._project(root).of_project()

    @pytest.mark.parametrize(
        "relative",
        [
            "docs/tickets/T1.02/TICKET.md",
            "docs/tickets/T1.02/notes/extra.txt",
            "docs/tickets/T1.02/tests-evidences/a.md",
        ],
    )
    def test_a_file_below_a_ticket_folder_is_a_ticket(self, tmp_path: Path, relative: str) -> None:
        self._write(tmp_path, relative, f"intro\nsee {self.SPEC_ID}\n")
        citations = self._citations(tmp_path)
        assert [(c.kind, c.path, c.line, c.ids) for c in citations] == [
            (SpecCitationKind.TICKET, relative, 2, [self.SPEC_ID])
        ]

    def test_a_task_of_a_plan_is_a_task_and_never_a_ticket(self, tmp_path: Path) -> None:
        self._write(tmp_path, "docs/tickets/T1.02/PLAN.md", self._plan(f"Follow {self.SPEC_ID}."))
        citations = self._citations(tmp_path)
        assert citations
        assert {c.kind for c in citations} == {SpecCitationKind.TASK}
        assert {c.task for c in citations} == {"A1"}
        assert {c.path for c in citations} == {"docs/tickets/T1.02/PLAN.md"}

    @pytest.mark.parametrize(
        "relative",
        [
            "tests/test_a.py",
            "src/a/__tests__/b.ts",
            "frontend/e2e/c.ts",
            "pkg/a_test.go",
            "src/b.test.ts",
            "src/b.spec.ts",
        ],
    )
    def test_a_test_file_is_a_test(self, tmp_path: Path, relative: str) -> None:
        self._write(tmp_path, relative, f"covers {self.SPEC_ID}\n")
        citations = self._citations(tmp_path)
        assert [(c.kind, c.path, c.line) for c in citations] == [(SpecCitationKind.TEST, relative, 1)]

    @pytest.mark.parametrize(
        "relative",
        [
            "src/a.py",
            "README.md",
            "docs/guide.md",
            "docs/tickets/LESSONS.md",
            ".github/workflows/ci.yml",
            "docs/specs/mockup.html",
        ],
    )
    def test_any_other_file_is_a_file(self, tmp_path: Path, relative: str) -> None:
        self._write(tmp_path, relative, f"one\ntwo\n{self.SPEC_ID}\n")
        citations = self._citations(tmp_path)
        assert [(c.kind, c.path, c.line) for c in citations] == [(SpecCitationKind.FILE, relative, 3)]

    def test_the_path_is_relative_with_slashes(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/deep/er/a.py", f"{self.SPEC_ID}\n")
        assert [c.path for c in self._citations(tmp_path)] == ["src/deep/er/a.py"]

    def test_a_file_with_windows_line_ends_gives_the_right_line(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/a.py", f"one\r\ntwo\r\n{self.SPEC_ID}\r\nfour\r\n")
        assert [c.line for c in self._citations(tmp_path)] == [3]

    def test_nothing_citing_the_id_gives_an_empty_list(self, tmp_path: Path) -> None:
        self._write(tmp_path, "src/a.py", "nothing here\n")
        self._write(tmp_path, "docs/tickets/T1.02/TICKET.md", "nothing here\n")
        assert self._citations(tmp_path) == []

    @pytest.mark.parametrize(
        ("relative", "kind"),
        [
            ("docs/tickets/T1.02/TICKET.md", SpecCitationKind.TICKET),
            ("docs/tickets/T1.02/sub/x.py", SpecCitationKind.TICKET),
            ("tests/test_a.py", SpecCitationKind.TEST),
            ("src/a/e2e/x.ts", SpecCitationKind.TEST),
            ("pkg/a-test.go", SpecCitationKind.TEST),
            ("src/a.py", SpecCitationKind.FILE),
            ("docs/tickets/LESSONS.md", SpecCitationKind.FILE),
        ],
    )
    def test_kind_of_gives_the_kind_of_a_path(self, tmp_path: Path, relative: str, kind: SpecCitationKind) -> None:
        assert self._project(tmp_path).kind_of(relative) == kind
