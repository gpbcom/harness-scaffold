from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.coverage.coverage import SpecCoverage
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecCoverageCheck:
    COVERAGE = "docs/harness/retro-specs/coverage/F4.md"
    OTHER = "docs/harness/retro-specs/coverage/T01.md"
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
    WORKER = (
        "from fastapi import APIRouter\n"
        "\n"
        "router = APIRouter()\n"
        "\n"
        '@router.get("/v1/jobs")\n'
        "def list_jobs() -> None: ...\n"
    )
    LINE = re.compile(
        r"^FAIL {2}(?P<file>\S+) {2}line (?P<line>\d+) {2}(?P<state>\S+) {2}(?P<kind>\S+) "
        r"(?P<item>.+?): (?P<reason>.*)$"
    )

    def _project(self, tmp_path: Path) -> CheckProject:
        project = CheckProject(tmp_path)
        config = (
            "project:\n  name: demo\n"
            "languages:\n- python\n"
            "git:\n  host: github\n"
            "project-management:\n  tool: none\n"
            "ai-tools:\n- id: claude-code\n  scope: project\n"
            "modules:\n  specs: true\n"
            "specs:\n  owners:\n    src/api: F4\n    src/worker: T01\n"
        )
        (project.root / "harness.yaml").write_text(config, encoding="utf-8")
        self._source(project, "src/api/routes.py", self.ROUTES)
        return project

    def _source(self, project: CheckProject, relative: str, text: str) -> None:
        path = project.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _flow(self, project: CheckProject) -> SpecCoverage:
        project.probe = TtyProbe(interactive=False)
        return SpecCoverage(project.roots(), console=TerminalConsole(probe=project.probe))

    def _ready(self, tmp_path: Path) -> CheckProject:
        project = self._project(tmp_path)
        self._flow(project).skeleton("F4")
        return project

    def _fill(self, project: CheckProject, item: str, cell: str, coverage: Optional[str] = None) -> None:
        path = project.root / (coverage or self.COVERAGE)
        lines = path.read_text(encoding="utf-8").splitlines()
        index = next(number for number, line in enumerate(lines) if f"| {item} |" in line)
        lines[index] = lines[index].removesuffix("|  |") + f"| {cell} |"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _fill_all(self, project: CheckProject) -> None:
        self._fill(project, "GET /v1/items", "UC-F4-01, BR-F4-01")
        self._fill(project, "POST /v1/items", "🚫 not specified: D1")

    def _row_line(self, project: CheckProject, item: str, coverage: Optional[str] = None) -> int:
        text = (project.root / (coverage or self.COVERAGE)).read_text(encoding="utf-8")
        return next(number for number, line in enumerate(text.splitlines(), start=1) if f"| {item} |" in line)

    def _run(self, project: CheckProject, owner: Optional[str] = None, summary: bool = False) -> Tuple[ExitCode, str]:
        code = self._flow(project).check(owner=owner, summary=summary)
        return code, project.probe.output.getvalue()

    def _parsed(self, output: str) -> List[Tuple[str, int, str, str, str, str]]:
        result: List[Tuple[str, int, str, str, str, str]] = []
        for text in output.splitlines():
            match = self.LINE.match(text)
            assert match is not None, f"Not a finding line: {text!r}"
            result.append(
                (match["file"], int(match["line"]), match["state"], match["kind"], match["item"], match["reason"])
            )
        return result

    def test_nothing_is_printed_and_the_exit_code_is_0_when_every_cell_is_valid(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_an_empty_cell_gives_one_finding_with_its_file_line_state_and_reason(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill(project, "POST /v1/items", "UC-F4-01")
        row = self._row_line(project, "GET /v1/items")

        code, output = self._run(project)

        assert code == ExitCode.FAILURE
        assert output == (
            f"FAIL  {self.COVERAGE}  line {row}  empty  route GET /v1/items: the Covered by cell is empty.\n"
        )

    def test_an_unknown_id_gives_one_invalid_finding_that_names_it(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill(project, "GET /v1/items", "UC-F4-01, UC-F9-99")
        self._fill(project, "POST /v1/items", "UC-F4-01")
        row = self._row_line(project, "GET /v1/items")

        code, output = self._run(project)

        found = self._parsed(output)
        assert code == ExitCode.FAILURE
        assert len(found) == 1
        assert found[0][:5] == (self.COVERAGE, row, "invalid", "route", "GET /v1/items")
        assert "UC-F9-99" in found[0][5]

    def test_a_row_whose_item_left_the_code_gives_one_stale_finding_and_no_other(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill(project, "GET /v1/items", "UC-F4-01")
        row = self._row_line(project, "POST /v1/items")
        self._source(project, "src/api/routes.py", self.ROUTES.split('@router.post("/v1/items")')[0])

        code, output = self._run(project)

        found = self._parsed(output)
        assert code == ExitCode.FAILURE
        assert [entry[:5] for entry in found] == [(self.COVERAGE, row, "stale", "route", "POST /v1/items")]

    def test_an_item_with_no_row_gives_one_missing_finding_on_line_1(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)
        self._source(
            project, "src/api/routes.py", self.ROUTES + '\n@router.delete("/v1/items")\ndef gone() -> None: ...\n'
        )

        code, output = self._run(project)

        found = self._parsed(output)
        assert code == ExitCode.FAILURE
        assert [entry[:5] for entry in found] == [(self.COVERAGE, 1, "missing", "route", "DELETE /v1/items")]

    def test_a_line_that_moved_alone_is_no_finding(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)
        self._source(project, "src/api/routes.py", "\n\n\n" + self.ROUTES)

        code, output = self._run(project)

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_no_owner_checks_every_coverage_file(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)
        self._source(project, "src/worker/routes.py", self.WORKER)
        (project.docs / "03-technical" / "t01-base").mkdir(parents=True)
        (project.docs / "03-technical" / "t01-base" / "README.md").write_text("# T01\n", encoding="utf-8")
        self._flow(project).skeleton("T01")

        code, output = self._run(project)

        found = self._parsed(output)
        assert code == ExitCode.FAILURE
        assert [(entry[0], entry[2], entry[4]) for entry in found] == [(self.OTHER, "empty", "GET /v1/jobs")]

    def test_an_owner_checks_only_its_own_coverage_file(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)
        self._source(project, "src/worker/routes.py", self.WORKER)
        (project.docs / "03-technical" / "t01-base").mkdir(parents=True)
        (project.docs / "03-technical" / "t01-base" / "README.md").write_text("# T01\n", encoding="utf-8")
        self._flow(project).skeleton("T01")

        code, output = self._run(project, owner="F4")

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_an_owner_with_no_coverage_file_gives_a_finding_that_names_the_skeleton_command(
        self, tmp_path: Path
    ) -> None:
        project = self._project(tmp_path)

        code, output = self._run(project, owner="F4")

        found = self._parsed(output)
        assert code == ExitCode.FAILURE
        assert [entry[:5] for entry in found] == [
            (self.COVERAGE, 1, "missing", "route", "GET /v1/items"),
            (self.COVERAGE, 1, "missing", "route", "POST /v1/items"),
        ]
        assert all("hscaffold spec retro skeleton --owner F4" in entry[5] for entry in found)

    def test_an_owner_with_no_coverage_file_and_no_item_gives_nothing(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        (project.root / "src" / "api" / "routes.py").unlink()

        code, output = self._run(project, owner="F4")

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_the_summary_gives_one_line_per_owner_when_every_cell_is_valid(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill_all(project)

        code, output = self._run(project, summary=True)

        assert code == ExitCode.SUCCESS
        assert output == "F4\t2 covered\t0 empty\t0 invalid\t0 missing\t0 stale\n"

    def test_the_summary_counts_each_state_and_keeps_the_exit_code(self, tmp_path: Path) -> None:
        project = self._ready(tmp_path)
        self._fill(project, "GET /v1/items", "UC-F9-99")
        self._source(
            project, "src/api/routes.py", self.ROUTES + '\n@router.delete("/v1/items")\ndef gone() -> None: ...\n'
        )

        code, output = self._run(project, owner="F4", summary=True)

        assert code == ExitCode.FAILURE
        assert output == "F4\t0 covered\t1 empty\t1 invalid\t1 missing\t0 stale\n"
