from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.lifecycle.company.company import CompanyCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.conftest import local_source  # noqa: F401
from tests.module.lifecycle.uninstall.helpers import snapshot


class TestCompanyCommand:
    ENVIRONMENT: ClassVar[Dict[str, str]] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
    HARNESS_YAML: ClassVar[str] = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
"""

    def _nothing(self) -> None:
        return None

    def _invoke(self, arguments: List[str]) -> Result:
        app = typer.Typer(add_completion=False)
        app.callback()(self._nothing)
        CompanyCommand().register(app)
        return CliRunner().invoke(app, arguments, env=self.ENVIRONMENT, input="")

    def _project(self, folder: Path, monkeypatch: pytest.MonkeyPatch, extends: str = "") -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        text = self.HARNESS_YAML + (f"extends: {extends}\n" if extends else "")
        (folder / "harness.yaml").write_text(text, encoding="utf-8")
        monkeypatch.chdir(folder)
        return folder

    def _extending_project(
        self, request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> Path:
        """A project that pins version 1.0.0 of a company configuration whose source also has a newer 1.1.0."""
        company = request.getfixturevalue("local_source")("acme").with_manifest("company", "acme", ">=0,<100")
        company.with_file("harness.yaml", "").tag("1.0.0").tag("1.1.0")
        project = self._project(tmp_path / "project", monkeypatch, extends=f"{company.url}@1.0.0")
        packs = PackSource(project)
        packs.install(asyncio.run(packs.preview(PackKind.COMPANY, company.url, "1.0.0")))
        return project

    def test_the_company_command_is_a_lifecycle_command(self) -> None:
        assert isinstance(CompanyCommand(), LifecycleCommand)
        assert CompanyCommand.NAME == "company"

    def test_the_callback_is_the_bound_update(self) -> None:
        command = CompanyCommand()
        assert command.callback() == command.update

    def test_company_alone_prints_its_help_with_the_update_sub_command(self) -> None:
        output = " ".join(self._invoke(["company"]).output.split())
        assert CompanyCommand.HELP in output
        assert "update" in output

    def test_the_help_of_company_update_lists_the_rollback_option(self) -> None:
        result = self._invoke(["company", "update", "--help"])
        assert result.exit_code == ExitCode.SUCCESS
        assert "--rollback" in result.output

    @pytest.mark.parametrize("options", [[], ["--rollback"]])
    def test_company_update_without_extends_leaves_with_a_failure_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, options: List[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = snapshot(project)
        result = self._invoke(["company", "update", *options])
        assert isinstance(result.exception, SystemExit)
        assert result.exit_code != ExitCode.SUCCESS
        assert snapshot(project) == before

    def test_company_update_without_a_terminal_writes_nothing(
        self, request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._extending_project(request, tmp_path, monkeypatch)
        before = snapshot(project)
        result = self._invoke(["company", "update"])
        assert result.exit_code == ExitCode.CANCELLED
        assert snapshot(project) == before

    def test_the_rollback_option_reaches_the_update_which_finds_no_previous_pin(
        self, request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._extending_project(request, tmp_path, monkeypatch)
        before = snapshot(project)
        result = self._invoke(["company", "update", "--rollback"])
        assert isinstance(result.exception, SystemExit)
        assert result.exit_code not in (ExitCode.SUCCESS, ExitCode.CANCELLED)
        assert snapshot(project) == before
