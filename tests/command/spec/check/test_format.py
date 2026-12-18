from __future__ import annotations

import json
from pathlib import Path
from typing import Tuple

import pytest
import yaml

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.spec import SpecCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
PAGE = "02-functional/f04-specifications/business-rules/br-f4-01-a-rule.md"
SECTIONS = ["Statement", "Why", "Examples", "Applies to", "Exceptions", "Configurable", "Open questions"]


class TestSpecCheckFormat:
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
    ) -> Tuple[int, str, str]:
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
        return code, captured.out, captured.err

    def test_json_on_a_clean_tree_exits_zero_with_two_empty_lists(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._write_tree(project / "docs" / "specs")
        code, out, err = self._run(capsys, monkeypatch, "--format", "json")
        assert code == 0, out + err
        assert json.loads(out) == {"findings": [], "questions": []}

    def test_json_on_a_blank_section_exits_one_with_one_finding_and_no_question(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        page = self._write_tree(project / "docs" / "specs", blank="Why")
        line = page.read_text(encoding="utf-8").splitlines().index("## Why") + 1
        code, out, err = self._run(capsys, monkeypatch, "--format", "json")
        assert code == 1, out + err
        report = json.loads(out)
        assert report["questions"] == []
        assert len(report["findings"]) == 1
        finding = report["findings"][0]
        assert sorted(finding) == ["check", "line", "message", "page"]
        assert finding["page"].endswith(PAGE)
        assert finding["line"] == line
        assert finding["check"]
        assert finding["message"]

    def test_text_and_no_option_give_the_same_output_and_exit_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._write_tree(project / "docs" / "specs", blank="Why")
        plain = self._run(capsys, monkeypatch)
        text = self._run(capsys, monkeypatch, "--format", "text")
        assert plain[0] == 1, plain
        assert text == plain

    def test_an_unknown_format_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._write_tree(project / "docs" / "specs")
        code, out, err = self._run(capsys, monkeypatch, "--format", "xml")
        assert code == 2, out + err

    def test_the_option_is_shown_by_the_help_of_spec_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "--help")
        assert code == 0, out + err
        assert "--format" in out

    def test_the_format_help_is_the_pinned_one(self) -> None:
        assert SpecCommand.FORMAT_HELP == "Format of the report: text, or json, which asks nothing."
