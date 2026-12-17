from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import HostResolver
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.doctor.helpers import VERSION
from tests.module.lifecycle.echo import EchoAdapter
from tests.module.lifecycle.fixed_toolset import FixedToolset
from tests.module.lifecycle.tty import TtyProbe

SECRET = "ghp_standin00000000000000000000000000000"


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "site"
    folder.mkdir()
    monkeypatch.syspath_prepend(str(folder))
    return folder


def _diagnose(roots: ScopeRoots, site: Path, answer: Optional[str], drift_only: bool = False) -> List[DoctorCheck]:
    registry = Registry(contracts=[GitHostAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))
    if answer is not None:
        source = (
            "from tests.module.lifecycle.doctor.git.stand_in_host import StandInHost\n"
            f"Host = StandInHost.scenario({answer!r})\n"
        )
        module = f"stand_in_{abs(hash(answer))}"
        ThrowAwayPackage(site, "stand-in-host").module(module, source).declare(
            RegistryKind.GIT_HOST.group, "github", f"{module}:Host"
        ).install()
    toolset = FixedToolset({"claude-code": EchoAdapter((), None, ())}, roots.project / "templates")
    doctor = Doctor(
        roots,
        VERSION,
        drift_only=drift_only,
        toolset=toolset,
        console=TerminalConsole(probe=TtyProbe(interactive=False)),
        resolver=HostResolver(registry),
    )
    diagnostic = asyncio.run(doctor.diagnose())
    return [check for check in diagnostic.checks if check.section == CheckSection.GIT_HOST]


def _sections(roots: ScopeRoots, site: Path) -> List[CheckSection]:
    registry = Registry(contracts=[GitHostAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))
    source = (
        "from tests.module.lifecycle.doctor.git.stand_in_host import StandInHost\n"
        "Host = StandInHost.scenario('unreachable')\n"
    )
    ThrowAwayPackage(site, "stand-in-host").module("stand_in_down", source).declare(
        RegistryKind.GIT_HOST.group, "github", "stand_in_down:Host"
    ).install()
    toolset = FixedToolset({"claude-code": EchoAdapter((), None, ())}, roots.project / "templates")
    doctor = Doctor(
        roots,
        VERSION,
        toolset=toolset,
        console=TerminalConsole(probe=TtyProbe(interactive=False)),
        resolver=HostResolver(registry),
    )
    return [check.section for check in asyncio.run(doctor.diagnose()).checks]


class TestGitAccess:
    def test_all_the_needed_scopes_held_give_one_ok_line_naming_the_account(
        self, healthy: ScopeRoots, site: Path
    ) -> None:
        checks = _diagnose(healthy, site, "held")
        assert len(checks) == 1
        assert checks[0].status == CheckStatus.OK
        assert "octocat" in checks[0].detail

    def test_a_missing_scope_is_a_warning_naming_it_with_the_fix(self, healthy: ScopeRoots, site: Path) -> None:
        checks = _diagnose(healthy, site, "missing")
        warnings = [check for check in checks if check.status == CheckStatus.WARN]
        assert len(warnings) == 1
        assert "workflow" in warnings[0].detail
        assert warnings[0].fix is not None
        assert "hscaffold credentials set" in warnings[0].fix

    def test_a_missing_scope_does_not_name_the_scope_held(self, healthy: ScopeRoots, site: Path) -> None:
        warning = next(check for check in _diagnose(healthy, site, "missing") if check.status == CheckStatus.WARN)
        assert "repo" not in warning.detail

    def test_scopes_in_excess_are_listed_in_an_info_line(self, healthy: ScopeRoots, site: Path) -> None:
        infos = [check for check in _diagnose(healthy, site, "excess") if check.status == CheckStatus.INFO]
        assert len(infos) == 1
        assert "admin:org" in infos[0].detail
        assert "delete_repo" in infos[0].detail

    def test_scopes_not_readable_give_a_not_read_info_line_listing_the_needed_scopes(
        self, healthy: ScopeRoots, site: Path
    ) -> None:
        checks = _diagnose(healthy, site, "degraded")
        assert [check.status for check in checks] == [CheckStatus.INFO]
        assert "not read" in checks[0].detail
        assert "repo" in checks[0].detail
        assert "workflow" in checks[0].detail

    def test_a_refused_credential_is_a_failure_naming_it_and_never_its_value(
        self, healthy: ScopeRoots, site: Path
    ) -> None:
        checks = _diagnose(healthy, site, "refused")
        assert [check.status for check in checks] == [CheckStatus.FAIL]
        text = f"{checks[0].subject} {checks[0].detail} {checks[0].fix}"
        assert "HSCAFFOLD_GITHUB_TOKEN" in text
        assert SECRET not in text

    def test_drift_only_runs_no_git_host_check(self, healthy: ScopeRoots, site: Path) -> None:
        assert _diagnose(healthy, site, "held", drift_only=True) == []

    def test_a_host_the_registry_does_not_know_is_a_warning_and_no_crash(self, healthy: ScopeRoots, site: Path) -> None:
        checks = _diagnose(healthy, site, None)
        assert [check.status for check in checks] == [CheckStatus.WARN]
        assert "github" in checks[0].detail

    def test_an_unreachable_host_is_a_not_read_line_naming_the_cause(self, healthy: ScopeRoots, site: Path) -> None:
        checks = _diagnose(healthy, site, "unreachable")
        assert [check.status for check in checks] == [CheckStatus.INFO]
        assert "not read" in checks[0].detail
        assert "cannot be reached" in checks[0].detail
        assert checks[0].fix is not None

    def test_an_unreachable_host_still_leaves_the_other_sections_reported(
        self, healthy: ScopeRoots, site: Path
    ) -> None:
        sections = _sections(healthy, site)
        assert CheckSection.GIT_HOST in sections
        assert any(section != CheckSection.GIT_HOST for section in sections)
