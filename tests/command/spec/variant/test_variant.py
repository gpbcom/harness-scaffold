from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

import pytest
import yaml

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.spec import SpecCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.module.document.heading.heading import DocumentHeading

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
SCREENS = "docs/specs/02-functional/f06-customers/screens"


class TestSpecVariant:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, gui: bool = True) -> Path:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec variant tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        if gui:
            data["gui"] = {"interfaces": [{"name": "backoffice", "kind": "web"}]}
        (project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        self._write(project, "docs/specs/README.md", "# 🏠 Specifications\n")
        self._write(project, "docs/specs/02-functional/README.md", "# 🧩 Functional capabilities\n")
        self._write(project, "docs/specs/02-functional/f06-customers/README.md", "# 👥 F6 Customers\n")
        contents = "\n".join(["| | ID | Page | Status |", "| --- | --- | --- | --- |"])
        self._write(project, f"{SCREENS}/README.md", f"# 🖥️ Screens\n\n## Contents\n\n{contents}\n")
        return project

    def _write(self, project: Path, relative: str, text: str) -> None:
        path = project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _snapshot(self, folder: Path) -> Dict[str, Optional[bytes]]:
        return {
            path.relative_to(folder).as_posix(): path.read_bytes() if path.is_file() else None
            for path in sorted(folder.rglob("*"))
        }

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "new", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def test_a_screen_gets_its_id_and_its_path_is_printed_on_one_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "s", "--owner", "F6", "--title", "Customer list")
        assert code == 0, output
        lines = output.strip().splitlines()
        assert len(lines) == 1
        identifier, path = lines[0].split(" ")
        assert identifier == "S-F6-01"
        assert path.startswith(f"{SCREENS}/s-f6-01-")
        assert (project / path).is_file()

    def test_with_no_interface_a_screen_exits_two_says_so_and_changes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, gui=False)
        before = self._snapshot(project)
        code, output = self._run(capsys, monkeypatch, "s", "--owner", "F6", "--title", "Customer list")
        assert code == 2
        assert "no graphical interface declared" in output.lower()
        assert self._snapshot(project) == before

    def test_the_list_variant_gives_a_page_with_the_list_sections(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(
            capsys, monkeypatch, "s", "--owner", "F6", "--title", "Customer list", "--variant", "list"
        )
        assert code == 0, output
        page = (project / output.strip().split(" ")[1]).read_text(encoding="utf-8")
        words = [DocumentHeading().words(line) for line in page.splitlines()]
        for heading in ("## Columns", "## Filters", "## Sorting", "## Bulk actions"):
            assert heading in words

    def test_an_unknown_variant_exits_two_and_changes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, _output = self._run(
            capsys, monkeypatch, "s", "--owner", "F6", "--title", "Customer list", "--variant", "grid"
        )
        assert code == 2
        assert self._snapshot(project) == before

    def test_the_variant_help_is_the_pinned_one(self) -> None:
        assert SpecCommand.VARIANT_HELP == "Variant of a screen page: list for a list view."
