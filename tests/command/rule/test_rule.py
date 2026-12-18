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
SMALL_BUDGET_YAML = (
    HARNESS_YAML
    + """\
rules:
  budget:
    session-bytes: 10
"""
)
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
        (tmp_path / "CLAUDE.md").write_text("# Demo\n\nRules are in the index.\n", encoding="utf-8")
        (tmp_path / ".claude" / "rules").mkdir(parents=True)
        (tmp_path / ".claude" / "rules" / "index.md").write_text("# Rules\n", encoding="utf-8")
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

    def test_the_group_help_lists_budget(self) -> None:
        result = self._invoke(["rule", "--help"])
        assert result.exit_code == 0
        assert "budget" in result.output

    def test_the_budget_help_texts_are_pinned(self) -> None:
        assert RuleCommand.BUDGET_HELP == "Measure what every session loads against its byte budget."
        assert (
            RuleCommand.CHECK_HELP
            == "Check that every rule has its page, its index entry and an enforcer, and the byte budget."
        )

    def test_budget_prints_the_total_the_index_and_both_limits(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._project(tmp_path, monkeypatch)
        result = self._invoke(["rule", "budget"])
        assert result.exit_code == 0
        assert "rule budget: project: demo" in result.output
        assert "Budget bytes loaded by every session" in result.output
        assert "index " in result.output
        assert "all loaded files " in result.output
        assert "(default)" in result.output
        assert "What every session loads is within the budget." in result.output

    def test_budget_fails_and_names_claude_md_when_it_goes_over_the_limit(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        (project / "harness.yaml").write_text(SMALL_BUDGET_YAML, encoding="utf-8")
        result = self._invoke(["rule", "budget"])
        assert result.exit_code == 1
        assert "CLAUDE.md" in result.output
        assert "FAIL" in result.output
        assert "Exit code 1." in result.output

    def test_budget_prints_no_rule_table(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._project(tmp_path, monkeypatch)
        assert self._invoke(NEW_ARGUMENTS).exit_code == 0
        result = self._invoke(["rule", "budget"])
        assert result.exit_code == 0
        assert "RULE-1" not in result.output

    def test_a_second_budget_changes_no_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._project(tmp_path, monkeypatch)
        assert self._invoke(["rule", "budget"]).exit_code == 0
        before = self._snapshot(project)
        assert self._invoke(["rule", "budget"]).exit_code == 0
        assert self._snapshot(project) == before
