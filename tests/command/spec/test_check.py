from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import pytest
import yaml

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.check import SpecCheckCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
PAGE = "02-functional/f04-specifications/business-rules/br-f4-01-a-rule.md"
SECTIONS = ["Statement", "Why", "Examples", "Applies to", "Exceptions", "Configurable", "Open questions"]


class TestSpecCheckCommand:
    def _write_harness(self, folder: Path) -> None:
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec check tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        (folder / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _write_tree(self, root: Path, blank: str = "") -> Path:
        rules = root / "02-functional" / "f04-specifications" / "business-rules"
        rules.mkdir(parents=True)
        (root / "README.md").write_text("# 🏠 Specifications\n\n**Status:** ✅ specified\n", encoding="utf-8")
        (root / "02-functional" / "README.md").write_text(
            "🏠 [Specifications](../README.md) › 🧩 Functional capabilities\n\n"
            "# 🧩 Functional capabilities\n\n**Status:** ✅ specified\n\n---\n\n⬆️ [Up](../README.md)\n",
            encoding="utf-8",
        )
        (root / "02-functional" / "f04-specifications" / "README.md").write_text(
            "🏠 [Specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › "
            "📚 F4 Specifications\n\n"
            "# 📚 F4 Specifications\n\n**Status:** ✅ specified\n\n---\n\n⬆️ [Up](../README.md)\n",
            encoding="utf-8",
        )
        (rules / "README.md").write_text(
            "🏠 [Specifications](../../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 Business rules\n\n"
            "# 📏 Business rules\n\n**Status:** ✅ specified\n\n## Contents\n\n"
            "| | ID | Page | Status |\n|---|---|---|---|\n"
            "| 📏 | BR-F4-01 | [A rule](br-f4-01-a-rule.md) | ✅ |\n\n---\n\n⬆️ [Up](../README.md)\n",
            encoding="utf-8",
        )
        body = "".join(f"## {name}\n\n{'' if name == blank else 'Written.'}\n\n" for name in SECTIONS)
        (rules / "br-f4-01-a-rule.md").write_text(
            "🏠 [Specifications](../../../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-01 A rule\n\n"
            f"# 📏 BR-F4-01 A rule\n\n**Status:** ✅ specified\n\n{body}---\n\n⬆️ [Up](README.md)\n",
            encoding="utf-8",
        )
        return rules / "br-f4-01-a-rule.md"

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, specs: str = "docs/specs") -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        self._write_harness(project)
        (project / specs).mkdir(parents=True)
        return project

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "check", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def test_a_clean_tree_exits_zero_and_prints_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._write_tree(project / "docs" / "specs")
        code, output = self._run(capsys, monkeypatch)
        assert code == 0, output
        assert output == ""

    def test_a_blank_section_exits_one_and_prints_the_page_and_the_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        page = self._write_tree(project / "docs" / "specs", blank="Why")
        line = page.read_text(encoding="utf-8").splitlines().index("## Why") + 1
        code, output = self._run(capsys, monkeypatch)
        assert code == 1, output
        assert "FAIL" in output
        assert PAGE in output
        assert f"line {line}" in output

    def test_a_folder_that_does_not_exist_exits_two_and_names_the_setting(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        (tmp_path / "project" / "docs" / "specs").rmdir()
        code, output = self._run(capsys, monkeypatch)
        assert code == 2
        assert "specs.folder" in output

    def test_the_folder_option_checks_that_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, specs="specs")
        self._write_tree(project / "specs", blank="Why")
        code, output = self._run(capsys, monkeypatch, "--folder", "specs")
        assert code == 1, output
        assert PAGE in output

    def test_a_missing_harness_file_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._write_tree(project / "docs" / "specs")
        (project / "harness.yaml").unlink()
        code, _output = self._run(capsys, monkeypatch)
        assert code == 2

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("NAME", "check"),
            ("HELP", "Check the specifications: sections, IDs, links, navigation and flowcharts."),
            ("FOLDER_HELP", "Folder of the specifications, docs/specs when omitted."),
        ],
    )
    def test_the_names_and_helps_are_the_pinned_ones(self, name: str, expected: Optional[str]) -> None:
        assert getattr(SpecCheckCommand, name) == expected
