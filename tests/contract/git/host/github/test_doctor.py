from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, Iterator, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import HostResolver
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.contract.git.host.github.replay.server import GitHubReplay
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_toolset import FixedToolset
from tests.module.lifecycle.tty import TtyProbe

USER: Dict[str, JsonValue] = {"login": "octocat", "id": 1, "type": "User", "name": "monalisa octocat"}


class TestDoctor:
    @pytest.fixture
    def served(self, request: pytest.FixtureRequest) -> Iterator[GitHubReplay]:
        headers: Dict[str, str] = request.param
        exchange: Dict[str, JsonValue] = {
            "method": "GET",
            "path": "/api/v3/user",
            "status": 200,
            "headers": dict(headers),
            "body": USER,
            "repeat": True,
        }
        server = GitHubReplay([exchange])
        server.listen()
        yield server
        server.close()

    def _checks(self, tmp_path: Path, server: GitHubReplay) -> List[DoctorCheck]:
        project = tmp_path / "project"
        project.mkdir()
        host = HARNESS_YAML.replace(
            "  main-branch: main\n", f"  site: {server.site}\n  repository: octo/demo\n  main-branch: main\n"
        )
        (project / "harness.yaml").write_text(host, encoding="utf-8")
        doctor = Doctor(
            ScopeRoots(project=project, home=tmp_path / "home"),
            VERSION,
            toolset=FixedToolset({"claude-code": EchoAdapter((), None, ())}, project / "templates"),
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            resolver=HostResolver(Registry(contracts=[GitHostAdapter.CONTRACT])),
        )
        diagnostic = asyncio.run(doctor.diagnose())
        return [check for check in diagnostic.checks if check.section == CheckSection.GIT_HOST]

    @pytest.mark.parametrize("served", [{"X-OAuth-Scopes": "repo"}], indirect=True)
    def test_a_classic_token_without_workflow_is_a_warning_naming_it(
        self, served: GitHubReplay, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", "ghp_recorded0000000000000000000000000000")
        checks = self._checks(tmp_path, served)
        assert [check.status for check in checks] == [CheckStatus.WARN]
        assert "workflow" in checks[0].detail
        assert "ghp_recorded" not in f"{checks[0].detail} {checks[0].fix}"

    @pytest.mark.parametrize("served", [{}], indirect=True)
    def test_a_fine_grained_token_that_reports_no_scopes_is_not_read(
        self, served: GitHubReplay, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", "github_pat_recorded000000000000000000")
        checks = self._checks(tmp_path, served)
        assert [check.status for check in checks] == [CheckStatus.INFO]
        assert "not read" in checks[0].detail
