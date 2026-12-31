from __future__ import annotations

# Standard library imports
from asyncio import run
from hashlib import sha256
from pathlib import Path
from typing import Callable, Dict, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.company.exception import SECompanyLevelInvalidError, SECompanyLevelLockedKeyError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.module.lifecycle.company.update.update import CompanyUpdate
from hscaffold.module.lifecycle.doctor.company.company import CompanyVersionCheck
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.tty import TtyProbe


class TestCompanyLevel:
    OVERRIDE = ".hscaffold/packs/company/acme/overrides/CLAUDE.md"

    def _load(self, root: Path) -> HarnessConfig:
        return HarnessConfigFile().load(root / "harness.yaml")

    def _orchestrator(self, root: Path) -> OrchestratorConfig:
        orchestrator = self._load(root).orchestrator
        assert orchestrator is not None
        return orchestrator

    def _claude(self, root: Path) -> Tuple[ManagedFile, bytes]:
        files, _ = ScopeRender(root, AiToolScope.PROJECT).render(self._load(root))
        return {managed.path: (managed, content) for managed, content in files}["CLAUDE.md"]

    def _pins(self, root: Path) -> Dict[Tuple[PackKind, str], str]:
        return {(pin.kind, pin.name): pin.version for pin in PackSource(root).pinned()}

    def _update(self, root: Path, answers: str) -> Tuple[ExitCode, str]:
        probe = TtyProbe(answers=answers)
        code = run(CompanyUpdate(root, console=TerminalConsole(probe=probe)).update())
        return code, probe.output.getvalue()

    def _newer(self, company: LocalSource) -> None:
        company.with_file("harness.yaml", "orchestrator:\n  max-agents: 7\n  report-interval-s: 90\n")
        company.with_file("overrides/CLAUDE.md", "# Acme 1.1.0\n").tag("1.1.0")

    def test_a_company_pin_and_a_company_override_reach_both_projects(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        for name in ("alpha", "beta"):
            root = extending_project(name, company_source)
            assert self._pins(root) == {(PackKind.COMPANY, "acme"): "1.0.0", (PackKind.RULE, "acme-rules"): "1.0.0"}
            managed, content = self._claude(root)
            assert content == b"# Acme 1.0.0\n"
            assert managed.override is None
            digest = sha256((root / self.OVERRIDE).read_bytes()).hexdigest()
            assert managed.layers == [OverrideLayer(path=self.OVERRIDE, hash=f"sha256:{digest}")]

    def test_a_project_key_wins_over_an_unlocked_company_key(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        own = extending_project("alpha", company_source, {"orchestrator": {"max-agents": 4}})
        other = extending_project("beta", company_source)
        assert self._orchestrator(own).max_agents == 4
        assert self._orchestrator(own).report_interval_s == 90
        assert self._orchestrator(other).max_agents == 6

    def test_a_project_key_on_a_locked_company_key_is_refused_with_the_key_and_the_source(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        packs = [{"name": "extra", "version": "1.0.0", "source": "registry"}]
        root = extending_project("alpha", company_source, {"rules": {"packs": packs}})
        with pytest.raises(SECompanyLevelLockedKeyError) as error:
            self._load(root)
        assert "rules.packs" in str(error.value)
        assert company_source.url in str(error.value)

    def test_a_company_configuration_that_turns_the_plan_approval_off_is_refused(
        self, local_source: Callable[[str], LocalSource], extending_project: Callable[..., Path]
    ) -> None:
        company = (
            local_source("lax")
            .with_manifest("company", "acme", ">=0")
            .with_file("harness.yaml", "tickets:\n  plan-approval: false\n")
            .tag("1.0.0")
        )
        root = extending_project("alpha", company)
        with pytest.raises(SECompanyLevelInvalidError) as error:
            self._load(root)
        assert "tickets" in str(error.value)

    def test_the_doctor_reports_a_newer_tag(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        root = extending_project("alpha", company_source)
        assert run(CompanyVersionCheck(root).checks(self._load(root))) == []
        self._newer(company_source)
        checks = run(CompanyVersionCheck(root).checks(self._load(root)))
        assert [check.status for check in checks] == [CheckStatus.WARN]
        text = f"{checks[0].detail} {checks[0].fix}"
        assert "1.1.0" in text
        assert "hscaffold company update" in text

    def test_company_update_takes_a_newer_tag_only_after_its_preview_is_confirmed(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        root = extending_project("alpha", company_source)
        self._newer(company_source)
        before = (root / "harness.yaml").read_bytes(), (root / "hscaffold.lock").read_bytes()
        code, output = self._update(root, "n\n")
        assert code == ExitCode.CANCELLED
        assert "orchestrator.max-agents" in output
        assert "CLAUDE.md" in output
        assert ((root / "harness.yaml").read_bytes(), (root / "hscaffold.lock").read_bytes()) == before
        code, output = self._update(root, "y\n")
        assert code == ExitCode.SUCCESS
        assert self._load(root).extends == f"{company_source.url}@1.1.0"
        pin = next(pin for pin in PackSource(root).pinned() if pin.kind == PackKind.COMPANY)
        assert (pin.version, pin.previous) == ("1.1.0", "1.0.0")
        assert self._orchestrator(root).max_agents == 7
        assert self._claude(root)[1] == b"# Acme 1.1.0\n"

    def test_a_project_with_no_extends_is_unchanged(
        self, company_source: LocalSource, extending_project: Callable[..., Path]
    ) -> None:
        extending_project("alpha", company_source)
        root = extending_project("plain")
        config = self._load(root)
        assert config.extends is None
        assert "extends" not in config.model_dump(mode="json", by_alias=True)
        assert config.orchestrator is None
        managed, content = self._claude(root)
        assert b"Acme" not in content
        assert (managed.override, managed.layers) == (None, None)
        assert run(CompanyVersionCheck(root).checks(config)) == []
        assert self._pins(root) == {}
