from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from tests.module.spec.check.helpers import CheckProject

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
SOURCE = "src/app.py"
COVERAGE = "docs/harness/retro-specs/coverage/F4.md"
ROUTE = (
    "from fastapi import FastAPI\n\n"
    "app = FastAPI()\n\n\n"
    '@app.get("/items")\n'
    "def list_items() -> None:\n"
    "    return None\n"
)


class TestRetroCommand:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CheckProject:
        project = CheckProject(tmp_path)
        config = project.root / "harness.yaml"
        config.write_text(
            config.read_text(encoding="utf-8") + "specs:\n  owners:\n    src: F4\n",
            encoding="utf-8",
        )
        (project.root / "src").mkdir()
        (project.root / SOURCE).write_text(ROUTE, encoding="utf-8")
        monkeypatch.chdir(project.root)
        monkeypatch.setenv("HOME", str(project.home))
        monkeypatch.setenv("USERPROFILE", str(project.home))
        return project

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "retro", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def _fill(self, project: CheckProject) -> None:
        path = project.root / COVERAGE
        lines: List[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("| route"):
                cells = line.strip().strip("|").split("|")
                cells[-1] = " UC-F4-01 "
                line = "|" + "|".join(cells) + "|"
            lines.append(line)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_inventory_lists_a_route_of_a_source_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "inventory")
        assert code == 0, output
        assert "route" in output
        assert SOURCE in output

    def test_inventory_with_json_prints_valid_json(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "inventory", "--json")
        assert code == 0, output
        items = json.loads(output)
        assert [item["kind"] for item in items] == ["route"]
        assert items[0]["file"] == SOURCE

    def test_the_skeleton_then_check_fails_on_the_empty_cell_and_passes_once_it_is_filled(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "skeleton", "--owner", "F4")
        assert code == 0, output
        assert (project.root / COVERAGE).is_file()
        code, output = self._run(capsys, monkeypatch, "check", "--owner", "F4")
        assert code == 1, output
        assert "FAIL" in output
        assert "empty" in output
        self._fill(project)
        code, output = self._run(capsys, monkeypatch, "check", "--owner", "F4")
        assert code == 0, output
        assert output == ""

    def test_new_creates_a_page_for_the_owner(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "new", "br", "--owner", "F4", "--title", "A drawn rule")
        assert code == 0, output
        pages = list(project.docs.rglob("br-f4-03-*.md"))
        assert len(pages) == 1
        assert "BR-F4-03" in output

    def test_gate_with_an_unknown_base_exits_two_and_names_the_base(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "gate", "--base", "no-such-base")
        assert code == 2
        assert "no-such-base" in output

    def test_findings_writes_the_page_of_the_date(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        journal = {
            "reports": [
                {
                    "owner": "F4",
                    "role": "writer",
                    "probable-bugs": [{"source": SOURCE, "text": "The route returns nothing."}],
                }
            ]
        }
        (project.root / "journal.json").write_text(json.dumps(journal), encoding="utf-8")
        code, output = self._run(capsys, monkeypatch, "findings", "journal.json", "--date", "2026-01-02")
        assert code == 0, output
        page = project.root / "docs" / "harness" / "retro-specs" / "runs" / "2026-01-02.md"
        assert page.is_file()
        assert "The route returns nothing." in page.read_text(encoding="utf-8")

    @pytest.mark.parametrize("command", ["inventory", "check"])
    def test_an_unknown_owner_exits_two(
        self, command: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, command, "--owner", "F9")
        assert code == 2, output

    def test_the_skeleton_with_no_owner_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, _output = self._run(capsys, monkeypatch, "skeleton")
        assert code == 2
