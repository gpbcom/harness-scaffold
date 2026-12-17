from __future__ import annotations

import asyncio
from typing import Callable, List

from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, a_doctor, install

SUBJECT = "gitlab"


def diagnose(roots: ScopeRoots, site: str) -> List[DoctorCheck]:
    harness = HARNESS_YAML.replace(
        "  host: github\n", f"  host: gitlab\n  site: {site}\n  repository: hscaffold/demo\n"
    )
    (roots.project / "harness.yaml").write_text(harness, encoding="utf-8")
    install(roots.project, AiToolScope.PROJECT)
    diagnostic = asyncio.run(a_doctor(roots)[0].diagnose())
    return [check for check in diagnostic.checks if check.subject == SUBJECT]


class TestDoctorGitHost:
    def test_a_token_with_the_needed_scopes_gives_an_ok_line_and_an_info_for_the_excess(
        self, serve: Callable[[str], RecordedGitLab], roots: ScopeRoots
    ) -> None:
        found = diagnose(roots, serve("access").url)

        assert [(check.section, check.status) for check in found] == [
            (CheckSection.GIT_HOST, CheckStatus.OK),
            (CheckSection.GIT_HOST, CheckStatus.INFO),
        ]
        assert found[0].detail == "account demo, every needed scope held"
        assert found[1].detail == "scopes in excess: read_user"

    def test_a_token_without_the_needed_scopes_gives_a_warning_naming_the_missing_ones(
        self, serve: Callable[[str], RecordedGitLab], roots: ScopeRoots
    ) -> None:
        found = diagnose(roots, serve("missing").url)

        assert [check.status for check in found] == [CheckStatus.WARN, CheckStatus.INFO]
        assert found[0].status == CheckStatus.WARN
        assert found[0].section == CheckSection.GIT_HOST
        assert found[0].detail.startswith("missing scopes: ")
        assert "api" in found[0].detail
        assert found[0].fix
        assert found[1].detail == "scopes in excess: read_api"

    def test_a_refused_token_is_one_failure_and_never_prints_the_token(
        self, serve: Callable[[str], RecordedGitLab], roots: ScopeRoots, gitlab_token: str
    ) -> None:
        found = diagnose(roots, serve("status-401").url)

        assert [check.status for check in found] == [CheckStatus.FAIL]
        assert found[0].fix
        assert gitlab_token not in found[0].model_dump_json()

    def test_a_missing_scopes_call_is_reported_as_not_read_and_never_guessed(
        self, serve: Callable[[str], RecordedGitLab], roots: ScopeRoots, gitlab_token: str
    ) -> None:
        found = diagnose(roots, serve("status-404").url)

        assert [check.status for check in found] == [CheckStatus.INFO]
        assert found[0].detail.startswith("not read: ")
        assert gitlab_token not in found[0].model_dump_json()

    def test_the_git_host_is_checked_once(self, serve: Callable[[str], RecordedGitLab], roots: ScopeRoots) -> None:
        found = diagnose(roots, serve("access").url)

        assert {check.section for check in found} == {CheckSection.GIT_HOST}
