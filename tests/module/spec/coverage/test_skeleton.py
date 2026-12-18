from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.coverage.coverage import SpecCoverage
from hscaffold.module.spec.exception import SESpecOwnerFolderMissing
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecCoverageSkeleton:
    COVERAGE = "docs/harness/retro-specs/coverage/F4.md"
    ROUTES = (
        "from fastapi import APIRouter\n"
        "\n"
        "router = APIRouter()\n"
        "\n"
        '@router.get("/v1/items")\n'
        "def list_items() -> None: ...\n"
        "\n"
        '@router.post("/v1/items")\n'
        "def create_item() -> None: ...\n"
    )
    NEW_ROUTE = '\n@router.delete("/v1/items")\ndef delete_item() -> None: ...\n'
    TYPESCRIPT_ROUTER = "export const routes = [\n  { path: '/about', component: About },\n]\n"

    def _project(self, tmp_path: Path, language: str = "python") -> CheckProject:
        project = CheckProject(tmp_path)
        config = (
            "project:\n  name: demo\n"
            f"languages:\n- {language}\n"
            "git:\n  host: github\n"
            "project-management:\n  tool: none\n"
            "ai-tools:\n- id: claude-code\n  scope: project\n"
            "modules:\n  specs: true\n"
            "specs:\n  owners:\n    src: F4\n"
        )
        (project.root / "harness.yaml").write_text(config, encoding="utf-8")
        source = project.root / "src" / ("router.ts" if language == "typescript" else "api.py")
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(self.TYPESCRIPT_ROUTER if language == "typescript" else self.ROUTES, encoding="utf-8")
        return project

    def _flow(self, project: CheckProject) -> SpecCoverage:
        project.probe = TtyProbe(interactive=False)
        return SpecCoverage(project.roots(), console=TerminalConsole(probe=project.probe))

    def _rows(self, project: CheckProject) -> List[str]:
        text = (project.root / self.COVERAGE).read_text(encoding="utf-8")
        return [line for line in text.splitlines() if line.startswith("| route ") or line.startswith("| screen ")]

    def test_the_skeleton_writes_the_coverage_file_and_says_how_many_rows_it_added(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)

        code = self._flow(project).skeleton("F4")

        assert code == ExitCode.SUCCESS
        assert (project.root / self.COVERAGE).is_file()
        assert project.probe.output.getvalue() == f"{self.COVERAGE}: 2 rows added.\n"
        assert len(self._rows(project)) == 2

    def test_a_second_run_leaves_the_bytes_of_every_file_unchanged(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._flow(project).skeleton("F4")
        before = project.snapshot()

        code = self._flow(project).skeleton("F4")

        assert code == ExitCode.SUCCESS
        assert project.probe.output.getvalue() == f"{self.COVERAGE}: 0 rows added.\n"
        assert project.snapshot() == before

    def test_a_second_run_keeps_the_cells_a_person_filled(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._flow(project).skeleton("F4")
        path = project.root / self.COVERAGE
        lines = path.read_text(encoding="utf-8").splitlines()
        index = next(number for number, line in enumerate(lines) if line.startswith("| route | GET /v1/items"))
        lines[index] = lines[index].removesuffix("|  |") + "| UC-F4-01, BR-F4-01 |"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        before = path.read_bytes()

        self._flow(project).skeleton("F4")

        assert path.read_bytes() == before
        assert "| UC-F4-01, BR-F4-01 |" in path.read_text(encoding="utf-8")

    def test_a_new_route_adds_one_row_at_the_end_and_nothing_else_changes(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._flow(project).skeleton("F4")
        path = project.root / self.COVERAGE
        before = path.read_text(encoding="utf-8")
        source = project.root / "src" / "api.py"
        source.write_text(self.ROUTES + self.NEW_ROUTE, encoding="utf-8")

        code = self._flow(project).skeleton("F4")

        after = path.read_text(encoding="utf-8")
        assert code == ExitCode.SUCCESS
        assert project.probe.output.getvalue().endswith(f"{self.COVERAGE}: 1 rows added.\n")
        assert after.startswith(before)
        assert len(self._rows(project)) == 3
        assert self._rows(project)[-1].startswith("| route | DELETE /v1/items |")

    def test_a_kind_no_pack_scans_is_listed_as_not_scanned(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, language="typescript")

        code = self._flow(project).skeleton("F4")

        text = (project.root / self.COVERAGE).read_text(encoding="utf-8")
        assert code == ExitCode.SUCCESS
        assert "**Not scanned:** job, event, state\n" in text
        assert "**Scanned:** route, screen\n" in text

    @pytest.mark.parametrize("owner", ["F9", "T07"])
    def test_an_unknown_owner_is_refused_and_nothing_is_written(self, tmp_path: Path, owner: str) -> None:
        project = self._project(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecOwnerFolderMissing) as raised:
            self._flow(project).skeleton(owner)

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before
