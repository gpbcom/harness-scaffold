from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.rule.rule import RuleCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  rules: true
"""
WHY = "A test written second proves nothing."
NEW_ARGUMENTS = [
    "rule",
    "new",
    "Tests come first",
    "--statement",
    "Write the tests before the code.",
    "--why",
    WHY,
    "--check",
    "A reviewer reads the order of the commits.",
    "--non-interactive",
]
ENFORCE_ARGUMENTS = ["rule", "enforce", "RULE-1", "--kind", "test", "--path", "check.py", "--what", "Runs the check."]


class TestRuleCommand:
    def _invoke(self, arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input="")

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        (tmp_path / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        (tmp_path / "check.py").write_text("print('ok')\n", encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        return tmp_path

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes, int]]:
        entries = []
        for path in sorted(folder.rglob("*")):
            data = b"" if path.is_dir() else path.read_bytes()
            entries.append((str(path.relative_to(folder)), data, path.stat().st_mtime_ns))
        return entries

    def test_the_rule_command_is_a_lifecycle_command(self) -> None:
        assert isinstance(RuleCommand(), LifecycleCommand)
        assert RuleCommand.NAME == "rule"

    def test_the_callback_is_the_bound_check(self) -> None:
        command = RuleCommand()
        assert command.callback() == command.check

    def test_register_adds_a_group_named_rule_with_its_help(self) -> None:
        app = typer.Typer(add_completion=False)
        RuleCommand().register(app)
        groups = {group.name: group for group in app.registered_groups}
        assert "rule" in groups
        assert groups["rule"].help == RuleCommand.HELP

    def test_the_group_help_lists_new_enforce_and_check(self) -> None:
        result = self._invoke(["rule", "--help"])
        assert result.exit_code == 0
        for expected in ("new", "enforce", "check"):
            assert expected in result.output

    def test_a_new_rule_writes_its_index_and_its_page(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path, monkeypatch)
        result = self._invoke(NEW_ARGUMENTS)
        assert result.exit_code == 0
        assert (project / ".harness" / "rules" / "index.md").is_file()
        assert (project / ".harness" / "rules" / "pages" / "RULE-1.md").is_file()

    def test_new_without_why_in_non_interactive_mode_fails_and_asks_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        arguments = [argument for argument in NEW_ARGUMENTS if argument not in ("--why", WHY)]
        result = self._invoke(arguments)
        assert result.exit_code != 0
        assert result.exception is not None
        assert not (project / ".harness" / "rules" / "pages" / "RULE-1.md").exists()

    def test_check_names_an_unenforced_rule_and_enforce_clears_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path, monkeypatch)
        assert self._invoke(NEW_ARGUMENTS).exit_code == 0
        unenforced = self._invoke(["rule", "check"])
        assert unenforced.exit_code != 0
        assert "RULE-1" in unenforced.output
        assert self._invoke(ENFORCE_ARGUMENTS).exit_code == 0
        assert self._invoke(["rule", "check"]).exit_code == 0

    def test_a_second_check_changes_no_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path, monkeypatch)
        assert self._invoke(NEW_ARGUMENTS).exit_code == 0
        assert self._invoke(ENFORCE_ARGUMENTS).exit_code == 0
        assert self._invoke(["rule", "check"]).exit_code == 0
        before = self._snapshot(project)
        assert self._invoke(["rule", "check"]).exit_code == 0
        assert self._snapshot(project) == before
