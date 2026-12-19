from __future__ import annotations

from pathlib import Path
from typing import List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.rule.pack import RulePackCommand
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
RULE = "TEAM-1"
REASON = "Generated code."


class TestRulePackCommand:
    def _invoke(self, arguments: List[str]) -> Result:
        application = HscaffoldCommand().application()
        return CliRunner().invoke(application, arguments, prog_name="hscaffold", env=ENVIRONMENT, input="")

    def _source(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LocalSource:
        make = RulePackProject.trust(tmp_path, monkeypatch)
        source = RulePackProject.fill(make("team-rules"), {RULE: "forbidden"})
        return source.tag("v1.0.0")

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> RulePackProject:
        project = RulePackProject(tmp_path / "project")
        project.write("CLAUDE.md", "# Demo\n")
        project.write(".claude/rules/index.md", "# Rules\n")
        monkeypatch.chdir(project.root)
        return project

    def _installed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> RulePackProject:
        source = self._source(tmp_path, monkeypatch)
        project = self._project(tmp_path, monkeypatch)
        assert self._invoke(["rule", "pack", "add", source.url, "--yes"]).exit_code == 0
        return project

    def test_the_rule_help_lists_pack_with_new_enforce_and_check(self) -> None:
        result = self._invoke(["rule", "--help"])
        assert result.exit_code == 0
        for expected in (RulePackCommand.NAME, "new", "enforce", "check"):
            assert expected in result.output

    def test_the_pack_help_lists_the_four_commands(self) -> None:
        result = self._invoke(["rule", "pack", "--help"])
        assert result.exit_code == 0
        for expected in ("add", "off", "update", "remove"):
            assert expected in result.output

    def test_adding_a_pack_with_yes_installs_it_and_the_check_passes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        source = self._source(tmp_path, monkeypatch)
        project = self._project(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", "add", source.url, "--yes"])
        assert result.exit_code == 0
        assert project.snapshot() != before
        assert self._invoke(["rule", "check"]).exit_code == 0

    def test_adding_a_pack_with_nobody_to_answer_prints_the_preview_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        source = self._source(tmp_path, monkeypatch)
        project = self._project(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", "add", source.url])
        assert result.exit_code == 1
        assert RULE in result.output
        assert project.snapshot() == before

    def test_turning_a_rule_off_without_a_reason_fails_and_changes_no_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._installed(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", "off", RULE])
        assert result.exit_code == 1
        assert project.snapshot() == before

    def test_turning_a_rule_off_with_a_reason_removes_the_rule(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._installed(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", "off", RULE, "--reason", REASON])
        assert result.exit_code == 0
        after = project.snapshot()
        assert after != before
        assert not [path for path in after if path.endswith(f".harness/rules/pages/{RULE}.md")]
        assert self._invoke(["rule", "check"]).exit_code == 0

    def test_updating_a_pack_with_no_newer_version_ends_with_zero(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._installed(tmp_path, monkeypatch)
        result = self._invoke(["rule", "pack", "update", "team-rules", "--yes"])
        assert result.exit_code == 0

    def test_removing_a_pack_ends_with_zero(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = self._installed(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", "remove", "team-rules", "--yes"])
        assert result.exit_code == 0
        assert project.snapshot() != before

    @pytest.mark.parametrize("command", ["update", "remove"])
    def test_an_unknown_pack_name_does_not_end_with_zero(
        self, command: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = project.snapshot()
        result = self._invoke(["rule", "pack", command, "no-such-pack", "--yes"])
        assert result.exit_code != 0
        assert project.snapshot() == before
