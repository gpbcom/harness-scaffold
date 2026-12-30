from __future__ import annotations

import asyncio
from typing import Callable, Optional

import pytest

from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.doctor.withdrawal.withdrawal import PackWithdrawalCheck
from tests.module.lifecycle.doctor.helpers import VERSION, a_doctor

REASON = "It leaks tokens."
FOLLOWING_TITLES = ("Global scope (~)", "Drift", "Same file in both scopes", "Git host", "Team", "Capture", "Result:")


def _project_section(report: str) -> str:
    start = report.index("Project scope (.)")
    ends = [report.find(title, start) for title in FOLLOWING_TITLES]
    return report[start : min(end for end in ends if end >= 0)]


def _withdrawn_project(roots: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable) -> None:
    url = publish_index({"security-rules": REASON})
    configure(roots.project, [url])
    pin(roots.project, {"security-rules": url})


class TestWithdrawalSection:
    def test_the_check_of_the_project_root_is_the_default(self, roots: ScopeRoots) -> None:
        doctor = Doctor(roots, VERSION)
        assert isinstance(doctor.withdrawals, PackWithdrawalCheck)
        assert doctor.withdrawals.root == roots.of(AiToolScope.PROJECT)

    def test_a_given_check_is_kept(self, roots: ScopeRoots) -> None:
        withdrawals = PackWithdrawalCheck(roots.project)
        assert Doctor(roots, VERSION, withdrawals=withdrawals).withdrawals is withdrawals

    def test_a_withdrawn_pin_is_a_warning_of_the_project_scope_that_is_counted(
        self, healthy: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable
    ) -> None:
        before = asyncio.run(a_doctor(healthy)[0].diagnose())
        _withdrawn_project(healthy, publish_index, configure, pin)
        diagnostic = asyncio.run(a_doctor(healthy)[0].diagnose())
        found = [check for check in diagnostic.checks if check.subject == "security-rules"]
        assert [(check.section, check.status) for check in found] == [(CheckSection.PROJECT_SCOPE, CheckStatus.WARN)]
        assert diagnostic.warnings == before.warnings + 1

    def test_the_printed_report_has_the_warning_in_the_project_scope_section(
        self, healthy: ScopeRoots, publish_index: Callable, configure: Callable, pin: Callable
    ) -> None:
        _withdrawn_project(healthy, publish_index, configure, pin)
        doctor, probe = a_doctor(healthy)
        asyncio.run(doctor.doctor())
        section = " ".join(_project_section(probe.output.getvalue()).split())
        assert "warn security-rules withdrawn from the pack index" in section
        assert REASON in section

    @pytest.mark.parametrize(("scope", "drift_only"), [(None, True), (AiToolScope.GLOBAL, False)])
    def test_drift_only_and_the_global_scope_alone_give_no_warning(
        self,
        healthy: ScopeRoots,
        publish_index: Callable,
        configure: Callable,
        pin: Callable,
        scope: Optional[AiToolScope],
        drift_only: bool,
    ) -> None:
        _withdrawn_project(healthy, publish_index, configure, pin)
        doctor, _ = a_doctor(healthy, scope=scope, drift_only=drift_only)
        diagnostic = asyncio.run(doctor.diagnose())
        assert "security-rules" not in {check.subject for check in diagnostic.checks}

    def test_a_project_without_packs_index_prints_what_it_printed_before(
        self, healthy: ScopeRoots, pin: Callable
    ) -> None:
        first, before = a_doctor(healthy)
        asyncio.run(first.doctor())
        pin(healthy.project, {"security-rules": "https://example.invalid/index.git"})
        second, after = a_doctor(healthy)
        asyncio.run(second.doctor())
        assert after.output.getvalue() == before.output.getvalue()
