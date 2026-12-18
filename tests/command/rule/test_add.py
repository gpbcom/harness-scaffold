from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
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
PAGES = ".harness/rules/pages"
BROKEN_FILE = f"{PAGES}/examples/RULE-1/broken/controller.py"
CLEAN_FILE = f"{PAGES}/examples/RULE-1/clean/controller.py"
DRAFT_YAML = """\
title: Controllers never run SQL
statement: A controller calls a service and never runs SQL itself.
why: SQL in a controller cannot be reused or tested on its own.
check: A pattern flags the word SELECT in a controller.
scope:
  paths: ["src/*.py"]
  languages: [python]
severity: error
enforcers:
  - kind: pattern
    what: Flags SQL text in a controller.
    pattern:
      expression: "SELECT "
broken:
  name: controller.py
  text: "rows = run('SELECT * FROM users')\\n"
clean:
  name: controller.py
  text: "rows = service.users()\\n"
"""
PASSING_BROKEN_DRAFT_YAML = DRAFT_YAML.replace("rows = run('SELECT * FROM users')", "rows = service.users()")


class TestRuleAddCommand:
    def _invoke(self, arguments: List[str], environment: Optional[Dict[str, str]] = None) -> Result:
        application = HscaffoldCommand().application()
        variables = {**ENVIRONMENT, **(environment if environment else {})}
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=variables, input="")

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        (tmp_path / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        (tmp_path / "CLAUDE.md").write_text("# Demo\n\nRules are in the index.\n", encoding="utf-8")
        (tmp_path / ".claude" / "rules").mkdir(parents=True)
        (tmp_path / ".claude" / "rules" / "index.md").write_text("# Rules\n", encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        return tmp_path

    def _draft(self, folder: Path, text: str = DRAFT_YAML) -> Path:
        path = folder / "draft.yaml"
        path.write_text(text, encoding="utf-8")
        return path

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes]]:
        return [
            (str(path.relative_to(folder)), b"" if path.is_dir() else path.read_bytes())
            for path in sorted(folder.rglob("*"))
        ]

    def test_the_add_help_texts_are_pinned(self) -> None:
        assert RuleCommand.ADD_HELP == "Save a drafted rule once it proves itself and you approve it."
        assert RuleCommand.DRAFT_HELP == "YAML file of the drafted rule."
        assert RuleCommand.YES_HELP == "Save without asking. Only a person may pass it."

    def test_the_group_help_lists_add_beside_new_enforce_and_check(self) -> None:
        result = self._invoke(["rule", "--help"])
        assert result.exit_code == 0
        for expected in ("new", "enforce", "check", "add"):
            assert expected in result.output

    def test_the_add_help_names_the_yes_option(self) -> None:
        result = self._invoke(["rule", "add", "--help"])
        assert result.exit_code == 0
        assert "--yes" in result.output
        assert "DRAFT" in result.output

    def test_a_proved_draft_with_yes_is_saved_and_the_check_passes(
        self, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        draft = self._draft(tmp_path_factory.mktemp("draft"))
        result = self._invoke(["rule", "add", str(draft), "--yes"])
        assert result.exit_code == 0
        assert (project / ".harness" / "rules" / "pages" / "RULE-1.md").is_file()
        assert (project / ".harness" / "rules" / "pages" / "RULE-1.yaml").is_file()
        assert (project / ".harness" / "rules" / "index.md").is_file()
        assert "RULE-1" in (project / ".harness" / "rules" / "enforcement.json").read_text(encoding="utf-8")
        assert self._invoke(["rule", "check"]).exit_code == 0

    def test_without_yes_and_with_no_terminal_the_preview_is_shown_and_nothing_is_written(
        self, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        draft = self._draft(tmp_path_factory.mktemp("draft"))
        before = self._snapshot(project)
        result = self._invoke(["rule", "add", str(draft)])
        assert result.exit_code == 1
        assert "rule add" in result.output
        assert f"{PAGES}/RULE-1.md" in result.output
        assert "Nothing written" in result.output
        assert self._snapshot(project) == before

    def test_a_draft_that_does_not_prove_itself_exits_1_and_names_the_example(
        self, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        draft = self._draft(tmp_path_factory.mktemp("draft"), PASSING_BROKEN_DRAFT_YAML)
        before = self._snapshot(project)
        result = self._invoke(["rule", "add", str(draft), "--yes"])
        assert result.exit_code == 1
        assert BROKEN_FILE in result.output
        assert self._snapshot(project) == before

    def test_yes_from_an_agent_is_refused_and_nothing_is_written(
        self, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        draft = self._draft(tmp_path_factory.mktemp("draft"))
        before = self._snapshot(project)
        result = self._invoke(["rule", "add", str(draft), "--yes"], {"HSCAFFOLD_AGENT": "1"})
        assert result.exit_code not in (0, 2)
        assert self._snapshot(project) == before

    def test_a_project_file_that_breaks_the_rule_makes_it_a_warning_with_its_backlog(
        self, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        (project / "src").mkdir()
        (project / "src" / "legacy.py").write_text("rows = run('SELECT * FROM old')\n", encoding="utf-8")
        draft = self._draft(tmp_path_factory.mktemp("draft"))
        result = self._invoke(["rule", "add", str(draft), "--yes"])
        assert result.exit_code == 0
        rule_file = (project / ".harness" / "rules" / "pages" / "RULE-1.yaml").read_text(encoding="utf-8")
        assert "severity: warning" in rule_file
        assert "backlog" in rule_file
        assert "src/legacy.py" in rule_file
